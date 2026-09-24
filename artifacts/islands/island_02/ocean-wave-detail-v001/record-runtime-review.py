"""Record review only after opening each of the four actual packaged captures."""
from pathlib import Path
import json,hashlib,shutil
H=Path(__file__).parent;R=H.parents[3];run=R/'gates/journey-package/runtime-ocean-wave-review-1'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
assert read(run/'result.json')['result']=='PACKAGED_CAMERA_CAPTURE_PASS'
assert read(run/'metrics.json')['result']=='PACKAGED_FIXED_CAMERA_METRICS_VERIFIED'
shots=[]
for name in ('aerial','offshore_approach','waterline','home_water'):
 p=run/(name+'.png');shots.append(dict(view=name,file=str(p),sha256=hashlib.sha256(p.read_bytes()).hexdigest(),visually_inspected=True));dest=H/('packaged-'+name+'.png');assert not dest.exists();shutil.copyfile(p,dest)
r=dict(result='PACKAGED_INTEGRATED_VISUALLY_REVIEWED',decision='retain_working_revision',shots=shots,
 findings=['Resolved exterior wave groups appear in the packaged aerial and offshore approach.','Arch reflection remains readable on the moving-pattern surface.','Sheltered lagoon and home water retain existing appearance.','Existing flowing cliff caustics are present; their motion is documented separately in AAA129.'],
 open_items=['NI-AAA-WATER-PALETTE129: shallow sand/water colour needs combined bed/surface investigation.','NI-AAA-SHORE-JETTY129: preserve the usable berth envelope while reviewing near-shore grading.','Final played arrival/berthing, stereo performance and user AAA visual approval remain open.'],
 scope='Four1600x900D3D11/SM5 diagnostic camera views. Startup and600frame timing records checked separately. These do not establish physical flight/taxi or VR acceptance.',whole_goal_accepted=False)
(run/'visual-review.json').write_text(json.dumps(r,indent=2)+'\n',encoding='utf-8')
for name in ('visual-review.json','startup-contract.json','combat-startup.json','metrics.json','result.json','review-plan.json','launch.json'):shutil.copyfile(run/name,H/('runtime-'+name))
print('Four actual packaged views reviewed and scoped evidence retained.')
