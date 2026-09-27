from plan import H,run
import json,math
chosen=run(None,cut_seconds=8.1,save=True);end=chosen['final_state'];target=[-4.8,216.8]
theta=180-chosen['final_angle_deg'];c,s=math.cos(math.radians(theta)),math.sin(math.radians(theta))
start=[target[0]-(c*end[0]-s*end[1]),target[1]-(s*end[0]+c*end[1])]
result=dict(result='PREDICTED_COASTING_QUARTER_TURN_ONLY',chosen=chosen,
    start_local_m=start,heading_offset_deg=theta-90,target_local_m=target,
    control_rate_sensitivity=[run(None,cut_seconds=8.1,hz=hz) for hz in (30,120)],
    limits='Measured startup then unchanged force-kernel independent integration. Engine cut8.1s after start request; rudder stays+1 while coasting until speed<=.15m/s. No early threshold cut during empirical startup. Must check entire native path and actual inputs, including reaching staging pose from arch. Not a gameplay pass.')
(H/'arrival-plan.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({k:v for k,v in result.items() if k not in ('chosen','control_rate_sensitivity')},indent=2))
print(json.dumps({k:v for k,v in chosen.items() if k!='trajectory'},indent=2))
