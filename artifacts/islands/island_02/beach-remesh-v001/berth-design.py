"""Derive a conservative source-design box from measured aircraft bounds."""
from pathlib import Path
import json,math,itertools,hashlib
import numpy as np
H=Path(__file__).parent;J=H.with_name('journey-review-v001')
root=json.loads((J/'physical-root-inspection.json').read_text())
e=np.asarray(root['extent_cm'])/100
corners=np.asarray(list(itertools.product(*[[-x,x] for x in e])))
samples=[]
for pitch,roll in itertools.product([-6,0,6],[-8,0,8]):
 p,r=map(math.radians,[pitch,roll]);cp,sp,cr,sr=math.cos(p),math.sin(p),math.cos(r),math.sin(r)
 ry=np.array([[cp,0,sp],[0,1,0],[-sp,0,cp]]);rx=np.array([[1,0,0],[0,cr,-sr],[0,sr,cr]]);rz=np.array([[0,-1,0],[1,0,0],[0,0,1]])
 samples.append(corners@(rz@ry@rx).T)
a=np.concatenate(samples);lo=a.min(0);hi=a.max(0)
center=np.array([8,213,1.265]);margin=np.array([.75,.5,.5]);heave=.5
bottom=float(center[2]+lo[2]-margin[2]-heave)
xylo=center[:2]+lo[:2]-margin[:2];xyhi=center[:2]+hi[:2]+margin[:2]
jetty=json.loads((H/'jetty-footprint.json').read_text());deck=next(r for r in jetty['bounds'] if r['role']=='deck')['local_aabb_m']
r=dict(result='MEASURED_AIRCRAFT_BERTH_DESIGN',body_half_extent_m=e.tolist(),body_center_local_m=center.tolist(),mirrored_berth_center_local_m=[-8,213,1.265],sampled_pitch_degrees=[-6,0,6],sampled_roll_degrees=[-8,0,8],design_margin_m=margin.tolist(),additional_downward_heave_allowance_m=heave,conservative_body_bottom_m=bottom,positive_berth_expanded_xy_bounds_m=[xylo.tolist(),xyhi.tolist()],protected_sediment_rectangle_m=[[-14.5,199],[14.5,218.5]],target_bed_ceiling_m=-3.001,bed_vertical_margin_after_allowances_m=bottom+3.001,nominal_nose_to_jetty_tip_m=deck[0][1]-(213+e[0]),expanded_body_to_deck_lateral_gap_m=float(xylo[0]-deck[1][0]),provenance={n:hashlib.sha256((J/n).read_bytes()).hexdigest() for n in ['physical-root-inspection.json','aircraft-envelope.json']},scope='Sampled measured aircraft box, including nominal source jetty bounds. Heave is a conservative art design allowance, not a measured wave maximum. Requires native collision, actual taxi/berth and physical water verification before promotion.',whole_goal_accepted=False)
assert xyhi[0]<=14.5 and xyhi[1]<=218.5 and xylo[0]>deck[1][0] and bottom>-3.001,r
(H/'berth-design.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
