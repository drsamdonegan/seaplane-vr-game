"""One bounded connected-cliff study, following rejection of both prop trials."""
from pathlib import Path
import json,hashlib,gzip,shutil,numpy as np
from scipy.spatial import cKDTree
H=Path(__file__).parent;P=H.with_name('home-wooded-relief-v001');T=H.with_name('home-rim-geology-v001')
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def boundary(f):
 e=np.sort(np.concatenate((f[:,[0,1]],f[:,[1,2]],f[:,[2,0]])),axis=1);u,c=np.unique(e,axis=0,return_counts=True);return np.unique(u[c==1])
data={k:dict(np.load(p)) for k,p in [('coast',T/'coast-geometry17.npz'),('upper',P/'geometry02.npz')]}
for d in data.values():d['vertices']=d['vertices'].astype(np.float32).astype(float)
c,u=data['coast'],data['upper'];bc,bu=[boundary(d['triangles']) for d in [c,u]]
dc,ix=cKDTree(u['vertices'][bu]).query(c['vertices'][bc]);du,_=cKDTree(c['vertices'][bc]).query(u['vertices'][bu]);shared=dc<.0001
soil=np.unique(u['triangles'][u['material_indices']==0]);protected=np.concatenate([c['vertices'][bc[~shared]],u['vertices'][bu[du>=.0001]],u['vertices'][soil]])
tree=cKDTree(protected)
cfg=dict(scope='Connected angular coastal shoulders and oblique joints on the existing east cliff. Soil, roots, source boundaries and all dressing remain exact. No flight tests.',profile_angle_deg=[8,11,14,16,19,22,24,25,28,30,33,35,39,41,43,44,48,51,54,57,60,62,64,67,70,73,77,81],profile_offset_m=[0,0,1.1,3.5,4.2,3.7,1.5,-1.8,-.7,1.6,5,5.1,3.7,.5,-1.7,-.5,2.5,3.7,3.1,.2,-1.4,0,3,4.3,3.6,1.9,.2,0],joint_lean_degrees_per_m=.028,protected_fade_m=10.0)
(H/'connected-design.json').write_text(json.dumps(cfg,indent=2))
def field(v):
 xy=v[:,:2]-[0,195.25];r=np.linalg.norm(xy,axis=1);a=np.degrees(np.arctan2(xy[:,1],xy[:,0]))+cfg['joint_lean_degrees_per_m']*(v[:,2]-12)
 amp=np.interp(a,cfg['profile_angle_deg'],cfg['profile_offset_m'],left=0,right=0)
 dist=tree.query(v,workers=4)[0];w=np.clip(dist/cfg['protected_fade_m'],0,1);w=w*w*(3-2*w);shore=np.clip((v[:,2]-1.5)/4,0,1);w*=shore*shore*(3-2*shore);q=v.copy();q[:,:2]+=xy/np.maximum(r[:,None],1)*(amp*w)[:,None];return q
stats=[]
for key,d in data.items():
 v=d['vertices'];nv=field(v);f=d['triangles'];n=d['normals'];delta=np.linalg.norm(nv-v,axis=1);active=delta>1e-8
 # Transport custom normals through this deformation, keeping the source's measured detail.
 jac=np.empty((len(v),3,3));h=.001
 for ax in range(3):
  q=np.zeros(3);q[ax]=h;jac[:,:,ax]=(field(v+q)-field(v-q))/(2*h)
 nn=np.linalg.solve(np.transpose(jac,(0,2,1)),n[:,:,None])[:,:,0];nn/=np.linalg.norm(nn,axis=1)[:,None];nn[~active]=n[~active]
 oldcross=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);newcross=np.cross(nv[f[:,1]]-nv[f[:,0]],nv[f[:,2]]-nv[f[:,0]]);areas=np.linalg.norm(oldcross,axis=1);newareas=np.linalg.norm(newcross,axis=1);valid=areas>1e-8;cos=(oldcross*newcross).sum(1)/np.maximum(areas*newareas,1e-20)
 assert np.all(cos[valid]>.15),(key,float(cos[valid].min()));assert np.all(newareas[valid]/areas[valid]>.12)
 if key=='upper':assert np.array_equal(nv[soil],v[soil])
 out=H/('connected-'+key+'.npz');np.savez_compressed(out,vertices=nv.astype(np.float32),previous_vertices=v.astype(np.float32),triangles=f,normals=nn,material_indices=d['material_indices'],singular_vertex=d['singular_vertex'])
 stats.append(dict(key=key,vertices=len(v),triangles=len(f),changed_vertices=int(active.sum()),max_displacement_m=float(delta.max()),minimum_face_normal_dot=float(cos[valid].min()),minimum_area_ratio=float((newareas[valid]/areas[valid]).min()),geometry_file=out.name,sha256=sha(out)))
nc=np.load(H/'connected-coast.npz')['vertices'];nu=np.load(H/'connected-upper.npz')['vertices'];seamerr=np.max(abs(nc[bc[shared]]-nu[bu[ix[shared]]]))
assert seamerr<.0001;assert np.array_equal(nc[bc[~shared]],c['vertices'][bc[~shared]].astype(np.float32)) and np.array_equal(nu[bu[du>=.0001]],u['vertices'][bu[du>=.0001]].astype(np.float32))
r=dict(result='CONNECTED_CLIFF_PROPOSAL',meshes=stats,source_sha256=read(P/'source-manifest.json')['sha256'],shared_boundary_vertices=int(shared.sum()),seam_error_m=float(seamerr),soil_vertices_exact=len(soil),outer_boundaries_exact=True,vegetation_unchanged=True,art_accepted=False)
(H/'connected-proposal.json').write_text(json.dumps(r,indent=2));print(json.dumps(r))
w=json.loads(gzip.decompress((H/'world-baseline.json.gz').read_bytes()));bindings=[]
for ap,a in w['actors'].items():
 for cp,m in a.get('components',{}).items():
  for key,needle in [('coast','Clean_coast17.'),('upper','SM_HomeWoodedRelief02.')]:
   if needle in str(m.get('mesh')):bindings.append(dict(key=key,actor=ap,component=cp,label=a['label'],mesh=m['mesh'],transform=m['world_transform'],materials=m['materials']))
assert len(bindings)==6;(H/'connected-bindings.json').write_text(json.dumps(bindings,indent=2))
