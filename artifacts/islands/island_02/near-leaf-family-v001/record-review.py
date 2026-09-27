"""Record inspected still pairs and a decision grounded in the completed pilot timing."""
from pathlib import Path
import hashlib,json
H=Path(__file__).parent
def read(p): return json.loads(p.read_text())
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
pairs=[]
for view in ['a01','b04','r05','home_water','home_aerial']:
    cameras=[]
    for variant in ['baseline','candidate']:
        for index in range(3): cameras.append(read(H/f'{variant}-{view}-{index}.json'))
    assert all(x==cameras[0] for x in cameras)
    names=[f'{variant}-{view}-1.png' for variant in ['baseline','candidate']]
    pairs.append(dict(view=view,camera=cameras[0],viewed=[dict(path=name,sha256=sha(H/name)) for name in names],finding='Comparable canopy fullness, outlines and coverage; local leaf highlights/shape can differ. No conspicuous missing canopy or newly exposed gaps in these inspected stills.'))
visual=dict(result='BOUNDED_NATIVE_STILLS_REVIEWED',pairs=pairs,captured_but_not_individually_reviewed_indices=[0,2],moving_review_this_stage=False,pixel_identity_claimed=False,whole_goal_accepted=False)
(H/'visual-review.json').write_text(json.dumps(visual,indent=2)+'\n')
rows=[]
for suffix in ['A01','B04','R05']:
    name='SM_Island02_Crown_'+suffix; m=read(H/name/'manifest.json'); measure=read(H/name/'surface-summary.json')
    rows.append(dict(name=name,before_triangles=m['before_triangles'],after_triangles=m['after_triangles'],reduction_percent=100*(m['before_triangles']-m['after_triangles'])/m['before_triangles'],leaf_components=m['retained_components'],samples=measure['samples'],maximum_sampled_source_deviation_m=measure['per_component_maxima_percentiles']['surface_error_m']['100'],maximum_sampled_normal_deviation_deg=measure['per_component_maxima_percentiles']['normal_angle_deg']['100'],source_blend_sha256=m['blend_sha256']))
timing=read(H/'timing-summary.json')
decision=dict(result='NEAR_LEAF_FAMILY_PILOT_RETAINED_UNASSIGNED_EXPANSION_PAUSED',variants=rows,pilot_plants=941,original_home_plants=4695,comparison=timing['comparison'],reason='No measurable GPU improvement at home water; identical median RHI primitives and draw calls despite reduced near source geometry. Baseline drift exceeds the measured total-GPU difference. This fixed-view result does not prove the reason or characterize other cameras.',next_action='Determine which native foliage LODs/passes are actually submitted along the costly home approach, with a bounded close-view control proving the pilot LOD0 is exercised. Do not author remaining14 variants unless relevant cost improvement is demonstrated. Keep density, material/wind/shadow behavior, bounds and LOD thresholds intact.',native_reopen={'prior_R2':'verified in fresh editor1168','three_new_variants':'saved and native buffers verified in editor17304; fresh-editor reload pending before any promotion'},production_changed=False,full_family_accepted=False,performance_gain_claimed=False,whole_goal_accepted=False)
(H/'decision.json').write_text(json.dumps(decision,indent=2)+'\n')
print(decision['result'])
