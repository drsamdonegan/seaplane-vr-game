"""Verify native scenery captures and archive identity, then update existing launchers."""
from pathlib import Path
import json,hashlib,subprocess,shutil,os,re
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;OUT=R/'gates/journey-package/runtime-aaa197-scenery-2'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
plan=read(OUT/'review-plan.json');result=read(OUT/'result.json');assert result['exit_code']==0
log=(OUT/'game.log').read_text(encoding='utf-8-sig',errors='replace')
assert 'Fatal error:' not in log and 'Assertion failed:' not in log
camera_calls=re.findall(r"Called 'SetInitialLocationAndRotation [^\r\n]*on 1 instance\(s\) of class '/Script/Engine.DebugCameraController' \(1 succeeded\)",log)
assert len(camera_calls)==len(plan['views'])+1,len(camera_calls)
records=[]
for row in plan['views']:
 p=OUT/'Frames'/(row['name']+'.png');assert p.is_file() and p.stat().st_size>100000
 assert row['command'].split('ke DebugCameraController ')[-1] in log,row['name']
 target=H/('delivered-'+p.name);shutil.copyfile(p,target);records.append(dict(name=row['name'],file=str(p),sha256=sha(p),bytes=p.stat().st_size))
frames=sorted((OUT/'Frames').glob('motion-*.png'));assert len(frames)==60 and [p.name for p in frames]==[f'motion-{i:03}.png' for i in range(60)]
assert len({sha(p) for p in frames})>40
ffmpeg=Path('D:/SeaplaneVR-Authoring/new-island/video-tools/imageio_ffmpeg/binaries/ffmpeg-win-x86_64-v7.1.exe');assert ffmpeg.is_file()
video=H/'cliff-light-motion.mp4'
if not video.exists():subprocess.run([str(ffmpeg),'-hide_banner','-loglevel','error','-nostdin','-framerate','30','-i',str(OUT/'Frames/motion-%03d.png'),'-frames:v','60','-c:v','libx264','-preset','medium','-crf','18','-pix_fmt','yuv420p','-movflags','+faststart',str(video)],check=True)
proof=dict(result='PACKAGED_SCENERY_CAPTURED',scope=plan['scope'],exit_code=0,camera_calls=len(camera_calls),views=records,motion_frames=60,motion_seconds=2,video_sha256=sha(video),visual_review_required=True)
(H/'runtime-verification.json').write_text(json.dumps(proof,indent=2))
print('Captured8native scenery views and60motion frames. Review before launcher selection.')
