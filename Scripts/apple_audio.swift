import AppKit
import AVFoundation
import CoreMedia

// All playback state is confined to the main queue. Decode/conversion runs on
// a priority queue so startup preloads cannot block the renderer or jump ahead
// of a requested effect. The stdin protocol is one JSON object per line.
func fadeFactor(elapsed: Double, duration: Double) -> Float {
    duration > 0 ? Float(max(0, min(1, elapsed / duration))) : 1
}

func panSamples(_ values: [Float], pan: Float) -> [Float] {
    if pan == 0 { return values }
    var output = values
    let left: Float = pan > 0 ? 1 - pan : 1
    let right: Float = pan < 0 ? 1 + pan : 1
    for index in stride(from: 0, to: output.count, by: 2) {
        output[index] *= left
        output[index + 1] *= right
    }
    return output
}

final class PreparedClip {
    let url: URL
    let asset: AVURLAsset
    init(url: URL) { self.url = url; asset = AVURLAsset(url: url) }
    deinit { try? FileManager.default.removeItem(at: url) }
}

final class Samples {
    let values: [Float] // interleaved stereo, 44.1 kHz
    private let lock = NSLock()
    private var files: [Float: PreparedClip] = [:]
    private var order: [Float] = []
    var bytes: Int { values.count * MemoryLayout<Float>.size }
    init(_ values: [Float]) { self.values = values }

    func prepared(pan: Float) -> PreparedClip? {
        lock.lock(); defer { lock.unlock() }
        if let hit = files[pan] {
            order.removeAll { $0 == pan }; order.append(pan)
            return hit
        }
        return nil
    }

    // Called only on the decoder queue. CAF float PCM preserves every sample;
    // AVPlayer plays this cached asset without the experimental PCM timeline.
    func prepare(pan: Float, directory: URL) throws -> PreparedClip {
        if let hit = prepared(pan: pan) { return hit }
        let url = directory.appendingPathComponent(UUID().uuidString).appendingPathExtension("caf")
        let format = AVAudioFormat(commonFormat: .pcmFormatFloat32, sampleRate: 44100, channels: 2, interleaved: true)!
        let buffer = AVAudioPCMBuffer(pcmFormat: format, frameCapacity: AVAudioFrameCount(values.count / 2))!
        buffer.frameLength = buffer.frameCapacity
        let data = panSamples(values, pan: pan)
        data.withUnsafeBufferPointer { buffer.floatChannelData![0].update(from: $0.baseAddress!, count: data.count) }
        var file: AVAudioFile? = try AVAudioFile(forWriting: url, settings: format.settings, commonFormat: .pcmFormatFloat32, interleaved: true)
        try file!.write(from: buffer)
        file = nil // Finalize the PCM file header before AVPlayer or verification opens it.
        let clip = PreparedClip(url: url)
        lock.lock()
        files[pan] = clip; order.append(pan)
        while order.count > 8 { files.removeValue(forKey: order.removeFirst()) }
        lock.unlock()
        return clip
    }


}

final class Decoder {
    private let queue: OperationQueue = {
        let q = OperationQueue()
        q.maxConcurrentOperationCount = 1
        q.qualityOfService = .userInitiated
        return q
    }()
    // Only short cache lookups hold this lock. A cached foreground effect can
    // start while the decode queue is busy warming a different file.
    private let cacheLock = NSLock()
    private var cache: [String: Samples] = [:]
    private var order: [String] = []
    private var bytes = 0
    // Float PCM uses twice the memory of pygame's signed 16-bit cache. The
    // current effect library fits within this budget without startup churn.
    private let cacheBudget = 512 * 1024 * 1024
    private let decodeLimit = 128 * 1024 * 1024

    func load(path: String, pitch: Double, preload: Bool, completion: @escaping (Samples?) -> Void) {
        if let key = try? cacheKey(path: path, pitch: pitch), let hit = cached(key) {
            completion(hit)
            return
        }
        let operation = BlockOperation {
            let result: Samples?
            do { result = try self.decode(path: path, pitch: pitch) }
            catch { report("Decode failed for \(path): \(error)"); result = nil }
            DispatchQueue.main.async { completion(result) }
        }
        operation.queuePriority = preload ? .veryLow : .veryHigh
        queue.addOperation(operation)
    }

