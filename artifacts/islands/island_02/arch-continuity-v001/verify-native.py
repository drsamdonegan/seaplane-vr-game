"""Check every oriented render triangle, corner normal/UV0 and render colour/UV1."""
from pathlib import Path
import json,numpy as np,hashlib,gc
from scipy.spatial import cKDTree
H=Path(__file__).parent
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def canonical(p,n,uv):
 start=np.lexsort((p[:,:,2],p[:,:,1],p[:,:,0]),axis=1)[:,0];corner=(start[:,None]+np.arange(3))%3
 p=np.take_along_axis(p,corner[:,:,None],axis=1);n=np.take_along_axis(n,corner[:,:,None],axis=1);uv=np.take_along_axis(uv,corner[:,:,None],axis=1)
 flat=p.reshape(-1,9);order=np.lexsort(tuple(flat[:,i] for i in range(8,-1,-1)));return p[order],n[order],uv[order]
exp=read(H/'export-manifest.json');assert sha(H/'native-expectations.npz')==exp['expectations_sha256'];d=np.load(H/'native-expectations.npz');v=d['vertices_cm'];f=d['triangles'];n=d['normals'];uv=d['corner_uv'];mat=d['material_indices'];rows=[]
for row in read(H/'native-dump.json')['sections']:
 files=row['files']
 for q in files.values():assert sha(q['path'])==q['sha256']
 index=exp['source_slots'].index(row['role']);ix=mat==index;p=np.fromfile(files['positions']['path'],np.float32).reshape(-1,3);tri=np.fromfile(files['indices']['path'],np.uint32).reshape(-1,3);nn=np.fromfile(files['normals']['path'],np.float32).reshape(-1,3);u=np.fromfile(files['uv']['path'],np.float32).reshape(-1,2)
 sp,sn,su=canonical(v[f[ix]],n[ix],uv[ix]);ap,an,au=canonical(p[tri],nn[tri],u[tri]);assert np.array_equal(sp,ap),(index,'Oriented positions differ');maximum=0
 for start in range(0,len(ap),200000):
  a=an[start:start+200000].astype(float);b=sn[start:start+200000].astype(float);length=np.linalg.norm(a,axis=2)*np.linalg.norm(b,axis=2);assert length.min()>.5;angle=np.degrees(np.arccos(np.clip((a*b).sum(2)/length,-1,1)));maximum=max(maximum,float(angle.max()))
 direct=float(abs(au-su).max());su[:,:,1]=1-su[:,:,1];inverse=float(abs(au-su).max());error=min(direct,inverse);assert maximum<1 and error<.0001
 rows.append(dict(section=index,triangles=len(ap),oriented_position_exact=True,maximum_normal_error_deg=maximum,uv0_error=error));del sp,sn,su,ap,an,au,p,tri,nn,u;gc.collect()
c=read(H/'native-mask-colors.json')
for q in c['files'].values():assert sha(q['path'])==q['sha256']
p=np.fromfile(c['files']['positions']['path'],np.float32).reshape(-1,3);color=np.fromfile(c['files']['colors']['path'],np.float32).reshape(-1,4);mask=np.fromfile(c['files']['uv1']['path'],np.float32).reshape(-1,2);used=np.unique(f);dist,index=cKDTree(v[used]).query(p);index=used[index];assert dist.max()==0
expected=np.load(H/'local-material-proposal.npz')['influence'];mask_error=float(abs(mask[:,0]-expected[index]).max());color_error=abs(color-d['vertex_rgba'][index]).max(0);assert mask_error<1e-6 and np.all(color_error<1/255+1e-7)
selector=np.zeros(len(v),np.float32);proposal=np.load(H/'selector-proposal.npz');selector[proposal['vertex_ids']]=proposal['vertex_selector'];actual_selector=1-mask[:,1];error=abs(actual_selector-selector[index]);boundary=np.unique(np.load(H/'local-material-proposal.npz')['boundary_edges']);at_boundary=np.isin(index,boundary);error[at_boundary]=np.minimum(error[at_boundary],abs(actual_selector[at_boundary]));conflicted=np.isin(index,proposal['conflicting_boundary_vertices']);error[conflicted]=np.minimum(error[conflicted],abs(actual_selector[conflicted]-1));assert error.max()<1e-6,float(error.max())
# Verify the mathematical shader selector field separately from outer masks.
r=dict(result='LOCAL_RENDER_SOURCE_FIDELITY_PASS',sections=rows,triangles=sum(r['triangles'] for r in rows),render_vertices=len(p),all_render_positions_exact=True,maximum_rgba_error=color_error.tolist(),uv1_influence_max_error=mask_error,uv1_selector_max_error=float(error.max()),native_v_flipped=True,uv_channels=c['uv_channels'],scope='Every oriented LOD0 triangle/section, corner normal and UV0; every render vertex colour, UV1.x and source-compatible UV1.y checked. At boundary vertices, original outside-zero UVs and the two documented conflicting fans are allowed. Not a full triangle-correspondence proof of UV1.y at those boundary vertices, nor visual/collision/LOD/performance acceptance.');(H/'native-fidelity.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
