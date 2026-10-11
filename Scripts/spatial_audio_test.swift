import AppKit
import AVFoundation
import UniformTypeIdentifiers

// A standalone AVFoundation experiment; it never starts or modifies the game.
@MainActor
final class SpatialAudioTest: NSObject, NSApplicationDelegate {
    private var window: NSWindow!
    private var player: AVQueuePlayer?
    private var looper: AVPlayerLooper?
    private var timer: Timer?
    private var trackURL: URL?
    private let status = NSTextField(wrappingLabelWithString: "Choose a track, then press Play.")
    private let track = NSTextField(wrappingLabelWithString: "")
    private let permission = NSButton(checkboxWithTitle: "Allow Apple mono/stereo spatialization", target: nil, action: nil)
    private let volume = NSSlider(value: 0.25, minValue: 0, maxValue: 1, target: nil, action: nil)

    func applicationDidFinishLaunching(_ notification: Notification) {
        window = NSWindow(contentRect: NSRect(x: 0, y: 0, width: 580, height: 330),
                          styleMask: [.titled, .closable, .miniaturizable], backing: .buffered, defer: false)
        window.title = "BoB Spatial Audio Test"
        let title = NSTextField(labelWithString: "Apple Spatialize Stereo — phase 1")
        title.font = .boldSystemFont(ofSize: 20)
        let instructions = NSTextField(wrappingLabelWithString:
            "Connect your AirPods and select them as sound output. Press Play, then open the AirPods menu and try Fixed or Head Tracked. This checkbox permits Apple's processing; the AirPods menu controls whether it is active.")
        permission.state = .on
        permission.target = self
        permission.action = #selector(permissionChanged)
        volume.target = self
        volume.action = #selector(volumeChanged)
        let buttons = NSStackView(views: [button("Choose track…", #selector(chooseTrack)),
                                         button("Play / restart", #selector(play)),
                                         button("Stop", #selector(stop))])
        buttons.spacing = 12
        let volumeRow = NSStackView(views: [NSTextField(labelWithString: "Volume"), volume])
        volume.widthAnchor.constraint(equalToConstant: 250).isActive = true
        let stack = NSStackView(views: [title, instructions, track, permission, volumeRow, buttons, status])
        stack.orientation = .vertical
        stack.alignment = .leading
        stack.spacing = 16
        stack.translatesAutoresizingMaskIntoConstraints = false
        window.contentView!.addSubview(stack)
        NSLayoutConstraint.activate([
            stack.leadingAnchor.constraint(equalTo: window.contentView!.leadingAnchor, constant: 24),
            stack.trailingAnchor.constraint(equalTo: window.contentView!.trailingAnchor, constant: -24),
            stack.topAnchor.constraint(equalTo: window.contentView!.topAnchor, constant: 24)
        ])
        // The build script supplies a project path, so source assets stay outside the app.
        if let path = Bundle.main.object(forInfoDictionaryKey: "BoBTestTrack") as? String,
           FileManager.default.fileExists(atPath: path) {
            trackURL = URL(fileURLWithPath: path)
            track.stringValue = "Track: \(trackURL!.lastPathComponent)"
        }
        let menu = NSMenu()
        let appMenu = NSMenu()
        appMenu.addItem(withTitle: "Quit BoB Spatial Audio Test", action: #selector(NSApplication.terminate(_:)), keyEquivalent: "q")
        let appItem = NSMenuItem()
        appItem.submenu = appMenu
        menu.addItem(appItem)
        NSApplication.shared.mainMenu = menu
        window.center()
        window.makeKeyAndOrderFront(nil)
        NSApplication.shared.activate(ignoringOtherApps: true)
        timer = Timer.scheduledTimer(withTimeInterval: 0.5, repeats: true) { [weak self] _ in
            Task { @MainActor in self?.refreshStatus() }
        }
    }

    private func button(_ title: String, _ action: Selector) -> NSButton {
        NSButton(title: title, target: self, action: action)
    }

    @objc private func chooseTrack() {
        let panel = NSOpenPanel()
        panel.allowedContentTypes = [.audio]
        panel.allowsMultipleSelection = false
        if panel.runModal() == .OK, let url = panel.url {
            stop()
            trackURL = url
            track.stringValue = "Track: \(url.lastPathComponent)"
        }
    }

    @objc private func play() {
        guard let url = trackURL else { status.stringValue = "Choose an audio file first."; return }
        stop()
        let item = AVPlayerItem(url: url)
        item.allowedAudioSpatializationFormats = permission.state == .on ? .monoAndStereo : []
        let queue = AVQueuePlayer()
        queue.volume = Float(volume.doubleValue)
        player = queue
        // AVPlayerLooper copies the configured template item into the playback queue.
        looper = AVPlayerLooper(player: queue, templateItem: item)
        queue.play()
        status.stringValue = "Loading…"
    }

    @objc private func stop() {
        player?.pause()
        looper?.disableLooping()
        player?.removeAllItems()
        looper = nil
        player = nil
        status.stringValue = "Stopped."
    }

    @objc private func permissionChanged() {
        // Recreate the loop so the permission is applied to every queued copy.
        if player != nil { play() }
    }

    @objc private func volumeChanged() { player?.volume = Float(volume.doubleValue) }

    private func refreshStatus() {
        guard let player else { return }
        if let error = looper?.error ?? player.currentItem?.error ?? player.error {
            status.stringValue = "Playback failed: \(error.localizedDescription)"
            return
        }
        let playback = player.timeControlStatus == .playing ? "Playing (looping)" : "Waiting for playback"
        let format = player.currentItem?.allowedAudioSpatializationFormats.contains(.monoAndStereo) == true
        status.stringValue = "\(playback) · Stereo spatialization permission: \(format ? "allowed" : "disabled"). Actual effect: check AirPods menu."
    }

    func applicationShouldTerminateAfterLastWindowClosed(_ sender: NSApplication) -> Bool { true }
    func applicationWillTerminate(_ notification: Notification) { timer?.invalidate(); stop() }
}

@main
enum TestApplication {
    @MainActor static func main() {
        let app = NSApplication.shared
        let delegate = SpatialAudioTest()
        app.setActivationPolicy(.regular)
        app.delegate = delegate
        withExtendedLifetime(delegate) { app.run() }
    }
}