    func prepare(path: String, pitch: Double, pan: Float, directory: URL, preload: Bool,
                 completion: @escaping ((Samples, PreparedClip)?) -> Void) {
        if let key = try? cacheKey(path: path, pitch: pitch), let samples = cached(key),
           let clip = samples.prepared(pan: pan) {
            completion((samples, clip)); return
        }
        let operation = BlockOperation {
            let result: (Samples, PreparedClip)?
            do {
                let samples = try self.decode(path: path, pitch: pitch)
                result = (samples, try samples.prepare(pan: pan, directory: directory))
            } catch { report("Prepare failed for \(path): \(error)"); result = nil }
            DispatchQueue.main.async { completion(result) }
        }
        operation.queuePriority = preload ? .veryLow : .veryHigh
        queue.addOperation(operation)
    }

    private func cacheKey(path: String, pitch: Double) throws -> String {
        let attributes = try FileManager.default.attributesOfItem(atPath: path)
        let stamp = (attributes[.modificationDate] as? Date)?.timeIntervalSince1970 ?? 0
        return "\(path)|\(stamp)|\(attributes[.size] ?? 0)|\(pitch)"
    }

    private func cached(_ key: String) -> Samples? {
        cacheLock.lock(); defer { cacheLock.unlock() }
        if let hit = cache[key] {
            order.removeAll { $0 == key }; order.append(key)
            return hit
        }
        return nil
    }

    private func store(_ samples: Samples, key: String) {
        cacheLock.lock(); defer { cacheLock.unlock() }
        if let previous = cache.removeValue(forKey: key) {
            bytes -= previous.bytes; order.removeAll { $0 == key }
        }
        while bytes + samples.bytes > cacheBudget, let oldest = order.first {
            order.removeFirst()
            bytes -= cache.removeValue(forKey: oldest)?.bytes ?? 0
        }
        cache[key] = samples; order.append(key); bytes += samples.bytes
    }

