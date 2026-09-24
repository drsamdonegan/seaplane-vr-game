from pathlib import Path
import json,hashlib,shutil
H=Path(__file__).parent;R=H.parents[3];run=R/'gates/journey-package/runtime-beach-remesh-review-1'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
assert read(run/'result.json')['result']=='PACKAGED_CAMERA_CAPTURE_PASS'
assert read(run/'metrics.json')['result']=='PACKAGED_FIXED_CAMERA_METRICS_VERIFIED'
shots=[]
for name in ('shore_close','shore_profile','shore_float','wall_right'):
 p=run/(name+'.png');shots.append(dict(view=name,file=str(p),sha256=hashlib.sha256(p.read_bytes()).hexdigest(),visually_inspected=True));dest=H/('packaged-'+name+'.png');assert not dest.exists();shutil.copyfile(p,dest)
r=dict(result='PACKAGED_INTEGRATED_VISUALLY_REVIEWED',decision='retain_working_revision',shots=shots,
 findings=['Remeshed beach grade and reseated stones are visible in packaged close/profile/float views.','The broader submerged sandy surface matches the retained native revision.','Cliff ripple-light pattern is present above the waterline, with unchanged rock detail. Native motion evidence remains the separate40frame wall sequence.'],
 open_items=['NI-AAA-WATER-PALETTE129: shallow bed reads greener than reference turquoise.','NI-AAA-SHORE-JETTY129: near-berth submerged bank remains steep.','NI-AAA-PERF-SHORE129: shore_close mono GPU median11.0229ms,p9511.1411ms; insufficient evidence for native90Hz stereo acceptance.'],
 scope='Four1600x900D3D11/SM5 diagnostic camera views. Initial player/aircraft/ramp and rival startup checked separately. Not physical input, taxi/flight, dynamic berth, headset or final user acceptance.',whole_goal_accepted=False)
(run/'visual-review.json').write_text(json.dumps(r,indent=2)+'\n',encoding='utf-8')
for name in ('visual-review.json','startup-contract.json','combat-startup.json','metrics.json','result.json','review-plan.json','launch.json'):shutil.copyfile(run/name,H/('runtime-'+name))
print('Four packaged views reviewed and scoped receipts retained.')
