"""Record actually inspected packaged views and compare matched baseline timings."""
from pathlib import Path
import json,hashlib
H=Path(__file__).parent;R=H.parents[3];D=R/'gates/journey-package';run=D/'runtime-shrub-targeted-review-1';motion=D/'runtime-shrub-targeted-motion-1';baseline=D/'runtime-shrub-baseline-1'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(p,v):p.write_text(json.dumps(v,indent=2)+'\n')
a=read(baseline/'metrics.json');b=read(run/'metrics.json');assert a['result']==b['result']=='PACKAGED_FIXED_CAMERA_METRICS_VERIFIED';paired=[]
for av in a['views']:
 bv=next(v for v in b['views'] if v['view']['name']==av['view']['name']);assert av['view']['position_cm']==bv['view']['position_cm'] and av['effective_rotation_deg']==bv['effective_rotation_deg'];paired.append(dict(view=av['view']['name'],baseline_gpu_median_ms=av['statistics']['GPUTime']['median'],candidate_gpu_median_ms=bv['statistics']['GPUTime']['median'],gpu_delta_ms=bv['statistics']['GPUTime']['median']-av['statistics']['GPUTime']['median'],baseline_frame_max_ms=av['statistics']['FrameTime']['maximum'],candidate_frame_max_ms=bv['statistics']['FrameTime']['maximum']))
for other in ('runtime-shrub-matched-old-2','runtime-shrub-matched-new-1','runtime-shrub-review-1'):
 avs=read(D/other/'metrics.json')['views']
 for av in avs:
  if av['view']['name'] not in ('shrub_close','whole_island'):continue
  bv=next(v for v in b['views'] if v['view']['name']==av['view']['name']);assert av['view']['position_cm']==bv['view']['position_cm'] and av['effective_rotation_deg']==bv['effective_rotation_deg'];paired.append(dict(comparison_run=other,view=av['view']['name'],baseline_gpu_median_ms=av['statistics']['GPUTime']['median'],candidate_gpu_median_ms=bv['statistics']['GPUTime']['median'],gpu_delta_ms=bv['statistics']['GPUTime']['median']-av['statistics']['GPUTime']['median'],baseline_frame_max_ms=av['statistics']['FrameTime']['maximum'],candidate_frame_max_ms=bv['statistics']['FrameTime']['maximum']))
write(H/'runtime-comparison.json',dict(result='MATCHED_RUNTIME_VIEWS_COMPARED',pairs=paired,scope='Current420plant targeted candidate compared with two prior-build captures and two all1009plant candidate captures;600native-pose-verified frames/view. Current startsclose/whole matching both two-view old runs and the matched V1 run. Original four-view V1 sequence included innerwall beforewhole. Same1600x900D3D11SM5 mono; not90Hz VR.',whole_goal_accepted=False))
write(run/'visual-review.json',dict(result='PACKAGED_INTEGRATED_VISUALLY_REVIEWED',images={name:sha(run/(name+'.png')) for name in ('shrub_close','inner_wall','whole_island','home_water')},baseline_images={name:sha(baseline/(name+'.png')) for name in ('shrub_close','whole_island')},observations=['The small understorey shrub has fine leaf sprays rather than large broad lobes in the matched packaged close view. This selection applies to420small plants;589larger shrubs retain their original meshes.','Aerial and lagoon views retain wooded enclosure, beach, jetty, water and reflected cliff light.','Home water remains visually consistent.','This changes intermediate foliage detail; overall planting composition and remaining environment quality are not accepted as complete.'],whole_goal_accepted=False))
assert read(motion/'motion-metrics.json')['result']=='PACKAGED_CAMERA_MOTION_VERIFIED'
write(motion/'visual-review.json',dict(result='PACKAGED_MOTION_SAMPLES_REVIEWED',actually_inspected={name:sha(motion/(name+'.png')) for name in ('wall-000','wall-090','wall-179')},scope='Three actual images from19captured moving-path samples; motion telemetry verified separately. No claim all frames, temporal aliasing or stereo inspected.',whole_goal_accepted=False))
print(json.dumps(paired))
