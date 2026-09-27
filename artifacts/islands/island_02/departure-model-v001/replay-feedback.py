"""Compare predicted feedback pilots to native trials; no fitted physical parameters.

Sparse0.1s router samples miss the exact discontinuity from full rudder to braking.
Recompute the recorded pilot equations at a declared control rate instead of
inventing a linear interpolation through that discontinuity.
"""
import json,math,hashlib,time
import numpy as np
from model import Model,initial,heading,H
reports=[]
for number,end in ((1,70),(2,46)):
 for hz in (30,60,120):
    source=H.with_name('departure-readiness-v001')/f'aaa194-turn-{number}/result.json'
    r=json.loads(source.read_text());samples=r['samples'];before=r['before']
    p0=np.array(before['position_cm'])/100
    ts=np.array([s['solver_elapsed_s'] for s in samples]);i0=next(i for i,t in enumerate(ts) if t>=8)
    a=initial(samples[i0]);a[:2]=np.array(samples[i0]['position_cm'])[:2]/100-p0[:2]
    selected=[i for i,t in enumerate(ts) if ts[i0]<=t<=end];m=Model(a);clock=float(ts[i0]);angle=samples[i0]['angle_deg'];previous=float(heading(a));next_control=clock
    yaw=1;engine=True;stop=False;cut=None;predicted=[];start_wall=time.perf_counter()
    placement=json.loads((H.parents[3]/'scripts/game/new_island.json').read_text())['world_transform']
    theta=math.radians(placement['yaw_deg']);c,s=math.cos(theta),math.sin(theta)
    def local(v):
        xy=v[:2]+p0[:2]-np.array(placement['location_cm'][:2])/100
        return [c*xy[0]+s*xy[1],-s*xy[0]+c*xy[1]]
    try:
      for i in selected:
        while clock<ts[i]-1e-10:
            if clock>=next_control-1e-10:
                v=m.value;h=float(heading(v));angle+=(h-previous+180)%360-180;previous=h
                speed=float(np.linalg.norm(v[7:10]));rate=math.degrees(v[12]);remaining=360-angle
                x,y=local(v)
                condition=angle>=340 if number==1 else abs(remaining)<3 and abs(rate)<.5
                if not stop and (condition or abs(x)>42 or not 115<y<192 or clock>85):stop=True;cut=clock
                yaw=1 if remaining>(50 if number==1 else 110) and not stop else float(np.clip(remaining/(30 if number==1 else 25)-rate*(.09 if number==1 else .25),-1,1))
                engine=not stop
                if speed<=.15 and not engine:yaw=0
                next_control+=1/hz
            dt=min(1/180,ts[i]-clock,next_control-clock)
            m.step(dt,engine,yaw,throttle=1.2234621863171924e-05);clock+=dt
        predicted.append(m.value.copy())
    finally:m.close()
    pred=np.array(predicted);actual=np.array([np.array(samples[i]['position_cm'])/100-p0 for i in selected]);actual[:,2]+=p0[2]
    actual_yaw=np.array([samples[i]['telemetry']['heading_deg'] for i in selected]);error=(heading(pred)-actual_yaw+180)%360-180
    pos=np.linalg.norm(pred[:,:2]-actual[:,:2],axis=1);actual_rpm=np.array([samples[i]['telemetry']['engine_rpm'] for i in selected])
    row=dict(trial=number,control_hz=hz,start_s=float(ts[i0]),end_s=clock,predicted_cut_s=cut,native_cut_s=r['events'][0]['solver_elapsed_s'],horizontal_max_error_m=float(pos.max()),yaw_max_error_deg=float(abs(error).max()),rpm_max_error=float(abs(pred[:,13]-actual_rpm).max()),wall_s=time.perf_counter()-start_wall)
    row['replay_pass']=row['horizontal_max_error_m']<1 and row['yaw_max_error_deg']<5 and row['rpm_max_error']<20
    reports.append(row);np.savez_compressed(H/f'feedback-{number}-{hz}.npz',time=ts[selected],predicted=pred,actual=actual,actual_yaw=actual_yaw,actual_rpm=actual_rpm)
    print(json.dumps(row),flush=True)
result=dict(result='MOVING_FEEDBACK_REPLAY_PASS' if all(r['replay_pass'] for r in reports) else 'MOVING_FEEDBACK_REPLAY_REJECTED',thresholds=dict(max_horizontal_m=1,max_yaw_deg=5,max_rpm=20),runs=reports,
    limits='Independent integrator and exact recorded pilot feedback equations. Starts at observed8s moving state, not a from-rest prediction. No Chaos collision/contact/sleep emulation. Trial2 ends before first sampled propeller-box contact.30/60/120Hz control-rate sensitivity is not an exhaustive uncertainty bound or native route acceptance.')
(H/'feedback-summary.json').write_text(json.dumps(result,indent=2)+'\n')
