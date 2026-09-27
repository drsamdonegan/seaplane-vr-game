"""Plan ordinary-input travel from the measured arch stop to the approach start."""
from plan import H,Model,heading,startup,record
import json,math,time
import numpy as np
from scipy.optimize import least_squares
cfg=json.loads((H.parents[3]/'scripts/game/new_island.json').read_text())
origin=np.array(cfg['world_transform']['location_cm'][:2])/100;theta=math.radians(cfg['world_transform']['yaw_deg']);c,s=math.cos(theta),math.sin(theta)
world=np.array(record['before']['position_cm'][:2])/100-origin
start_local=np.array([c*world[0]+s*world[1],-s*world[0]+c*world[1]])
start_heading=record['before']['telemetry']['heading_deg']-cfg['world_transform']['yaw_deg']
arrival=json.loads((H/'arrival-plan.json').read_text());offset=65;berth=np.array([-4.8,217.8])
turn=arrival['chosen']['final_angle_deg'];a=math.radians(90+offset-turn);c,s=math.cos(a),math.sin(a);delta=np.array(arrival['chosen']['final_state'][:2])
target=berth-np.array([c*delta[0]-s*delta[1],s*delta[0]+c*delta[1]])
theta=math.radians(start_heading);c,s=math.cos(theta),math.sin(theta);d=target-start_local
target_relative=np.array([c*d[0]+s*d[1],-s*d[0]+c*d[1]]);target_angle=90+offset-turn-start_heading

def run(first_angle,cut_time,save=False,control_angle=None):
    if control_angle is None:control_angle=target_angle
    clock,initial=next((t,a) for t,a in startup if t>=8);m=Model(initial)
    next_control=clock;next_sample=clock;angle=float(heading(initial));previous=angle;changed=False;change=None
    rows=[[t,*v.tolist(),0,0,0,0] for t,v in startup if t<clock]
    while clock<110-1e-9:
        if clock>=next_control-1e-9:
            v=m.value;now=float(heading(v));angle+=(now-previous+180)%360-180;previous=now
            if angle>=first_angle and not changed:changed=True;change=clock
            engine=clock<cut_time
            yaw=1 if not changed else float(np.clip((control_angle-angle)/25-math.degrees(v[12])*.25,-1,1))
            if not engine and np.linalg.norm(v[7:10])<=.15:yaw=0
            next_control+=1/60
        dt=min(1/180,next_control-clock,110-clock);m.step(dt,engine,yaw,throttle=1.2234621863171924e-05);clock+=dt
        if clock>=next_sample:rows.append([clock,*m.value.tolist()]);next_sample+=.1
    final=m.value.copy();m.close();angle+=(float(heading(final))-previous+180)%360-180
    r=dict(first_angle_deg=float(first_angle),cut_time_s=float(cut_time),control_angle_deg=float(control_angle),change_time_s=change,final_state=final.tolist(),final_angle_deg=angle,error_xy_m=(final[:2]-target_relative).tolist())
    if save:r['trajectory']=rows
    return r

if __name__=='__main__':
    trials=[]
    for a,t in ((25,35),(45,35),(65,35),(45,45)):
        r=run(a,t);trials.append(r);print(json.dumps({k:v for k,v in r.items() if k!='final_state'}),flush=True)
    result=dict(result='STAGING_EXPLORATION_ONLY',start_local_m=start_local.tolist(),start_local_heading_deg=start_heading,target_local_m=target.tolist(),target_local_heading_deg=90+offset-turn,target_relative_m=target_relative.tolist(),target_angle_deg=target_angle,trials=trials)
    (H/'staging-exploration.json').write_text(json.dumps(result,indent=2)+'\n')
