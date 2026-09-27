"""Propose an achievable quarter-turn approach to the swept departure position.

This does not establish arrival from the arch, or any actual in-game pass.
"""
import importlib.util,json
from pathlib import Path
H=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('turn',H/'plan-turn.py');T=importlib.util.module_from_spec(spec);spec.loader.exec_module(T)
lo,hi=30.,60.;tested=[]
for a in (lo,hi):tested.append(T.run(a))
assert tested[0]['final_angle_deg']<90<tested[1]['final_angle_deg']
for _ in range(10):
    mid=(lo+hi)/2;r=T.run(mid);tested.append(r)
    if r['final_angle_deg']<90:lo=mid
    else:hi=mid
r=T.run((lo+hi)/2,save=True);end=r['final_state'];target=[-4.8,216.8]
start=[target[0]+end[1],target[1]-end[0]]
result=dict(result='PREDICTED_QUARTER_TURN_APPROACH_ONLY',chosen=r,search=tested,
    control_rate_sensitivity=[T.run((lo+hi)/2,hz) for hz in (30,120)],
    start_local_m=start,heading_offset_deg=0,target_local_m=target,
    limits='Empirical startup, production-force independent moving integration. Hypothetical rest start; reaching this staging pose from the arch remains unplanned. Requires native full-path sweep and actual inputs. Not an arrival/departure pass.')
(H/'arrival-plan.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(dict(start_local_m=start,target_local_m=target,cut_threshold_deg=r['cut_threshold_deg'],cut=r['cut'],final_angle_deg=r['final_angle_deg'],final_state=end),indent=2))
