"""Encode actual MCP frames at their observed request intervals; no interpolation."""
from pathlib import Path
import hashlib,json,subprocess,sys

base=Path('D:/SeaplaneVR-Authoring/new-island')
ffmpeg=base/'media-tools/ffmpeg-win-x86_64-v7.1.exe'
assert hashlib.sha256(ffmpeg.read_bytes()).hexdigest()=='2ce797a0f88d7f067180338fb227f7b1928ea727bd9a4d7a1d022f7c52af71a3'
run=base/'art-native'/sys.argv[1]
receipt=json.loads((run/'result.json').read_text())
assert receipt['result']=='ART70_RUNTIME_REVIEW_RESTORED' and not receipt['restore_errors']
frames=json.loads((run/'viewport-frames.json').read_text())['frames']
assert len(frames)>20
intervals=[b['request_host_seconds']-a['request_host_seconds'] for a,b in zip(frames,frames[1:])]
assert min(intervals)>0
lines=['ffconcat version 1.0']
for i,f in enumerate(frames):
    assert hashlib.sha256((run/f['file']).read_bytes()).hexdigest()==f['sha256']
    lines.extend(["file '"+f['file']+"'",'duration '+str(intervals[min(i,len(intervals)-1)] )])
lines.append("file '"+frames[-1]['file']+"'")
source=run/'review.ffconcat';source.write_text('\n'.join(lines)+'\n')
output=run/'review.mp4';assert not output.exists()
args=[str(ffmpeg),'-hide_banner','-f','concat','-safe','0','-i',str(source),'-fps_mode','vfr','-c:v','libx264','-preset','fast','-crf','18','-pix_fmt','yuv420p','-an','-movflags','+faststart',str(output)]
with (run/'encode.log').open('w') as log:subprocess.run(args,stdout=log,stderr=log,check=True)
# Full decode checks the playable bitstream, separately from visual judgement.
with (run/'decode.log').open('w') as log:subprocess.run([str(ffmpeg),'-v','error','-i',str(output),'-f','null','-'],stdout=log,stderr=log,check=True)
assert not (run/'decode.log').read_text().strip()
r=dict(result='ACTUAL_FRAME_REVIEW_ENCODED',source_frames=len(frames),resolution=[frames[0]['width'],frames[0]['height']],request_span_seconds=sum(intervals),average_unique_frames_per_second=(len(frames)-1)/sum(intervals),interval_range_seconds=[min(intervals),max(intervals)],sha256=hashlib.sha256(output.read_bytes()).hexdigest(),bytes=output.stat().st_size,args=args,scope='Camera movement, sparse actual native images at the measured unique-frame rate. VFR playback follows request intervals with encoder timebase rounding; final image held once. No generated/interpolated frames, smooth-motion/LOD/90Hz/headset/played-flight acceptance or performance measurement.')
(run/'encoding.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
