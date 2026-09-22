"""Record only the actual packaged frames opened during AAA145."""
from pathlib import Path
import json,hashlib,shutil
H=Path(__file__).parent;R=H.parents[3];run=R/'gates/journey-package/runtime-shore-release-review-1'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
metrics=read(run/'metrics.json');assert metrics['result']=='PACKAGED_FIXED_CAMERA_METRICS_VERIFIED'
notes=dict(beach_to_water='Lower cliff caustics, rickety barrel jetty, tent and clear turquoise shallows retained. Shore colour softening present; underwater bank profile remains visible, particularly left of the jetty. This is improved contrast, not removal of all sediment contours.',lagoon_overhead='Compact wooded bowl, pale beach crescent, variable deep teal bed and rocky exterior remain coherent. No newly detached shoreline pieces observed.',entrance_taxi='Natural arch remains open with distant beach visible. Existing submerged entrance-support edge remains visible at the waterline; NI-V56-BED-01 is separate from the shoreline treatment.',waterline='Layered limestone, pale camp beach, reflections and bright lower-cliff caustics remain visible. No new material fallback or shoreline tear observed.',offshore_approach='Compact exterior, natural opening and scattered cliff-foot rocks retained. Existing entrance bed edge remains visible through shallow water.',whole_island='Wooded island mass, lagoon, beach and partially submerged outer rocks retained at distance.',home_water='Original home beach, red floatplane and home jetty retained.')
assert set(notes)=={x['view']['name'] for x in metrics['views']}
record=dict(result='PACKAGED_INTEGRATED_VISUALLY_REVIEWED',opened_frames={name:dict(sha256=sha(run/(name+'.png')),finding=note) for name,note in notes.items()},package_sha256=metrics['package_sha256'],map_sha256=metrics['map_sha256'],reference='docs/reference/new-island-compact-arch-2026-09-13/photo-6.jpg reopened; original direction retained',scope='Agent review of seven actual1600x900 packaged screenshots. Preserves accepted cliffs and prior art. Not final user visual approval, photoreal/AAA completion, played arrival or VR acceptance.',whole_goal_accepted=False)
(run/'visual-review.json').write_text(json.dumps(record,indent=2)+'\n')
prior=[]
for folder in ['canopy-distance-delivery-v001','final-review-v001']:
 for v in read(H.with_name(folder)/'runtime-metrics.json')['views']:prior.append((folder,v))
compare=[]
for v in metrics['views']:
 matches=[(folder,p) for folder,p in prior if p['view']['name']==v['view']['name'] and p['view']['position_cm']==v['view']['position_cm'] and p['view']['rotation_deg']==v['view']['rotation_deg']]
 if not matches:continue
 folder,p=matches[-1];old=p['statistics']['GPUTime'];new=v['statistics']['GPUTime'];compare.append(dict(view=v['view']['name'],prior=folder,old_gpu_ms=old,new_gpu_ms=new,median_change_pct=100*(new['median']/old['median']-1)))
r=dict(result='MATCHED_SEPARATE_RUN_TIMINGS_RECORDED',views=compare,waterline_spike=dict(gpu_ms=119.6247,frame_ms=144.1361,status='Unexplained; pacing not passed'),scope='600frames per fixed mono1600x900D3D11SM5 camera. Separate runs, no causal speedup claim. VR/stereo and played timing not measured.',whole_goal_accepted=False)
(H/'package-timing-comparison.json').write_text(json.dumps(r,indent=2)+'\n')
for name in notes:shutil.copyfile(run/(name+'.png'),H/('packaged-'+name+'.png'))
for name in ['review-plan.json','launch.json','result.json','metrics.json','startup-contract.json','combat-startup.json','visual-review.json']:
 shutil.copyfile(run/name,H/('runtime-'+name))
print(json.dumps(dict(result=record['result'],opened=len(notes),matched_timing_views=len(compare))))
