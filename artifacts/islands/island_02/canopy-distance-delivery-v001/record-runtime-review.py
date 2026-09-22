"""Record findings only after opening all eight completed packaged captures."""
from pathlib import Path
import json,hashlib,shutil
H=Path(__file__).parent;R=H.parents[3];run=R/'gates/journey-package/runtime-canopy-distance-review-1'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
assert read(run/'result.json')['result']=='PACKAGED_CAMERA_CAPTURE_PASS'
assert read(run/'metrics.json')['result']=='PACKAGED_FIXED_CAMERA_METRICS_VERIFIED'
review=read(H/'visual-findings.json');assert review['all_views_opened']
shots=[]
for name in ('shore_float','lagoon_overhead','entrance_taxi','whole_island','waterline','home_water','cliff_crown_transition','canopy_pilot_close'):
 p=run/(name+'.png');shots.append(dict(view=name,file=str(p),sha256=hashlib.sha256(p.read_bytes()).hexdigest(),visually_inspected=True));dest=H/('packaged-'+name+'.png');assert not dest.exists();shutil.copyfile(p,dest)
r=dict(result='PACKAGED_INTEGRATED_VISUALLY_REVIEWED',decision=review['decision'],shots=shots,findings=review['findings'],open_items=review['open_items'],scope='Eight1600x900D3D11/SM5 stationary debug-camera views;600frame pose-verified timing for each. Not actual arrival/berthing or stereo acceptance.',whole_goal_accepted=False)
(run/'visual-review.json').write_text(json.dumps(r,indent=2)+'\n',encoding='utf-8')
for name in ('visual-review.json','startup-contract.json','combat-startup.json','metrics.json','result.json','review-plan.json','launch.json'):shutil.copyfile(run/name,H/('runtime-'+name))
old=read(H.with_name('terrain-distance-delivery-v001')/'runtime-metrics.json');new=read(run/'metrics.json');comparisons=[]
for row in new['views']:
 previous=next((v for v in old['views'] if v['view']['name']==row['view']['name']),None)
 if previous:
  for key in ('position_cm','rotation_deg'):assert previous['view'][key]==row['view'][key]
  a=previous['statistics']['GPUTime']['median'];b=row['statistics']['GPUTime']['median'];comparisons.append(dict(view=row['view']['name'],previous_gpu_median_ms=a,current_gpu_median_ms=b,change_ms=b-a,change_percent=100*(b-a)/a))
(H/'package-timing-comparison.json').write_text(json.dumps(dict(result='MATCHED_PACKAGED_CAMERAS_COMPARED',comparisons=comparisons,scope='Same poses/settings but separate runs; no bracketed baseline, no causal attribution of small differences. AAA137 ABA/BAB supports the separate editor cost finding. Not stereo90Hz.'),indent=2)+'\n')
print(json.dumps(comparisons))
