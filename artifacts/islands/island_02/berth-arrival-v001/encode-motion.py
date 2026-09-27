"""Encode retained native frames at their recorded simulation intervals, ungraded."""
from pathlib import Path
import hashlib,json,subprocess
from PIL import Image
H=Path(__file__).parent
F=H/'aaa193-arch-motion-1'
r=json.loads((F/'result.json').read_text())
assert r['result']=='MOTION_REQUESTS_FAIL' and r['error']=='Capture deadline'
frames=r['frames'];assert len(frames)>100
images=sorted((F/'Frames').glob('*.png'));assert len(images)==len(frames)
manifest=[];lines=['ffconcat version 1.0']
for i,(row,p) in enumerate(zip(frames,images)):
    assert row['index']==i and p.name==row['image']
    with Image.open(p) as image: size=image.size;image.verify()
    assert size==(2038,788),size
    manifest.append(dict(**row,size=list(size),sha256=hashlib.sha256(p.read_bytes()).hexdigest()))
    duration=(frames[i+1]['solver_seconds']-row['solver_seconds']) if i+1<len(frames) else frames[i]['solver_seconds']-frames[i-1]['solver_seconds']
    assert 0<duration<.5,duration
    lines.extend(["file '"+p.resolve().as_posix()+"'",'option framerate 1000','duration %.9f'%duration])
file=H/'motion-frames.ffconcat';file.write_text('\n'.join(lines)+'\n')
ffmpeg=Path('D:/SeaplaneVR-Authoring/new-island/video-tools/imageio_ffmpeg/binaries/ffmpeg-win-x86_64-v7.1.exe')
command=[str(ffmpeg),'-hide_banner','-y','-f','concat','-safe','0','-i',str(file),'-fps_mode','vfr','-c:v','libx264','-preset','fast','-crf','18','-pix_fmt','yuv420p','-video_track_timescale','90000','-movflags','+faststart',str(H/'actual-arch-taxi.mp4')]
result=subprocess.run(command,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
(H/'encode-motion.log').write_text(result.stdout)
assert result.returncode==0,result.stdout[-2000:]
(H/'motion-manifest.json').write_text(json.dumps(dict(result='PARTIAL_ACTUAL_COCKPIT_SEQUENCE_ENCODED',source_result=r['result'],source_error=r['error'],frame_count=len(frames),solver_span_s=frames[-1]['solver_seconds']-frames[0]['solver_seconds'],wall_span_s=frames[-1]['request_wall_seconds']-frames[0]['request_wall_seconds'],frames=manifest,video_sha256=hashlib.sha256((H/'actual-arch-taxi.mp4').read_bytes()).hexdigest(),scope='Actual cockpit frames, variable frame durations from completed-physics sample intervals. No retouching/interpolation/camera pose edits. Capture ended at55second wall deadline after roughly4physics seconds, so12second recording goal failed. Capture overhead is not runtime performance.'),indent=2))
print(len(frames),'native frames encoded')
