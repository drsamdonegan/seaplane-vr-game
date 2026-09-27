"""Summarize retained actual-flight samples without changing acceptance receipts."""
import argparse,json,math
from pathlib import Path

def summary(p):
    r=json.loads(p.read_text());samples=r.get('samples',[])
    if not samples:return {'result':r['result'],'samples':0}
    first,last=samples[0],samples[-1]
    events=r.get('events',[])
    lift=next((e['solver_seconds'] for e in events if e['event']=='LIFTOFF'),None)
    airborne=r.get('airborne_seconds');touch=None if lift is None or airborne is None else lift+airborne
    takeoff=next((e for e in events if e['event']=='TAKEOFF'),None)
    def nearest(t):return min(samples,key=lambda s:abs(s['telemetry']['completed_simulation_time_seconds']-t))
    def distance(a,b):return math.dist(a['position_cm'][:2],b['position_cm'][:2])/100
    result=dict(receipt=str(p),recorded_result=r['result'],error=r.get('error'),samples=len(samples),airborne_s=airborne,
        approximate_max_sample_interval_s=max(b['seconds']-a['seconds'] for a,b in zip(samples,samples[1:])),
        max_speed_mps=max(s['telemetry']['airspeed_mps'] for s in samples),nonfinite=any(s['telemetry']['saw_non_finite'] for s in samples),
        last_speed_mps=last['telemetry']['airspeed_mps'],last_engine_rpm=last['telemetry']['engine_rpm'],last_position_cm=last['position_cm'])
    if r.get('after'):
        after=r['after']
        result.update(final_readback_speed_mps=after['telemetry']['airspeed_mps'],final_readback_engine_rpm=after['telemetry']['engine_rpm'],final_readback_position_cm=after['position_cm'])
    if lift is not None and takeoff:
        result['takeoff_approx_horizontal_m']=distance(nearest(takeoff['solver_seconds']),nearest(lift))
        result['liftoff_speed_mps']=nearest(lift)['telemetry']['airspeed_mps']
    if touch is not None:
        landing=nearest(touch);result.update(touchdown_position_cm=landing['position_cm'],touchdown_speed_mps=landing['telemetry']['airspeed_mps'],rollout_to_last_sample_m=distance(landing,last))
        flight=[s for s in samples if lift<=s['telemetry']['completed_simulation_time_seconds']<=touch]
        result['airborne_ground_track_m']=sum(distance(a,b) for a,b in zip(flight,flight[1:]))
        contacts=[s for s in samples if s['telemetry']['completed_simulation_time_seconds']>lift and s['telemetry']['wet_probes']>0]
        if contacts:
            index=samples.index(contacts[0]);result['last_dry_descent_mps']=samples[index-1]['velocity_cm_s'][2]/100
    result['interpretation']='Approximate metrics from retained 0.2 s samples; original result is preserved. Does not prove jetty, manual/headset flight or destination arrival.'
    return result

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('receipt',type=Path);parser.add_argument('--output',type=Path)
    a=parser.parse_args();text=json.dumps(summary(a.receipt),indent=2)
    if a.output:
        if a.output.exists():raise RuntimeError('Retain prior summary')
        a.output.write_text(text+'\n',encoding='utf-8')
    print(text)
