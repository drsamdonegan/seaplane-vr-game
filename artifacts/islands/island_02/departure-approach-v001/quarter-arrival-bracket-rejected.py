from plan import H,run
import json
lo,hi=1.,10.;tested=[run(lo),run(hi)]
assert tested[0]['final_angle_deg']<90<tested[1]['final_angle_deg'],[(r['cut_threshold_deg'],r['final_angle_deg']) for r in tested]
for _ in range(11):
    cut=(lo+hi)/2;r=run(cut);tested.append(r)
    if r['final_angle_deg']<90:lo=cut
    else:hi=cut
chosen=run((lo+hi)/2,save=True);end=chosen['final_state'];target=[-4.8,216.8]
result=dict(result='PREDICTED_COASTING_QUARTER_TURN_ONLY',chosen=chosen,search=tested,
    start_local_m=[target[0]+end[1],target[1]-end[0]],heading_offset_deg=0,target_local_m=target,
    control_rate_sensitivity=[run((lo+hi)/2,hz=hz) for hz in (30,120)],
    limits='Measured startup then unchanged force-kernel independent integration. Rudder stays+1 while coasting until speed<=.15m/s. Must check entire native path and actual inputs, including reaching staging pose from the arch. Not a gameplay pass.')
(H/'arrival-plan.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({k:v for k,v in result.items() if k not in ('search','chosen')},indent=2))
print(json.dumps({k:v for k,v in chosen.items() if k!='trajectory'},indent=2))
