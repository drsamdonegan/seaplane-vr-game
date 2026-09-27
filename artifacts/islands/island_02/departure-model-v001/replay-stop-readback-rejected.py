"""Compare an unfitted independent predictor to both recorded control trials."""
from pathlib import Path
import json,time,hashlib
import numpy as np
from model import Model,initial,heading,H
prior=H.with_name('departure-readiness-v001')
reports=[]
for number,end in ((1,70),(2,46)):
    source=prior/f'aaa194-turn-{number}/result.json';r=json.loads(source.read_text());samples=r['samples']
    ts=np.array([s['solver_elapsed_s'] for s in samples]);controls=np.array([[s['controls'][k] for k in ('yaw','throttle','pitch','roll')] for s in samples])
    on=next(s['solver_elapsed_s'] for s in samples if s['telemetry']['engine_mode']==1)
    off=next(s['solver_elapsed_s'] for s in samples if s['phase']=='STOP' and s['telemetry']['engine_mode']==4)
    before=r['before'];p0=np.array(before['position_cm'])/100
    start_index=next(i for i,t in enumerate(ts) if t>=8)
    start=samples[start_index];a=initial(start);a[:2]=np.array(start['position_cm'])[:2]/100-p0[:2]
    selected=[i for i,t in enumerate(ts) if ts[start_index]<=t<=end];predicted=[];clock=float(ts[start_index]);wall=time.perf_counter();m=Model(a)
    try:
        for i in selected:
            while clock<ts[i]-1e-10:
                dt=min(1/180,ts[i]-clock)
                # Sampled router readback is the applied command evidence. Linear
                # interpolation does not recreate the native command queue.
                u=[float(np.interp(clock,ts,controls[:,k])) for k in range(4)]
                m.step(dt,on<=clock<off,*u);clock+=dt
            predicted.append(m.value.copy())
    finally:m.close()
    pred=np.array(predicted);actual=np.array([np.array(samples[i]['position_cm'])/100-p0 for i in selected]);actual[:,2]+=p0[2]
    actual_yaw=np.array([samples[i]['telemetry']['heading_deg'] for i in selected]);dyaw=(heading(pred)-actual_yaw+180)%360-180
    actual_rpm=np.array([samples[i]['telemetry']['engine_rpm'] for i in selected]);pos=np.linalg.norm(pred[:,:2]-actual[:,:2],axis=1)
    report=dict(trial=number,start_s=float(ts[start_index]),end_s=clock,samples=len(selected),wall_s=time.perf_counter()-wall,engine_on_s=on,engine_off_s=off,
        horizontal_max_error_m=float(pos.max()),horizontal_final_error_m=float(pos[-1]),yaw_max_error_deg=float(abs(dyaw).max()),yaw_final_error_deg=float(dyaw[-1]),
        height_max_error_m=float(abs(pred[:,2]-actual[:,2]).max()),rpm_max_error=float(abs(pred[:,13]-actual_rpm).max()),
        source_sha256=hashlib.sha256(source.read_bytes()).hexdigest())
    report['bounded_replay_pass']=report['horizontal_max_error_m']<1 and report['yaw_max_error_deg']<5 and report['rpm_max_error']<20
    reports.append(report)
    np.savez_compressed(H/f'replay-{number}.npz',time=ts[selected],predicted=pred,actual=actual,actual_yaw=actual_yaw,actual_rpm=actual_rpm)
    print(json.dumps(report,indent=2),flush=True)
result=dict(result='MOVING_PREDICTOR_REPLAY_PASS' if all(r['bounded_replay_pass'] for r in reports) else 'MOVING_PREDICTOR_REPLAY_REJECTED',thresholds=dict(max_horizontal_m=1,max_yaw_deg=5,max_rpm=20),runs=reports,
    limits='Unfitted independent rigid-body integration from observed moving state at8s using current production force/powerplant code and exact saved DataAsset readback. From-rest replay was rejected and is retained separately: it does not reproduce near-rest native motion delay. No Chaos collision/contact, sleeping or command-queue emulation. Trial2 stops validation before its first sampled propeller-box contact. Model pass is not startup prediction, native trajectory clearance or gameplay acceptance.')
(H/'replay-summary.json').write_text(json.dumps(result,indent=2)+'\n')
