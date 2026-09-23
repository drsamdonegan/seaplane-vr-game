"""Quantify the analytical section-weight jump. No mesh/material mutation."""
from pathlib import Path
import numpy as np,json
H=Path(__file__).parent
a=np.load(H/'native-expectations.npz');v=a['vertices_cm'].astype(float)*.01;f=a['triangles'];mat=a['material_indices'];mask=np.load(H/'local-material-proposal.npz')['influence']
edges={}
for i in np.flatnonzero(mat>=5):
 for j,k in ((0,1),(1,2),(2,0)):
  edge=tuple(sorted((int(f[i,j]),int(f[i,k]))));edges.setdefault(edge,[]).append(int(i))
def smooth(lo,hi,x):
 t=np.clip((x-lo)/(hi-lo),0,1);return t*t*(3-2*t)
rows=[]
for edge,faces in edges.items():
 if len(faces)!=2 or mat[faces[0]]==mat[faces[1]]:continue
 p=v[list(edge)].mean(axis=0);x,y,z=p;depth=-z*100
 spatial=smooth(5,11,x)*(1-smooth(39,48,x))*smooth(58,68,y)*(1-smooth(125,138,y))*smooth(25,30,depth)*(1-smooth(1600,2100,depth))
 influence=float(mask[list(edge)].mean());blend=float(spatial*influence)
 rows.append(dict(vertices=list(edge),faces=faces,midpoint_local_m=p.tolist(),uv1_influence=influence,world_mask=float(spatial),effective_region=blend,original_section_weight_jump=1-blend))
out=dict(result='SECTION_WEIGHT_DISCONTINUITY_IDENTIFIED',cross_section_edges=len(rows),nonzero_jump_edges=sum(r['original_section_weight_jump']>1e-6 for r in rows),jump_above_point_one_edges=sum(r['original_section_weight_jump']>.1 for r in rows),full_unblended_edges=sum(r['original_section_weight_jump']>.99999 for r in rows),maximum_jump=max(r['original_section_weight_jump'] for r in rows),rows=rows,scope='At each shared 5/6 edge midpoint, Original=0 versus 1 gives output weight difference 1-region under equal sediment inputs. This proves the graph does not enforce section continuity in its partial mask. Not a pixel-to-edge registration and not proof all observed artifacts share this cause. Normal/sampler and water-reflection differences may remain.',next='Inspect the visible serrated segment against these source edges. Replace the discontinuous Original section selector within the wet transition by one shared continuous source-space field, preserving the outer boundary and dry original bindings. Do not enlarge the footprint or smear approved dry cliffs blindly.')
(H/'boundary-diagnosis.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({k:v for k,v in out.items() if k!='rows'}))
