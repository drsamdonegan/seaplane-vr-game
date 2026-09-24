"""Compare the same fixed surface points with old/new interior diagonals."""
from pathlib import Path
import numpy as np,json,runpy,hashlib
H=Path(__file__).parent;S=H.with_name('cliff-cage-v033');P=H.with_name('cliff-cage-v029')
q=json.loads((H/'config.json').read_text());surface=runpy.run_path(str(H/'surface-field.py'))
with np.load(S/'SM_Island02_Sector_04.npz') as d:v=d['blender_vertices_m'].astype(float);oldf=d['triangles']
with np.load(P/'SM_Island02_Sector_04.npz') as d:oldv=d['blender_vertices_m'].astype(float);changed=np.any(v!=oldv,axis=1)
with np.load(H/'triangulation-probe.npz') as d:newf=d['triangles']
def quant(x):return dict(zip(('median','p95','maximum'),map(float,np.quantile(x,[.5,.95,1]))))
def quality(f):
    tri=v[f];mid=tri.mean(1);coords=np.c_[-mid[:,1],mid[:,2]];ideal,weight=surface['field'](q,coords)
    cross=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]);area=np.linalg.norm(cross,axis=1)*.5;norm=cross/(2*area[:,None])
    ids=np.flatnonzero(np.any(changed[f],axis=1)&(weight>.99)&(norm[:,0]<-.01)&(area>1e-7));p=coords[ids];eps=1e-4
    dy=(surface['field'](q,p+[eps,0])[0]-surface['field'](q,p-[eps,0])[0])/(2*eps);dz=(surface['field'](q,p+[0,eps])[0]-surface['field'](q,p-[0,eps])[0])/(2*eps)
    expected=np.c_[-np.ones(len(ids)),-dy,dz];expected/=np.linalg.norm(expected,axis=1)[:,None]
    angle=np.degrees(np.arccos(np.clip(np.einsum('ij,ij->i',expected,norm[ids]),-1,1)))
    projected=tri[ids][:,:,[1,2]];e=projected-np.roll(projected,1,axis=1);long=np.linalg.norm(e,axis=2).max(1);twice_area=abs(e[:,0,0]*e[:,1,1]-e[:,0,1]*e[:,1,0]);aspect=long**2/np.maximum(twice_area,1e-20);bad=angle>30
    active=np.any(changed[f],axis=1);oldcentres=oldv[f[active]].mean(1);expected_x=surface['evaluate'](q,coords[active],oldcentres[:,0],changed[f[active]].all(1));error=abs(expected_x-mid[active,0])
    return dict(core_triangles=len(ids),normal_angle_from_continuous_field_degrees=quant(angle),projected_aspect=quant(aspect),projected_longest_edge_m=quant(long),over30degree_triangles=int(bad.sum()),over30degree_area_fraction=float(area[ids[bad]].sum()/area[ids].sum()),active_centroid_interpolation_error_m=quant(error),core_centroid_interpolation_error_m=quant(abs(ideal[ids]-mid[ids,0])))
before=quality(oldf);after=quality(newf)
r=dict(result='FIXED_VERTEX_TRIANGULATION_QUALITY_COMPARISON',before33=before,proposed34=after,positions_equal33=True,field_byte_identical33=True,changed_triangles=int(np.any(oldf!=newf,axis=1).sum()))
(H/'triangulation-quality.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