    private func decode(path: String, pitch: Double) throws -> Samples {
        guard pitch.isFinite, pitch > 0 else { throw failure("Invalid pitch") }
        let key = try cacheKey(path: path, pitch: pitch)
        if let hit = cached(key) { return hit }
        let file = try AVAudioFile(forReading: URL(fileURLWithPath: path), commonFormat: .pcmFormatFloat32, interleaved: false)
        let predicted = Double(file.length) * 44100 / (file.processingFormat.sampleRate * pitch)
        guard file.length > 0, file.length <= Int64(UInt32.max),
              Double(file.length) * Double(file.processingFormat.channelCount) * 4 <= Double(decodeLimit),
              predicted.isFinite, predicted * 8 <= Double(decodeLimit) else {
            throw failure("Effect exceeds the 128 MiB decode limit; use streamed music for long tracks")
        }
        guard let source = AVAudioPCMBuffer(pcmFormat: file.processingFormat, frameCapacity: AVAudioFrameCount(file.length)) else {
            throw failure("Cannot allocate source buffer")
        }
        try file.read(into: source)
        guard let pitchedFormat = AVAudioFormat(commonFormat: .pcmFormatFloat32,
                sampleRate: source.format.sampleRate * pitch, channels: source.format.channelCount, interleaved: false),
              let outputFormat = AVAudioFormat(commonFormat: .pcmFormatFloat32, sampleRate: 44100, channels: 2, interleaved: false) else {
            throw failure("Invalid audio format")
        }
        // Reinterpret the source rate before high-quality conversion. This
        // preserves the game's existing pitch-and-speed behavior without a
        // linear interpolation fallback or a lossy intermediate file.
        let input: AVAudioPCMBuffer
        if pitch == 1 { input = source }
        else {
            guard let buffer = AVAudioPCMBuffer(pcmFormat: pitchedFormat, frameCapacity: source.frameLength) else {
                throw failure("Cannot allocate pitched buffer")
            }
            buffer.frameLength = source.frameLength
            for channel in 0..<Int(source.format.channelCount) {
                buffer.floatChannelData![channel].update(from: source.floatChannelData![channel], count: Int(source.frameLength))
            }
            input = buffer
        }
        guard let converter = AVAudioConverter(from: input.format, to: outputFormat),
              let output = AVAudioPCMBuffer(pcmFormat: outputFormat, frameCapacity: 4096) else {
            throw failure("Cannot create sample rate converter")
        }
        converter.sampleRateConverterQuality = AVAudioQuality.max.rawValue
        converter.downmix = true
        if input.format.channelCount == 1 { converter.channelMap = [0, 0] }
        var supplied = false
        var values: [Float] = []
        values.reserveCapacity(Int(predicted + 4096) * 2)
        while true {
            var error: NSError?
            let status = converter.convert(to: output, error: &error) { _, state in
                if supplied { state.pointee = .endOfStream; return nil }
                supplied = true
                state.pointee = .haveData
                return input
            }
            if let error { throw error }
            for frame in 0..<Int(output.frameLength) {
                values.append(output.floatChannelData![0][frame])
                values.append(output.floatChannelData![1][frame])
            }
            guard values.count * 4 <= decodeLimit else { throw failure("Converted effect exceeds decode limit") }
            if status == .endOfStream { break }
            if status == .error || output.frameLength == 0 { throw failure("Audio conversion made no progress") }
        }
        // Match the existing effect decoder's conservative silence trim:
        // retain a 256-frame pre-roll and never touch audible samples.
        let basename = URL(fileURLWithPath: path).deletingPathExtension().lastPathComponent.lowercased()
        let preserveAttack = basename.hasPrefix("ambient") || basename.hasPrefix("ambience") || ["shop_enchant1", "shop_enchant2"].contains(basename)
        if !preserveAttack, let first = stride(from: 0, to: values.count, by: 2).first(where: {
            max(abs(values[$0]), abs(values[$0 + 1])) > 0.002
        }) {
            let trim = max(0, first / 2 - 256)
            if trim > 0 { values.removeFirst(trim * 2) }
        }
        let samples = Samples(values)
        store(samples, key: key)
        return samples
    }
}

func failure(_ message: String) -> NSError {
    NSError(domain: "BoBAppleAudio", code: 1, userInfo: [NSLocalizedDescriptionKey: message])
}
func report(_ message: String) {
    FileHandle.standardError.write(Data((message + "\n").utf8))
}

final class Playback {
    let player = AVQueuePlayer()
    let clip: PreparedClip?
    let name: String
    let category: String
    let samples: Samples?
    let loop: Bool
    let fade: Double
    private var looper: AVPlayerLooper?
    private var fadeStarted: Double?
    private var fadeOut: (start: Double, duration: Double, factor: Float)?
    private var endObserver: NSObjectProtocol?
    var completed = false

    init(item: AVPlayerItem, name: String, category: String, samples: Samples?, loop: Bool, fade: Double, gain: Float, clip: PreparedClip? = nil) {
        self.name = name; self.category = category; self.samples = samples
        self.clip = clip
        self.loop = loop; self.fade = fade.isFinite ? max(0, fade) : 0
        item.allowedAudioSpatializationFormats = .monoAndStereo
        player.automaticallyWaitsToMinimizeStalling = false
        player.volume = self.fade > 0 ? 0 : gain
        if loop { looper = AVPlayerLooper(player: player, templateItem: item) }
        else {
            player.insert(item, after: nil)
            endObserver = NotificationCenter.default.addObserver(forName: AVPlayerItem.didPlayToEndTimeNotification,
                object: item, queue: .main) { [weak self] _ in self?.completed = true }
        }
        player.play()
    }

