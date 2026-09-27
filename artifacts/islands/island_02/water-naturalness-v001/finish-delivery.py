"""Verify native scenery captures and archive identity, then update existing launchers."""
from pathlib import Path
import json,hashlib,subprocess,shutil,os,re
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;OUT=R/'gates/journey-package/runtime-aaa210-scenery-1'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
plan=read(OUT/'review-plan.json');result=read(OUT/'result.json');assert result['exit_code']==0
log=(OUT/'game.log').read_text(encoding='utf-8-sig',errors='replace')
assert 'Fatal error:' not in log and 'Assertion failed:' not in log
camera_calls=re.findall(r"Called 'SetInitialLocationAndRotation [^\r\n]*on 1 instance\(s\) of class '/Script/Engine.DebugCameraController' \(1 succeeded\)",log)
assert len(camera_calls)==len(plan['views']),len(camera_calls)
records=[]
for row in plan['views']:
 p=OUT/'Frames'/(row['name']+'.png');assert p.is_file() and p.stat().st_size>100000
 assert row['command'].split('ke DebugCameraController ')[-1] in log,row['name']
 target=H/('delivered-'+p.name);shutil.copyfile(p,target);records.append(dict(name=row['name'],file=str(p),sha256=sha(p),bytes=p.stat().st_size))
motion=[]
for row in plan['views']:
 for frame in row.get('motion',[]):
  p=OUT/'Frames'/frame['file'];assert p.is_file() and p.stat().st_size>100000
  target=H/('delivered-'+p.name);shutil.copyfile(p,target)
  motion.append(dict(view=row['name'],file=target.name,frame=frame['frame'],sha256=sha(p)))
assert len(motion)==30
(H/'motion-frames.json').write_text(json.dumps(motion,indent=2))
proof=dict(result='PACKAGED_SCENERY_CAPTURED',scope=plan['scope'],exit_code=0,camera_calls=len(camera_calls),views=records,visual_review_required=True)
(H/'runtime-verification.json').write_text(json.dumps(proof,indent=2))
print('Six native scenery views captured. Review before launcher selection.')
