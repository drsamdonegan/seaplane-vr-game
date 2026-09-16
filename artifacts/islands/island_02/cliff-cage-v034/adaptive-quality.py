"""Independent numerical/topology review of cached adaptive geometry before save."""
from pathlib import Path
import numpy as np,json,runpy
H=Path(__file__).parent;S=H.with_name('cliff-cage-v033');P=H.with_name('cliff-cage-v029')
q=json.loads((H/'config.json').read_text());surface=runpy.run_path(str(H/'surface-field.py'))
def quant(x):return dict(zip(('median','p95','maximum'),map(float,np.quantile(x,[.5,.95,1]))))
def quality(v,f,back):
    tri=v[f].astype(float);mid=tri.mean(1);coords=np.c_[-mid[:,1],mid[:,2]];ideal,weight=surface['field'](q,coords);changed=np.any(v!=back,axis=1)
    cross=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]);area=np.linalg.norm(cross,axis=1)*.5;norm=cross/np.maximum(2*area[:,None],1e-30)
    ids=np.flatnonzero(np.any(changed[f],axis=1)&(weight>.99)&(norm[:,0]<-.01)&(area>1e-7));p=coords[ids];eps=1e-4
    dy=(surface['field'](q,p+[eps,0])[0]-surface['field'](q,p-[eps,0])[0])/(2*eps);dz=(surface['field'](q,p+[0,eps])[0]-surface['field'](q,p-[0,eps])[0])/(2*eps)
    expected=np.c_[-np.ones(len(ids)),-dy,dz];expected/=np.linalg.norm(expected,axis=1)[:,None];angle=np.degrees(np.arccos(np.clip(np.einsum('ij,ij->i',expected,norm[ids]),-1,1)))
    projected=tri[ids][:,:,[1,2]];e=projected-np.roll(projected,1,axis=1);long=np.linalg.norm(e,axis=2).max(1);area2=abs(e[:,0,0]*e[:,1,1]-e[:,0,1]*e[:,1,0]);aspect=long**2/np.maximum(area2,1e-20);bad=angle>30
    active=np.any(changed[f],axis=1);oldcentres=back[f[active]].mean(1);expected_x=surface['evaluate'](q,coords[active],oldcentres[:,0],changed[f[active]].all(1));error=abs(expected_x-mid[active,0])
    cm=(v[f]*np.array([100,-100,100],np.float32)).astype(float);native_area=np.linalg.norm(np.cross(cm[:,1]-cm[:,0],cm[:,2]-cm[:,0]),axis=1)*.5
    return dict(core_triangles=len(ids),normal_angle_from_continuous_field_degrees=quant(angle),projected_aspect=quant(aspect),projected_longest_edge_m=quant(long),over30degree_triangles=int(bad.sum()),over30degree_area_fraction=float(area[ids[bad]].sum()/area[ids].sum()),active_centroid_interpolation_error_m=quant(error),core_centroid_interpolation_error_m=quant(abs(ideal[ids]-mid[ids,0])),minimum_source_area_m2=float(area.min()),source_area_guard_failures=np.flatnonzero(area<=1e-10).tolist(),minimum_native_area_cm2=float(native_area.min()),native_zero_area_faces=np.flatnonzero(native_area<=0).tolist())
with np.load(S/'SM_Island02_Sector_04.npz') as d:v0=d['blender_vertices_m'];f0=d['triangles']
with np.load(P/'SM_Island02_Sector_04.npz') as d:back0=d['blender_vertices_m'].astype(float)
with np.load(H/'adaptive-cache.npz') as d:
    v=d['blender_vertices_m'];f=d['triangles'];back=d['parent29_surface_vertices'];capcount=int(d['common_cap_face_count']);assert np.array_equal(v[:len(v0)],v0) and np.array_equal(f[-capcount:],f0[-capcount:])
before=quality(v0,f0,back0);after=quality(v,f,back)
edges=np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]);sorted_edges=np.sort(edges,axis=1);unique,inverse,counts=np.unique(sorted_edges,axis=0,return_inverse=True,return_counts=True);signed=np.bincount(inverse,weights=np.where(edges[:,0]<edges[:,1],1,-1));nonmanifold=np.flatnonzero(counts!=2);badwinding=np.flatnonzero(signed!=0)
r=dict(result='ADAPTIVE_TRIANGULATION_QUALITY_REVIEW',before33=before,proposed34=after,all_original_positions_exact33=True,field_byte_identical33=True,nonmanifold_edge_count=len(nonmanifold),bad_winding_edge_count=len(badwinding),bad_edges=unique[np.union1d(nonmanifold,badwinding)][:100].tolist(),vertices=len(v),triangles=len(f))
(H/'adaptive-quality.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
