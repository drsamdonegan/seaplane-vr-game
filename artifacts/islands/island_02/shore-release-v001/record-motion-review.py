from pathlib import Path
import json,hashlib,shutil
H=Path(__file__).parent;R=H.parents[3];run=R/'gates/journey-package/runtime-shore-release-motion-1'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
proof=read(run/'motion-verified.json');assert proof['result']=='PACKAGED_SHORE_MOTION_VERIFIED'
record=dict(result='PACKAGED_SHORE_MOTION_REVIEWED',verified=proof,opened=['motion000.png','motion040.png','motion080.png','motion120.png'],finding='Four actual packaged frames show coherent shoreline grading, retained pebbles/jetty, changing water reflections and different cliff caustic patterns. Visible underwater bank contour remains; no new tears or detached rocks observed in sampled views.',limitations='Sixteen frames retained; four opened. Camera traverses121small steps and600CSVframes confirm120distinct actual poses. This is sampled moving-camera review, not a continuous video/frame-pacing/played/VR pass. Middle screenshots retain a small CsvProfiler text overlay; it is diagnostic UI, not game art.',whole_goal_accepted=False)
(H/'runtime-motion-review.json').write_text(json.dumps(record,indent=2)+'\n')
for p in run.glob('*.png'):shutil.copyfile(p,H/('packaged-'+p.name))
for name in ['review-plan.json','launch.json','result.json','motion-verified.json']:shutil.copyfile(run/name,H/('motion-'+name))
print(record['result'])
