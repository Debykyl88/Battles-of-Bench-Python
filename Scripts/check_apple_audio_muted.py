"""Standalone muted AVPlayer checks. Does not import or launch the game."""
import sys,json,select,time,tempfile,wave
from pathlib import Path
root = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(root))
from Scripts.apple_audio import AppleAudio

with tempfile.TemporaryDirectory() as folder:
 folder=Path(folder)
 short=folder/'ambient_short.wav'
 with wave.open(str(short),'wb') as stream:
  stream.setnchannels(2);stream.setsampwidth(2);stream.setframerate(44100);stream.writeframes(b'\x01\x00'*2*17640)
 backend=AppleAudio(root)
 try:
  backend.send('settings',gains={k:0.0 for k in ('sound','sfx','ambient','music','dialogue')},directional=True)
  def status():
   backend.send('status')
   assert select.select([backend.process.stdout],[],[],3)[0], 'Missing helper status'
   return json.loads(backend.process.stdout.readline())
  def wait_for(predicate,timeout=5):
   end=time.monotonic()+timeout
   while time.monotonic()<end:
    state=status()
    assert state['failed']==0,state
    assert all(v['volume']==0 for v in state['voices']),state
    if predicate(state):return state
    time.sleep(.04)
   raise AssertionError(state)
  # Verify full prepare handshake, actual UI playback completion, replay after idle.
  ready=folder/'ready.json'
  ui=root/'Sounds/switch.mp3'
  backend.send('preload',path=str(ui),pitch=1.0,readyFile=str(ready))
  end=time.monotonic()+5
  while not ready.exists() and time.monotonic()<end:time.sleep(.02)
  assert json.loads(ready.read_text())['ready']
  for _ in range(2):
   before=status()['completed']
   backend.send('play',path=str(ui),name='switch',category='sound',pitch=1.0)
   wait_for(lambda s:s['completed']>before)
  print('UI prepared, completed twice, and replayed after idle')
  backend.send('play',path=str(short),name='ambient_short',category='ambient',pitch=1,loop=True,fade=3)
  wait_for(lambda s:any(v['name']=='ambient_short' and v['playing'] for v in s['voices']))
  time.sleep(1.5)
  halfway=status()['voices'][0];assert .35<halfway['factor']<.8,halfway
  time.sleep(1.7)
  full=status()['voices'][0];assert full['factor']==1 and full['playing'],full
  print('Ambient loop still plays after eight file lengths; three-second fade verified')
  backend.send('play',path=str(root/'Sounds/ambience_1.mp3'),name='ambience_1',category='ambient',pitch=1,loop=True,fade=3)
  wait_for(lambda s:any(v['name']=='ambience_1' and v['playing'] and v['time']>.05 for v in s['voices']))
  backend.send('stop',name='AMBIENT');assert status()['voices']==[]
  print('Real ambience consumes audio and STOP AMBIENT clears both loops')
  ready.unlink()
  music=root/'Sounds/Music/night_1.mp3'
  backend.send('prepare_music',path=str(music),name='night_1',readyFile=str(ready))
  end=time.monotonic()+5
  while not ready.exists() and time.monotonic()<end:time.sleep(.02)
  assert json.loads(ready.read_text())['ready']
  backend.send('music',path=str(music),name='night_1',fade=1)
  wait_for(lambda s:any(v['name']=='night_1' and v['playing'] and v['time']>.1 for v in s['voices']))
  time.sleep(1.1)
  assert status()['voices'][0]['factor']==1
  backend.send('crossfade',path=str(music),name='night_again',duration=.5)
  wait_for(lambda s:len(s['voices'])==1 and s['voices'][0]['name']=='night_again' and s['voices'][0]['playing'])
  backend.send('stop');assert status()['voices']==[]
  print('Music prepare/fade, crossfade and STOP passed; no game launched; all output muted')
 finally:backend.close()
