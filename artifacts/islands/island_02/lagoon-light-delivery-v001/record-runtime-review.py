from pathlib import Path
import json,hashlib
H=Path(__file__).parent;R=H.parents[3];run=R/'gates/journey-package/runtime-soft-light-review-1'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
m=read(run/'metrics.json');assert m['result']=='PACKAGED_FIXED_CAMERA_METRICS_VERIFIED'
notes=dict(waterline='Stronger shaded right-wall depth with visible limestone detail, warmer sunlit left wall and clear blue/turquoise water. Reflected cliff caustics remain visible.',beach_to_water='Beach and rickety jetty stay readable with reduced warm fill. Shaded cliff and caustics retain contrast; arch and existing submerged bank profile remain.',home_water='Original home beach, red seaplane and home jetty retained. No new local-fill influence observed here.')
assert set(notes)=={v['view']['name'] for v in m['views']}
r=dict(result='PACKAGED_INTEGRATED_VISUALLY_REVIEWED',opened_frames={n:dict(sha256=sha(run/(n+'.png')),finding=v) for n,v in notes.items()},package_sha256=m['package_sha256'],map_sha256=m['map_sha256'],scope='Three actual1600x900mono packaged views inspected for this one-light change; not whole-island final user approval or stereo acceptance.',whole_goal_accepted=False)
(run/'visual-review.json').write_text(json.dumps(r,indent=2)+'\n')
timing=dict(result='CURRENT_THREE_VIEW_TIMINGS_RECORDED',frames_per_view=600,csv_benchmark_command=0,views={v['view']['name']:{k:v['statistics'][k] for k in ('GPUTime','FrameTime')} for v in m['views']},scope='All1800stationary rows retained. Separate monoD3D11SM5 review; beach and home medianGPU exceed11.111ms. No causal performance improvement or VR90Hz/pacing pass.',whole_goal_accepted=False)
(H/'timing-review.json').write_text(json.dumps(timing,indent=2)+'\n');print(r['result'])