    var error: Error? { looper?.error ?? player.currentItem?.error ?? player.error }
    var factor: Float {
        guard fade > 0 else { return 1 }
        guard let start = fadeStarted else { return 0 }
        return fadeFactor(elapsed: ProcessInfo.processInfo.systemUptime - start, duration: fade)
    }
    func fadeAway(duration: Double) {
        fadeOut = (ProcessInfo.processInfo.systemUptime, max(0.05, duration), factor)
    }
    func refresh(gain: Float) {
        // Fade from actual playback start, rather than consuming the fade while
        // a file is decoding or AVPlayer is preparing its item.
        if fadeStarted == nil && player.timeControlStatus == .playing {
            fadeStarted = ProcessInfo.processInfo.systemUptime
        }
        if let outgoing = fadeOut {
            let progress = fadeFactor(elapsed: ProcessInfo.processInfo.systemUptime - outgoing.start, duration: outgoing.duration)
            player.volume = gain * outgoing.factor * (1 - progress)
            if progress >= 1 { completed = true }
        } else {
            player.volume = gain * factor
        }
    }
    func stop() {
        player.pause(); looper?.disableLooping(); player.removeAllItems(); looper = nil
        if let observer = endObserver { NotificationCenter.default.removeObserver(observer); endObserver = nil }
    }
    deinit { if let observer = endObserver { NotificationCenter.default.removeObserver(observer) } }
}

// Mutable helper state stays on the main queue; Decoder synchronizes its cache.
final class AudioHelper: NSObject, NSApplicationDelegate, @unchecked Sendable {
    private let decoder = Decoder()
    private var timer: Timer?
    private var voices: [Playback] = []
    private var gains: [String: Float] = [:]
    private var generation = 0
    private var namedGeneration: [String: Int] = [:]
    private var categoryGeneration: [String: Int] = [:]
    private var directional = false
    private var started = 0
    private var completed = 0
    private var failed = 0
    private var preparedMusic: [String: AVURLAsset] = [:]
    private let directory = FileManager.default.temporaryDirectory.appendingPathComponent("BoB-Apple-Audio-" + UUID().uuidString)

    func applicationDidFinishLaunching(_ notification: Notification) {
        do { try FileManager.default.createDirectory(at: directory, withIntermediateDirectories: true) }
        catch { report("Cache directory: \(error)"); exit(1) }
        timer = Timer(timeInterval: 0.01, repeats: true) { [weak self] _ in self?.refresh() }
        RunLoop.main.add(timer!, forMode: .common)
        FileHandle.standardOutput.write(Data("READY\n".utf8))
        DispatchQueue.global(qos: .userInitiated).async {
            while let line = readLine() {
                guard let data = line.data(using: .utf8),
                      let object = try? JSONSerialization.jsonObject(with: data) as? [String: Any] else { continue }
                DispatchQueue.main.async { self.command(object) }
            }
            DispatchQueue.main.async { NSApplication.shared.terminate(nil) }
        }
    }

    private func stop(where predicate: (Playback) -> Bool) {
        for voice in voices where predicate(voice) { voice.stop() }
        voices.removeAll(where: predicate)
    }
    private func start(item: AVPlayerItem, name: String, category: String, samples: Samples?, loop: Bool, fade: Double, replaceMusic: Bool = true, clip: PreparedClip? = nil) {
        if category == "music" || category == "ambient" {
            stop { $0.category == category && (category == "music" ? replaceMusic : $0.name == name) }
        } else if ["end_excellent", "end_great", "end_good"].contains(name) {
            stop { ["end_excellent", "end_great", "end_good"].contains($0.name) }
        }
        let voice = Playback(item: item, name: name, category: category, samples: samples,
                             loop: loop, fade: fade, gain: gains[category] ?? 1, clip: clip)
        voices.append(voice)
        started += 1
    }

    private func acknowledge(_ request: [String: Any], ready: Bool) {
        guard let path = request["readyFile"] as? String else { return }
        do {
            let data = try JSONSerialization.data(withJSONObject: ["ready": ready])
            try data.write(to: URL(fileURLWithPath: path), options: .atomic)
        } catch { report("Audio acknowledgement: \(error)") }
    }

