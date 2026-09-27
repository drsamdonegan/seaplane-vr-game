"""Summarize measured turning geometry without treating a fitted circle as clearance."""
from pathlib import Path
import json, math, sys
import numpy as np

H=Path(__file__).resolve().parent
run=sys.argv[1]
r=json.loads((H/run/'result.json').read_text())
assert r['result']!='RUNNING'
samples=r['samples']
assert samples and all(s['telemetry']['completed_physics_valid'] and s['telemetry']['controls_ready'] and not s['telemetry']['saw_non_finite'] for s in samples)
assert all(math.isfinite(v) for s in samples for v in s['local_m'])
t=[s['telemetry']['completed_simulation_time_seconds'] for s in samples]
assert all(b>=a for a,b in zip(t,t[1:]))
steady=[s for s in samples if s['phase']=='TURN' and 60<s['angle_deg']<300 and s['requested_yaw']>.99]
fit=None
if len(steady)>15:
    xy=np.array([s['local_m'] for s in steady])
    # Algebraic least-squares circle, diagnostic only; real paths are not circles.
    a=np.column_stack([2*xy[:,0],2*xy[:,1],np.ones(len(xy))])
    q=np.sum(xy*xy,axis=1)
    cx,cy,k=np.linalg.lstsq(a,q,rcond=None)[0]
    radius=math.sqrt(k+cx*cx+cy*cy)
    residual=np.sqrt((xy[:,0]-cx)**2+(xy[:,1]-cy)**2)-radius
    rates=[s['telemetry']['airspeed_mps']/math.radians(abs(s['yaw_rate_deg_s'])) for s in steady if abs(s['yaw_rate_deg_s'])>1]
    fit=dict(samples=len(steady),centre_local_m=[cx,cy],radius_m=radius,max_abs_radial_residual_m=float(np.max(abs(residual))),speed_over_yaw_rate_radius_median_m=float(np.median(rates)))
xy=np.array([s['local_m'] for s in samples])
report=dict(result=r['result'],error=r.get('error'),samples=len(samples),angle_deg=r['angle_deg'],fit=fit,
    measured_body_local_bounds_m=dict(min=xy.min(axis=0).tolist(),max=xy.max(axis=0).tolist()),
    clearance_samples=len(r['clearance']),all_part_counts=sorted(set(s['all_part_box_queries'] for s in r['clearance'])),
    blocked_samples=sum(bool(s['blocked_parts']) for s in r['clearance']),
    before=r['before'],after=r['after'],
    limits='Actual ordinary-input desktop PIE measurement only. Fitted radius is diagnostic, not full swept clearance or proof a berth turn is possible. Includes engine spin-up and coast in bounds; fit excludes them.')
(H/(run+'-analysis.json')).write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps({k:v for k,v in report.items() if k not in ('before','after')},indent=2))
