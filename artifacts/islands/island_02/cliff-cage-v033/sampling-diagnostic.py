"""Read-only diagnosis of existing triangles sampling the narrow bedding field."""
from pathlib import Path
import numpy as np,json,runpy,hashlib
H=Path(__file__).parent
q=json.loads((H/'config.json').read_text());surface=runpy.run_path(str(H/'surface-field.py'))
with np.load(H/'SM_Island02_Sector_04.npz') as d:v=d['blender_vertices_m'].astype(float);f=d['triangles']
with np.load(H.with_name('cliff-cage-v029')/'SM_Island02_Sector_04.npz') as d:changed=np.any(v!=d['blender_vertices_m'],axis=1)
tri=v[f];mid=tri.mean(1);coords=np.c_[-mid[:,1],mid[:,2]];ideal,weight=surface['field'](q,coords)
cross=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]);area=np.linalg.norm(cross,axis=1)*.5;norm=cross/(2*area[:,None])
ids=np.flatnonzero(np.any(changed[f],axis=1)&(weight>.99)&(norm[:,0]<-.01)&(area>1e-7));p=coords[ids]
eps=1e-4;dy=(surface['field'](q,p+[eps,0])[0]-surface['field'](q,p-[eps,0])[0])/(2*eps);dz=(surface['field'](q,p+[0,eps])[0]-surface['field'](q,p-[0,eps])[0])/(2*eps)
expected=np.c_[-np.ones(len(ids)),-dy,dz];expected/=np.linalg.norm(expected,axis=1)[:,None]
angle=np.degrees(np.arccos(np.clip(np.einsum('ij,ij->i',expected,norm[ids]),-1,1)))
projected=tri[ids][:,:,[1,2]];e=projected-np.roll(projected,1,axis=1);long=np.linalg.norm(e,axis=2).max(1);twice_area=abs(e[:,0,0]*e[:,1,1]-e[:,0,1]*e[:,1,0]);aspect=long**2/np.maximum(twice_area,1e-20)
def quant(x):return dict(zip(('median','p95','maximum'),map(float,np.quantile(x,[.5,.95,1]))))
bad=angle>30;chosen=np.argsort(-angle)[:25]
result=dict(result='EXISTING_TOPOLOGY_SAMPLING_DIAGNOSIS',source_sha256=hashlib.sha256((H/q['candidate']).read_bytes()).hexdigest(),core_triangles=len(ids),normal_angle_from_continuous_field_degrees=quant(angle),projected_aspect=quant(aspect),projected_longest_edge_m=quant(long),over30degree_triangles=int(bad.sum()),over30degree_area_fraction=float(area[ids[bad]].sum()/area[ids].sum()),worst=[dict(face=int(ids[i]),angle=float(angle[i]),projected_aspect=float(aspect[i]),longest_projected_edge_m=float(long[i]),area_m2=float(area[ids[i]]),centroid=mid[ids[i]].tolist()) for i in chosen],scope='Local analytic tangent versus actual flat triangle, in full-weight core. Curved-field approximation diagnostic, not native visual or normal encoding failure.')
(H/'sampling-diagnostic.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items() if k!='worst'}))
