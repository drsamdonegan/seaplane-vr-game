"""Read-only profile proposal from freshly verified source arrays, before MCP authoring."""
from pathlib import Path
import json,numpy as np,hashlib
from scipy.spatial import cKDTree
H=Path(__file__).parent;P=H.with_name('beach-polish-v001')
def sha(p):
 with p.open('rb') as s:return hashlib.file_digest(s,'sha256').hexdigest()
cfg=json.loads((H/'profile-config.json').read_text());inspection=json.loads((H/'inspection.json').read_text());assert inspection['sha256']==cfg['source_sha256']
assert sha(P/'terrain-before.npz')==json.loads((P/'source-inspection.json').read_text())['mesh_archive_sha256']
d=np.load(P/'terrain-before.npz');v=d['vertices'];f=d['faces'];mat=d['materials'];beach=np.isin(mat,cfg['material_slots']);protected=np.zeros(len(v),bool);protected[np.unique(f[~beach])]=True
eligible=np.unique(f[beach]);z=v[:,2];y=-v[:,1];x=v[:,0];mask=(~protected)&(z<0)&(z>-cfg['deep_fixed_m'])&(abs(x)<cfg['outer_x_m'])&(y>cfg['outer_y_m'])&(y<cfg['maximum_y_m']);ids=np.flatnonzero(mask)
def smooth(t):
 t=np.clip(t,0,1);return t*t*t*(t*(t*6-15)+10)
distance=cKDTree(v[protected]).query(v[ids])[0];lo,hi=cfg['protected_vertex_distance_m'];fade=smooth((distance-lo)/(hi-lo))*smooth((cfg['outer_x_m']-abs(x[ids]))/(cfg['outer_x_m']-cfg['full_x_m']))*smooth((y[ids]-cfg['outer_y_m'])/(cfg['full_y_m']-cfg['outer_y_m']))
depth=-z[ids];ratio=cfg['near_surface_slope_ratio']+(1-cfg['near_surface_slope_ratio'])*smooth(depth/cfg['deep_fixed_m']);new=v.copy();new[ids,2]+=(-depth*ratio-z[ids])*fade;changed=np.flatnonzero(np.max(abs(new-v),axis=1)>1e-6)
assert len(changed)>0 and np.array_equal(new[protected],v[protected]) and np.array_equal(new[:,0:2],v[:,0:2]);assert np.array_equal(new[z>=0],v[z>=0]) and np.array_equal(new[z<=-cfg['deep_fixed_m']],v[z<=-cfg['deep_fixed_m']]);assert (new[changed,2]<0).all()
affected=np.any(np.isin(f,changed),axis=1);assert np.all(beach[affected]);before=np.cross(v[f[affected,1]]-v[f[affected,0]],v[f[affected,2]]-v[f[affected,0]]);after=np.cross(new[f[affected,1]]-new[f[affected,0]],new[f[affected,2]]-new[f[affected,0]]);assert np.all(np.linalg.norm(after,axis=1)>1e-8);assert np.all(np.einsum('ij,ij->i',before,after)>0)
np.savez_compressed(H/'proposal.npz',vertices=new,changed_vertices=changed,affected_faces=np.flatnonzero(affected),original_vertices=v[changed])
def contour(vertices):
 tri=vertices[f[beach]];chunks=[]
 for a,b in [(0,1),(1,2),(2,0)]:
  va=tri[:,a];vb=tri[:,b];sel=(va[:,2]<0)&(vb[:,2]>=0)|(vb[:,2]<0)&(va[:,2]>=0);aa=va[sel];bb=vb[sel];t=-aa[:,2]/(bb[:,2]-aa[:,2]);points=aa+(bb-aa)*t[:,None];chunks.append(points)
 return np.concatenate(chunks)
oldshore=contour(v);newshore=contour(new);shoreerror=max(float(cKDTree(oldshore).query(newshore)[0].max()),float(cKDTree(newshore).query(oldshore)[0].max()))
record=dict(result='BEACH_PROFILE2_READ_ONLY_PROPOSAL',source_sha256=inspection['sha256'],configuration=cfg,changed_vertices=len(changed),affected_faces=int(affected.sum()),maximum_lift_m=float((new-v)[:,2].max()),mean_lift_m=float((new-v)[changed,2].mean()),changed_bounds_blender_m=[v[changed].min(0).tolist(),v[changed].max(0).tolist()],all_xy_exact=True,all_dry_vertices_exact=True,all_deep_vertices_exact=True,all_rock_ground_vertices_exact=True,all_affected_faces_keep_orientation=True,waterline_vertex_cloud_bidirectional_max_distance_m=shoreerror,shore_points_before=len(oldshore),shore_points_after=len(newshore),proposal_sha256=sha(H/'proposal.npz'),native_accepted=False,scope='Numerical proposal only; Blender author/save/reopen, dense surface/profile and contact checks, native fidelity and actual art review remain.')
(H/'proposal-review.json').write_text(json.dumps(record,indent=2)+'\n');print(json.dumps(record,indent=2))
