"""Place the checked coast policy at a freshly measured resting aircraft pose."""
from pathlib import Path
import argparse,hashlib,json,math
H=Path(__file__).parent;R=H.parents[3]
p=argparse.ArgumentParser();p.add_argument('--source',required=True);p.add_argument('--role',choices=['arrival','departure'],required=True);p.add_argument('--preflight',required=True);args=p.parse_args()
source=Path(args.source);r=json.loads(source.read_text(encoding='utf-8-sig'));observed=r.get('after',r.get('before'));assert observed
t=observed['telemetry'];assert t['engine_rpm']<5 and t['airspeed_mps']<.1 and t['controls_ready'] and t['completed_physics_valid'] and not t['saw_non_finite']
cfg=json.loads((R/'scripts/game/new_island.json').read_text())['world_transform'];angle=math.radians(cfg['yaw_deg']);c,s=math.cos(angle),math.sin(angle)
xy=[(observed['position_cm'][k]-cfg['location_cm'][k])/100 for k in (0,1)];start=[c*xy[0]+s*xy[1],-s*xy[0]+c*xy[1]]
policy=json.loads((H/'arrival-plan.json').read_text())['chosen'];a=math.radians(t['heading_deg']-cfg['yaw_deg']);c,s=math.cos(a),math.sin(a);end=policy['final_state'][:2]
target=[start[0]+c*end[0]-s*end[1],start[1]+s*end[0]+c*end[1]]
out=dict(result='ACTUAL_POSE_CURVE_PROPOSAL',role=args.role,chosen=policy,start_local_m=start,heading_offset_deg=t['heading_deg']-cfg['yaw_deg']-90,target_local_m=target,target_angle_deg=policy['final_angle_deg'],
    preflight_run_id=args.preflight,source=str(source),source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),observed=observed,
    limits='Fresh resting initial pose; measured historical startup plus validated independent moving model. Not actual curve execution. Native preflight and actual ten-second berth/exit checks required.')
(H/'curve-plan.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps({k:out[k] for k in ('role','start_local_m','heading_offset_deg','target_local_m','preflight_run_id')},indent=2))
