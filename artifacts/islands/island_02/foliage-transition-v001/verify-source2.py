"""Independent read-only verification of the saved/exported one-tree pilot."""
from pathlib import Path
import json,numpy as np,hashlib
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
H=Path(__file__).parent;WORK=H/'guarded-40mm';R=Path('C:/Users/User/Desktop/seaplane-vr-game');T=H.with_name('twig-continuity-v001')/'SM_Island02_Crown_A01'
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
old=json.loads((T/'export-1/manifest.json').read_text());new=json.loads((WORK/'pilot-A01/export-1/manifest.json').read_text());near=None
for a,b in ((0,0),(1,2),(2,3),(3,4)):
 op=R/old['rows'][a]['arrays'];npth=R/new['rows'][b]['arrays'];assert sha(op)==old['rows'][a]['arrays_sha256'] and sha(npth)==new['rows'][b]['arrays_sha256'];x=np.load(op);y=np.load(npth)
 assert all(np.array_equal(x[k],y[k]) for k in x.files),(a,b)
 if a==0:near=x
plan=np.load(WORK/'collapse-plan.npz');v=near['vertices_cm'].astype(np.float64)*.01;faces=near['faces'][plan['leaf_ids']];p=v[faces].reshape(-1,3);unique=p[plan['first']];f=plan['inv'].reshape(-1,3);mapped=plan['mapping'][f];keep=plan['keep'];delta=np.linalg.norm(unique[plan['mapping']]-unique,axis=1);assert delta.max()<.04001
u=near['corner_uvs'][plan['leaf_ids']].reshape(-1,2)[plan['first']];n=near['corner_normals'][plan['leaf_ids']].reshape(-1,3)[plan['first']]
def areas(p):
 a=p[:,1]-p[:,0];b=p[:,2]-p[:,0]
 return a[:,0]*b[:,1]-a[:,1]*b[:,0] if p.shape[-1]==2 else np.cross(a,b)
geom_a=areas(unique[f[keep]]);geom_b=areas(unique[mapped[keep]]);uv_a=areas(u[f[keep]]);uv_b=areas(u[mapped[keep]])
mid=np.load(R/new['rows'][1]['arrays']);wood=plan['wood'];wp=v[near['faces'][wood]];assert np.allclose(mid['vertices_cm'][mid['faces'][:len(wood)]]*.01,wp,rtol=0,atol=1e-6)
assert np.array_equal(mid['corner_uvs'][:len(wood)],near['corner_uvs'][wood]);assert np.max(abs(mid['corner_normals'][:len(wood)]-near['corner_normals'][wood]))<1e-6
edges=np.concatenate([f[:,[0,1]],f[:,[1,2]]]);components,labels=connected_components(coo_matrix((np.ones(len(edges)),(edges[:,0],edges[:,1])),shape=(len(unique),len(unique))),directed=False);retained=np.unique(labels[mapped[keep].ravel()]);assert len(retained)==components
r=dict(result='SOURCE_GEOMETRY_AUDIT',near_and_original_far_arrays_exact=True,wood_position_uv_normals_exact=True,leaf_components_before=components,leaf_components_retained=len(retained),maximum_leaf_vertex_displacement_m=float(delta.max()),final_triangle_geometry_flips=int(((geom_a*geom_b).sum(1)<=0).sum()),final_triangle_uv_flips=int((uv_a*uv_b<=0).sum()),minimum_final_triangle_area_m2=float(np.linalg.norm(geom_b,axis=1).min()/2),export_source_sha256=new['blend_sha256']);(WORK/'source-verification.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))

assert r['final_triangle_geometry_flips']==0 and r['final_triangle_uv_flips']==0