    private func command(_ request: [String: Any]) {
        let op = request["op"] as? String ?? ""
        let name = request["name"] as? String ?? ""
        switch op {
        case "quit": NSApplication.shared.terminate(nil)
        case "status":
            refresh()
            let entries: [[String: Any]] = voices.map {
                ["name": $0.name, "category": $0.category, "loop": $0.loop, "fade": $0.fade,
                 "volume": $0.player.volume, "factor": $0.factor,
                 "time": $0.player.currentTime().seconds.isFinite ? $0.player.currentTime().seconds : 0,
                 "playing": $0.player.timeControlStatus == .playing,
                 "ready": $0.player.currentItem?.status == .readyToPlay,
                 "error": $0.error?.localizedDescription ?? ""]
            }
            let result: [String: Any] = ["voices": entries, "started": started, "completed": completed, "failed": failed]
            if let data = try? JSONSerialization.data(withJSONObject: result) {
                FileHandle.standardOutput.write(data + Data("\n".utf8))
            }
        case "settings":
            gains = (request["gains"] as? [String: Double] ?? [:]).mapValues { Float($0) }
            directional = request["directional"] as? Bool ?? false
            refresh()
        case "stop":
            if name.isEmpty {
                generation += 1; stop { _ in true }
            } else if name == "MUSIC" || name == "AMBIENT" {
                let category = name.lowercased()
                categoryGeneration[category, default: 0] += 1
                stop { $0.category == category }
            } else {
                namedGeneration[name, default: 0] += 1
                stop { $0.name == name }
            }
        case "prepare_music":
            guard let path = request["path"] as? String else { return }
            let asset = AVURLAsset(url: URL(fileURLWithPath: path))
            Task {
                let ready = (try? await asset.load(.isPlayable)) == true
                DispatchQueue.main.async {
                    if ready { self.preparedMusic[path] = asset }
                    self.acknowledge(request, ready: ready)
                }
            }
        case "crossfade":
            guard let path = request["path"] as? String else { return }
            let duration = request["duration"] as? Double ?? 1
            guard duration.isFinite else { return }
            for voice in voices where voice.category == "music" || voice.category == "ambient" {
                voice.fadeAway(duration: duration)
            }
            let asset = preparedMusic[path] ?? AVURLAsset(url: URL(fileURLWithPath: path))
            start(item: AVPlayerItem(asset: asset), name: name, category: "music", samples: nil,
                  loop: true, fade: max(0.05, duration), replaceMusic: false)
        case "music":
            guard let path = request["path"] as? String else { return }
            start(item: AVPlayerItem(asset: preparedMusic[path] ?? AVURLAsset(url: URL(fileURLWithPath: path))), name: name, category: "music",
                  samples: nil, loop: true, fade: request["fade"] as? Double ?? 0)
        case "preload", "play":
            guard let path = request["path"] as? String else { return }
            let pitch = request["pitch"] as? Double ?? 1
            let category = request["category"] as? String ?? "sound"
            let token = generation
            let namedToken = namedGeneration[name, default: 0]
            let categoryToken = categoryGeneration[category, default: 0]
            let requestedPan = Float(request["pan"] as? Double ?? 0)
            let pan = directional && category == "sfx" ? max(-1, min(1, requestedPan)) : 0
            decoder.prepare(path: path, pitch: pitch, pan: pan, directory: directory, preload: op == "preload") { result in
                if op == "preload" { self.acknowledge(request, ready: result != nil); return }
                guard token == self.generation,
                      namedToken == self.namedGeneration[name, default: 0],
                      categoryToken == self.categoryGeneration[category, default: 0] else { self.acknowledge(request, ready: false); return }
                guard let (samples, clip) = result else { self.failed += 1; self.acknowledge(request, ready: false); return }
                self.start(item: AVPlayerItem(asset: clip.asset), name: name, category: category, samples: samples,
                           loop: request["loop"] as? Bool ?? false, fade: request["fade"] as? Double ?? 0, clip: clip)
                self.acknowledge(request, ready: true)
            }
        default: break
        }
    }

