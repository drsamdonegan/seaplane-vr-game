"""Bounded source study: round rock immediately beneath the retained soil rim."""
from pathlib import Path
import numpy as np,json,hashlib
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix,diags
H=Path(__file__).absolute().parent;G=H.with_name('home-cliff-join-v001');d=dict(np.load(G/'wall-upper.npz'));v=d['vertices'].astype(float);f=d['triangles'];mat=d['material_indices']
def smooth(x):x=np.clip(x,0,1);return x*x*(3-2*x)
soil=np.unique(f[mat==0]);rock=np.unique(f[mat==1]);shared=np.intersect1d(soil,rock);e=np.sort(np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]),axis=1);u,c=np.unique(e,axis=0,return_counts=True);boundary=np.unique(u[c==1]);xy=v[:,:2]-[0,195.25];rad=np.linalg.norm(xy,axis=1);angle=np.degrees(np.arctan2(xy[:,1],xy[:,0]));outer=shared[(rad[shared]>230)&(angle[shared]>-56)&(angle[shared]<82)];dist=cKDTree(v[outer]).query(v,workers=4)[0];weight=smooth((angle+48)/3)*smooth((-30-angle)/3)*smooth((4-dist)/2)*smooth(dist/.3);weight[soil]=0;weight[boundary]=0
ii=np.r_[u[:,0],u[:,1]];jj=np.r_[u[:,1],u[:,0]];length=np.linalg.norm(v[ii]-v[jj],axis=1);w=1/np.maximum(length,.1);A=coo_matrix((w,(ii,jj)),shape=(len(v),len(v))).tocsr();A=diags(1/np.maximum(np.array(A.sum(1)).ravel(),1e-10))@A
test_faces=f[(weight[f]>0).any(1)];original_cross=np.cross(v[test_faces[:,1]]-v[test_faces[:,0]],v[test_faces[:,2]]-v[test_faces[:,0]]);original_area=np.linalg.norm(original_cross,axis=1);nv=v.copy()
for _ in range(90):
 delta=(A@nv-nv)*(.4*weight[:,None]);factor=np.ones(len(v))
 for trial in range(22):
  candidate=nv+delta*factor[:,None];dv=candidate-v;ln=np.linalg.norm(dv,axis=1);candidate=v+dv*np.minimum(1,.85/np.maximum(ln,1e-10))[:,None];cross=np.cross(candidate[test_faces[:,1]]-candidate[test_faces[:,0]],candidate[test_faces[:,2]]-candidate[test_faces[:,0]]);area=np.linalg.norm(cross,axis=1);dot=(cross*original_cross).sum(1)/np.maximum(area*original_area,1e-20);bad=(dot<.25)|(area<original_area*.25)
  if not bad.any():break
  factor[np.unique(test_faces[bad])]*=.35
 else:
  candidate=nv.copy()
 nv=candidate
nv=nv.astype(np.float32);before=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);after=np.cross(nv[f[:,1]].astype(float)-nv[f[:,0]],nv[f[:,2]].astype(float)-nv[f[:,0]]);areas=np.linalg.norm(before,axis=1);newareas=np.linalg.norm(after,axis=1);cos=(before*after).sum(1)/np.maximum(areas*newareas,1e-20);changed=np.linalg.norm(nv-v,axis=1)>0
norm=np.zeros_like(v)
for k in range(3):np.add.at(norm,f[:,k],after)
norm/=np.maximum(np.linalg.norm(norm,axis=1)[:,None],1e-20);norm[~changed]=d['normals'][~changed]
assert np.array_equal(nv[soil],v[soil].astype(np.float32)) and np.array_equal(nv[boundary],v[boundary].astype(np.float32));out=H/'geometry01.npz';np.savez_compressed(out,vertices=nv,previous_vertices=v.astype(np.float32),triangles=f,normals=norm,material_indices=mat)
assert cos.min()>.24 and (newareas/areas).min()>.24
r=dict(result='BOUNDED_SOIL_RIM_STUDY',changed_vertices=int(changed.sum()),maximum_displacement_m=float(np.linalg.norm(nv-v,axis=1).max()),soil_vertices_exact=len(soil),boundary_vertices_exact=len(boundary),minimum_normal_dot=float(cos.min()),minimum_area_ratio=float((newareas/areas).min()),inverted_faces=int((cos<0).sum()),source_geometry=str(out),geometry_sha256=hashlib.sha256(out.read_bytes()).hexdigest(),native_accepted=False);(H/'proposal01.json').write_text(json.dumps(r,indent=2));print(json.dumps(r))
