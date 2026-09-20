"""Record four actually inspected current packaged images and scoped findings."""
from pathlib import Path
import json,hashlib
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;run=R/'gates/journey-package/runtime-lagoon-readability-review-1'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
assert read(run/'result.json')['result']=='PACKAGED_CAMERA_CAPTURE_PASS';assert read(run/'metrics.json')['result']=='PACKAGED_FIXED_CAMERA_METRICS_VERIFIED'
rows=[]
for name in ('entrance_taxi','lagoon_overhead','shelf_detail','home_water'):
 p=run/(name+'.png');rows.append(dict(path=str(p),sha256=hashlib.sha256(p.read_bytes()).hexdigest(),actually_viewed=True))
r=dict(result='PACKAGED_LAGOON_READABILITY_VISUALLY_REVIEWED',actually_viewed=rows,observations=['Current packaged entrance retains the smooth foreground water without the angular colour wedge.','Compact wooded rim and enclosed lagoon retained. Interior dark regions remain and are not solved by this targeted correction.','Shelf sand/stones remain visible through turquoise water; beach and camp retained.','Home water, plane and beach appear consistent with baseline; no whole-image pixel equality claim.'],scope='Four actual PNGs inspected. Native CSV verifies diagnostic camera transforms and mono timing. No normal-player flight, firing, boarding or VR acceptance.',whole_goal_accepted=False)
(run/'visual-review.json').write_text(json.dumps(r,indent=2)+'\n');print(r['result'])