    private func refresh() {
        for voice in voices {
            voice.refresh(gain: gains[voice.category] ?? 1)
            if let error = voice.error {
                report("Playback failed for \(voice.name): \(error)")
                failed += 1; voice.completed = true
            }
        }
        let finished = voices.filter { $0.completed }
        completed += finished.count
        for voice in finished { voice.stop() }
        voices.removeAll { $0.completed }
    }

    func applicationWillTerminate(_ notification: Notification) {
        timer?.invalidate(); stop { _ in true }
        try? FileManager.default.removeItem(at: directory)
    }
}

@main
enum AppleAudioApplication {
    static func main() {
        if CommandLine.arguments == [CommandLine.arguments[0], "--check-playback"] {
            precondition(fadeFactor(elapsed: 0, duration: 3) == 0)
            precondition(fadeFactor(elapsed: 1.5, duration: 3) == 0.5)
            precondition(fadeFactor(elapsed: 4, duration: 3) == 1)
            precondition(fadeFactor(elapsed: 0, duration: 0) == 1)
            let original: [Float] = [0.75, -0.5, 0.25, -0.25]
            precondition(panSamples(original, pan: 0) == original)
            precondition(panSamples(original, pan: 1) == [0, -0.5, 0, -0.25])
            precondition(panSamples(original, pan: -1) == [0.75, 0, 0.25, 0])
            print("Playback fades and lossless panning passed")
            exit(0)
        }
        // Offline verification: exercise the exact production decoder without
        // creating an app, opening an audio device, or starting the game.
        if CommandLine.arguments.count == 5 && CommandLine.arguments[1] == "--decode" {
            let decoder = Decoder()
            var finished = false
            var succeeded = false
            decoder.load(path: CommandLine.arguments[2], pitch: Double(CommandLine.arguments[3]) ?? 1,
                         preload: false) { samples in
                if let samples {
                    do {
                        let data = samples.values.withUnsafeBytes { Data($0) }
                        try data.write(to: URL(fileURLWithPath: CommandLine.arguments[4]))
                        var hotHit = false
                        decoder.load(path: CommandLine.arguments[2], pitch: Double(CommandLine.arguments[3]) ?? 1,
                                     preload: false) { cached in
                            precondition(cached === samples)
                            hotHit = true
                        }
                        precondition(hotHit, "Cached effects must bypass the decode queue")
                        let directory = URL(fileURLWithPath: CommandLine.arguments[4]).deletingLastPathComponent()
                        let prepared = try samples.prepare(pan: 0, directory: directory)
                        let cachedClip = try samples.prepare(pan: 0, directory: directory)
                        precondition(cachedClip === prepared)
                        let file = try AVAudioFile(forReading: prepared.url, commonFormat: .pcmFormatFloat32, interleaved: false)
                        let buffer = AVAudioPCMBuffer(pcmFormat: file.processingFormat, frameCapacity: AVAudioFrameCount(file.length))!
                        try file.read(into: buffer)
                        var readback: [Float] = []
                        for frame in 0..<Int(buffer.frameLength) {
                            readback.append(buffer.floatChannelData![0][frame])
                            readback.append(buffer.floatChannelData![1][frame])
                        }
                        precondition(readback.count == samples.values.count, "PCM frames \(readback.count / 2) expected \(samples.values.count / 2)")
                        precondition(readback == samples.values, "Prepared playback cache must be lossless")
                        print("Decoded \(samples.values.count / 2) stereo frames at 44100 Hz")
                        succeeded = true
                    } catch { report("Offline decode output: \(error)") }
                }
                finished = true
            }
            while !finished { RunLoop.main.run(until: Date(timeIntervalSinceNow: 0.01)) }
            exit(succeeded ? 0 : 1)
        }
        let app = NSApplication.shared
        let helper = AudioHelper()
        app.setActivationPolicy(.accessory)
        app.delegate = helper
        withExtendedLifetime(helper) { app.run() }
    }
}
