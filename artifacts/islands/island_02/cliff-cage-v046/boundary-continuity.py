"""Read-only numerical sampling of declared bed-edge continuity."""
from pathlib import Path
import json,runpy,numpy as np
H=Path(__file__).parent;q=json.loads((H/'config.json').read_text());F=runpy.run_path(str(H/'surface-field.py'));edges=np.array([b['lower'] for b in q['beds'] if 12<b['lower']<30]);y=np.broadcast_to(np.linspace(175,203,150)[:,None],(150,len(edges))).ravel();s=np.tile(edges,150);z=s.copy()
for _ in range(16):z=s-.026*(y-188)-.30*np.sin((y-169)*.21)-.11*np.sin(y*.71)-.13*F['noise'](y/4,z/9,17)
v=np.c_[np.full(len(y),50.),-y,z];epsilon=1e-7;minus=v.copy();plus=v.copy();minus[:,2]-=epsilon;plus[:,2]+=epsilon;rows=[]
for name in ['parent45','shallow','runout']:
 fn=(lambda v:F['BASE']['field'](q,v,'weathered')) if name=='parent45' else (lambda v:F['field'](q,v,name));jump=np.abs(fn(plus)-fn(minus));rows.append(dict(variant=name,samples=len(y),sample_half_spacing_z_m=epsilon,maximum_across_edge_difference_m=float(jump.max()),p95_m=float(np.percentile(jump,95))))
r=dict(result='BED_BOUNDARY_CONTINUITY_SAMPLING',records=rows,note='Finite numerical samples, not a global theorem; no source mutation.');(H/'boundary-continuity.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
