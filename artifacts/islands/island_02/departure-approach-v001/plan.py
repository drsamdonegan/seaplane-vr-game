"""Explore coasting steering with unchanged AAA195 production-force diagnostic.

No native route acceptance. Startup is measured; no from-rest model claim.
"""
from pathlib import Path
import json,math,sys
import numpy as np
from scipy.spatial.transform import Rotation
H=Path(__file__).parent;P=H.with_name('departure-model-v001');sys.path.insert(0,str(P))
from model import Model,initial,heading
record=json.loads((H.with_name('departure-readiness-v001')/'aaa194-turn-1/result.json').read_text())
before=record['before'];p0=np.array(before['position_cm'])/100
rotate=Rotation.from_euler('z',-before['telemetry']['heading_deg'],degrees=True)
startup=[]
for r,t in [(before,0)]+[(s,s['solver_elapsed_s']) for s in record['samples'] if s['solver_elapsed_s']<8.11]:
    a=initial(r);a[:2]=np.array(r['position_cm'])[:2]/100-p0[:2];a[:3]=rotate.apply(a[:3])
    a[3:7]=(rotate*Rotation.from_quat(a[3:7])).as_quat();a[7:10]=rotate.apply(a[7:10]);a[10:13]=rotate.apply(a[10:13]);startup.append((t,a))

def run(cut_angle,coast_yaw=1,hz=60,end=90,save=False,cut_seconds=None):
    clock,a=next((t,a) for t,a in startup if t>=8);clock=float(clock);m=Model(a)
    next_control=clock;next_sample=clock;angle=float(heading(a));previous=angle;cut=None
    engine=True;yaw=1;rows=[[t,*v.tolist(),0,0,0,0] for t,v in startup if t<clock]
    while clock<end-1e-9:
        if clock>=next_control-1e-9:
            v=m.value;now=float(heading(v));angle+=(now-previous+180)%360-180;previous=now
            if cut is None and (clock>=cut_seconds if cut_seconds is not None else angle>=cut_angle):cut=dict(time_s=clock,angle_deg=angle,state=v.tolist())
            engine=cut is None;yaw=1 if engine else (coast_yaw if np.linalg.norm(v[7:10])>.15 else 0)
            next_control+=1/hz
        dt=min(1/180,next_control-clock,end-clock);m.step(dt,engine,yaw,throttle=1.2234621863171924e-05);clock+=dt
        if clock>=next_sample:rows.append([clock,*m.value.tolist()]);next_sample+=.1
    final=m.value.copy();m.close();angle+=(float(heading(final))-previous+180)%360-180;xy=np.array([row[1:3] for row in rows])
    result=dict(cut_threshold_deg=cut_angle,cut_seconds=cut_seconds,coast_yaw=coast_yaw,control_hz=hz,cut=cut,final_angle_deg=angle,final_state=final.tolist(),body_bounds_relative_m=dict(min=xy.min(axis=0).tolist(),max=xy.max(axis=0).tolist()))
    if save:result['trajectory']=rows
    return result

def main():
    rows=[]
    for cut in (10,20,35,50,70):
        r=run(cut);rows.append(r);print(json.dumps({k:r[k] for k in ('cut_threshold_deg','final_angle_deg','body_bounds_relative_m')}),flush=True)
    (H/'coast-exploration.json').write_text(json.dumps(dict(result='OFFLINE_COAST_POLICY_EXPLORATION',runs=rows),indent=2)+'\n')
if __name__=='__main__':main()
