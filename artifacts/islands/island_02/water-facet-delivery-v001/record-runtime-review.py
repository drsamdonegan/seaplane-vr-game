"""Record the four original packaged images actually opened for this delivery."""
from pathlib import Path
import json,hashlib
H=Path(__file__).parent;R=H.parents[3];run=R/'gates/journey-package/runtime-water-facet-review-1'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
m=read(run/'metrics.json');assert m['result']=='PACKAGED_FIXED_CAMERA_METRICS_VERIFIED'
notes=dict(sun_patch='Sun highlight is broken into fine flowing facets over teal water; submerged detail remains visible away from glare. Fresh production and packaged appearance are consistent.',float_water='Broad rippled cliff reflections remain, with the qualified finer wave structure. Turquoise lagoon, submerged forms, small beach/camp and lower-wall caustics are visible. No new blank/missing surface observed.',arch_passage='The passage remains framed by both rock supports. Reflected light remains visible on the nearby shaded right support and distant lower wall; dark foreground water opens to a turquoise lagoon. No apparent binding regression.',home_water='Home red seaplane, jetty, beach and foreground vegetation remain present. Clear water and small repeating ripples remain consistent with the prior home rendering. No new lagoon-reflection influence observed.')
assert set(notes)=={v['view']['name'] for v in m['views']}
r=dict(result='PACKAGED_INTEGRATED_VISUALLY_REVIEWED',opened_frames={n:dict(sha256=sha(run/(n+'.png')),finding=v) for n,v in notes.items()},package_sha256=m['package_sha256'],map_sha256=m['map_sha256'],scope='Four actual1600x900mono packaged originals opened. These are stationary diagnostic cameras; H158 contains sampled sun-glint motion; H159 contains wide-view and paired GPU qualification. Not played/stereo/final user acceptance.',whole_goal_accepted=False)
(run/'visual-review.json').write_text(json.dumps(r,indent=2)+'\n')
t=dict(result='CURRENT_FOUR_VIEW_TIMINGS_RECORDED',frames_per_view=600,views={v['view']['name']:{k:v['statistics'][k] for k in ('GPUTime','FrameTime')} for v in m['views']},scope='All2400stationary rows retained and camera pose verified. MonoD3D11SM5; no paired performance improvement claim or VR90 pass. No concurrent GPU editor or profiling workload during capture.',whole_goal_accepted=False)
(H/'timing-review.json').write_text(json.dumps(t,indent=2)+'\n');print(r['result'])
