"""Record four actually inspected current packaged images and scoped findings."""
from pathlib import Path
import json,hashlib
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;run=R/'gates/journey-package/runtime-lagoon-volume-review-1'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
assert read(run/'result.json')['result']=='PACKAGED_CAMERA_CAPTURE_PASS';assert read(run/'metrics.json')['result']=='PACKAGED_FIXED_CAMERA_METRICS_VERIFIED'
rows=[]
for name in ('interior_oblique','bowl_waterline','shelf_detail','home_water'):
 p=run/(name+'.png');rows.append(dict(path=str(p),sha256=hashlib.sha256(p.read_bytes()).hexdigest(),actually_viewed=True))
r=dict(result='PACKAGED_LAGOON_VOLUME_VISUALLY_REVIEWED',actually_viewed=rows,observations=['Shaded sand remains more readable in current packaged oblique/shelf views; direct shadow shape retained.','Waterline view retains calm teal water and original cliff/jetty/beach relationship.','The home view remains consistent; no whole-image equality claim.','Broad uniform floor regions remain; this modest underwater fill does not finish the lagoon.'],scope='Four actual PNGs inspected. Native CSV verifies diagnostic camera transforms and mono timing. No normal-player flight, firing, boarding or VR acceptance.',whole_goal_accepted=False)
(run/'visual-review.json').write_text(json.dumps(r,indent=2)+'\n');print(r['result'])
