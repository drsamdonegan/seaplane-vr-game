"""Record the four actual packaged PNGs inspected by the reviewer."""
from pathlib import Path
import json,hashlib
R=Path('C:/Users/User/Desktop/seaplane-vr-game');run=R/'gates/journey-package/runtime-sky-composition-review-1'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
assert read(run/'result.json')['result']=='PACKAGED_CAMERA_CAPTURE_PASS';assert read(run/'metrics.json')['result']=='PACKAGED_FIXED_CAMERA_METRICS_VERIFIED'
rows=[]
for name in ('beach_to_water','bowl_waterline','offshore_approach','home_sky'):
 p=run/(name+'.png');rows.append(dict(path=str(p),sha256=hashlib.sha256(p.read_bytes()).hexdigest(),actually_viewed=True))
r=dict(result='PACKAGED_SKY_COMPOSITION_VISUALLY_REVIEWED',actually_viewed=rows,observations=['Fuller photographic cloud shapes persist over beach, lagoon and offshore approach.','Home sky keeps the original appearance; no whole-image equality claim.','Existing cliffs, vegetation and shoreline composition remain.','Uniform distant sea and broad submerged shapes remain; the sky pass does not complete the environment.'],scope='Four actual PNGs inspected. CSV verifies diagnostic camera transforms and mono cost. Not normal-player flight, boarding, firing or VR acceptance.',whole_goal_accepted=False)
(run/'visual-review.json').write_text(json.dumps(r,indent=2)+'\n');print(r['result'])
