"""Plan a bounded half-turn using measured startup plus the replay-checked kernel.

This is a proposal only. Native swept clearance and actual input execution remain
required. Near-rest startup is measured, not predicted by the independent solver.
"""
import json,math,time
import numpy as np
from scipy.spatial.transform import Rotation
from model import Model,initial,heading,H
prior=H.with_name('departure-readiness-v001')
def load_start(number):
    r=json.loads((prior/f'aaa194-turn-{number}/result.json').read_text());before=r['before'];p0=np.array(before['position_cm'])/100
    rotate=Rotation.from_euler('z',-before['telemetry']['heading_deg'],degrees=True)
    rows=[]
    for record,t in [(before,0)]+[(s,s['solver_elapsed_s']) for s in r['samples'] if s['solver_elapsed_s']<8.11]:
        a=initial(record);a[:2]=np.array(record['position_cm'])[:2]/100-p0[:2]
        a[:3]=rotate.apply(a[:3]);a[3:7]=(rotate*Rotation.from_quat(a[3:7])).as_quat();a[7:10]=rotate.apply(a[7:10]);a[10:13]=rotate.apply(a[10:13])
        rows.append((t,a))
    return rows
startup=load_start(1);other=load_start(2)
ts=np.linspace(0,8,161);sa=np.array([v for _,v in startup]);sb=np.array([v for _,v in other]);ta=np.array([t for t,_ in startup]);tb=np.array([t for t,_ in other])
diff=np.column_stack([np.interp(ts,ta,sa[:,k])-np.interp(ts,tb,sb[:,k]) for k in range(2)])
startup_summary=dict(actual_trials=[1,2],max_aligned_position_difference_m=float(np.linalg.norm(diff,axis=1).max()),scope='Two observed rest-to-motion starts under full rudder and idle engine, rigidly aligned for comparison. This is not a guaranteed startup envelope.')
(H/'startup-comparison.json').write_text(json.dumps(startup_summary,indent=2)+'\n')
print('STARTUP',json.dumps(startup_summary),flush=True)
def run(cut_angle,hz=60,save=False):
    begin=next((t,a) for t,a in startup if t>=8)
    clock=float(begin[0]);a=begin[1];m=Model(a);angle=float(heading(a));previous=angle;next_control=clock;next_sample=clock
    cut=None;engine=True;yaw=1;record=[[t,*v.tolist(),0,0,0,0] for t,v in startup if t<clock]
    while clock<90-1e-9:
        if clock>=next_control-1e-9:
            value=m.value;now=float(heading(value));angle+=(now-previous+180)%360-180;previous=now
            if cut is None and angle>=cut_angle:cut=dict(time_s=clock,angle_deg=angle,state=value.tolist())
            engine=cut is None;yaw=1 if engine else (-1 if np.linalg.norm(value[7:10])>.15 else 0)
            next_control+=1/hz
        dt=min(1/180,next_control-clock,90-clock);m.step(dt,engine,yaw,throttle=1.2234621863171924e-05);clock+=dt
        if clock>=next_sample:
            record.append([clock,*m.value.tolist()]);next_sample+=.1
    end=m.value.copy();m.close();end_angle=angle+float((heading(end)-previous+180)%360-180)
    points=np.array([r[1:3] for r in record])
    result=dict(cut_threshold_deg=cut_angle,control_hz=hz,cut=cut,final_angle_deg=end_angle,final_state=end.tolist(),body_bounds_relative_m=dict(min=points.min(axis=0).tolist(),max=points.max(axis=0).tolist()))
    if save:result['trajectory_columns']=['seconds','x','y','z','qx','qy','qz','qw','vx','vy','vz','wx','wy','wz','rpm','engine_mode','wet_probes','thrust','torque_z','model_time'];result['trajectory']=record
    return result
def main():
    tested=[]
    lo,hi=50.,160.
    for cut in (lo,hi):
        v=run(cut);tested.append(v);print('BOUND',cut,v['final_angle_deg'],flush=True)
    assert tested[0]['final_angle_deg']<180<tested[1]['final_angle_deg']
    for _ in range(10):
        cut=(lo+hi)/2;v=run(cut);tested.append(v)
        if v['final_angle_deg']<180:lo=cut
        else:hi=cut
    chosen=run((lo+hi)/2,save=True)
    variation=[run((lo+hi)/2,hz) for hz in (30,120)]
    result=dict(result='PREDICTED_HALF_TURN_ONLY',chosen=chosen,search=tested,control_rate_sensitivity=variation,startup=startup_summary,
        candidate_berth=dict(local_m=[-4.8,218],heading_offset_left_of_inbound_deg=[30,40,50]),
        limits='Empirical startup then independent production-force integration. No scene contacts.30/60/120Hz sensitivity is not an exhaustive error bound. Must inspect full native swept paths, including coast, plus close-berth geometry and an achievable arrival before any gameplay pass.')
    (H/'turn-plan.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:v for k,v in chosen.items() if k!='trajectory'},indent=2),flush=True)

if __name__=='__main__':main()
