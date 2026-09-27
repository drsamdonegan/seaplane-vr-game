"""One coherent source field crossing the existing upper/lower cliff join."""
from pathlib import Path
import json,hashlib,numpy as np
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter1d,gaussian_filter,map_coordinates
H=Path(__file__).absolute().parent;P=H.with_name('home-cliff-structure-v001');T=H.with_name('home-rim-geology-v001');S=H.with_name('cliff-scan-v001')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def smooth(x):x=np.clip(x,0,1);return x*x*(3-2*x)
def boundary(f):
 e=np.sort(np.concatenate((f[:,[0,1]],f[:,[1,2]],f[:,[2,0]])),axis=1);u,c=np.unique(e,axis=0,return_counts=True);return np.unique(u[c==1])
data={k:dict(np.load(p)) for k,p in [('coast',T/'coast-geometry17.npz'),('upper',P/'wall-upper.npz')]}
for d in data.values():d['vertices']=d['vertices'].astype(np.float32).astype(float)
c,u=data['coast'],data['upper'];bc,bu=[boundary(d['triangles']) for d in [c,u]];dc,ix=cKDTree(u['vertices'][bu]).query(c['vertices'][bc]);du,_=cKDTree(c['vertices'][bc]).query(u['vertices'][bu]);shared=dc<.0001
soil=np.unique(u['triangles'][u['material_indices']==0]);locked=np.concatenate([c['vertices'][bc[~shared]],u['vertices'][bu[du>=.0001]],u['vertices'][soil]]);locktree=cKDTree(locked)
combined=np.vstack([c['vertices'],u['vertices']]);xy=combined[:,:2]-[0,195.25];a=np.degrees(np.arctan2(xy[:,1],xy[:,0]));r=np.linalg.norm(xy,axis=1);z=combined[:,2];stations=np.linspace(-56,82,1381);fits=[]
for angle in stations:
 eligible=np.flatnonzero(((z>12)&(z<15.5))|((z>21)&(z<25)));ids=eligible[abs(a[eligible]-angle)<.35]
 if len(ids)<40:ids=eligible[np.argsort(abs(a[eligible]-angle))[:80]]
 fits.append(np.polyfit(z[ids],r[ids],1))
fits=gaussian_filter1d(np.array(fits),1.5,axis=0,mode='nearest');scan=S/'coastal-erosion.npz';assert sha(scan)==read(S/'manifest.json')['field_sha256'];q=np.load(scan);field=gaussian_filter(q['relief_m'],sigma=(10,16),mode='nearest')
def proposal(v):
 xy=v[:,:2]-[0,195.25];r=np.linalg.norm(xy,axis=1);a=np.degrees(np.arctan2(xy[:,1],xy[:,0]));z=v[:,2];base=np.interp(a,stations,fits[:,0])*z+np.interp(a,stations,fits[:,1]);w=smooth((a+56)/4)*smooth((82-a)/4)*smooth((z-12)/4)*smooth((25-z)/4)*smooth(locktree.query(v,workers=4)[0]/3)
 relief=np.zeros(len(v));total=np.zeros(len(v))
 for i,center in enumerate(np.arange(-55,91,14)):
  local=(a-center)/20+.5;blend=smooth(local/.18)*smooth((1-local)/.18);x=np.clip(local,0,1)
  if i%2:x=1-x
  x=x*(.82+(i%3)*.07)+(i%3)*.015;zz=np.clip((z-12)/13,0,1);zz=zz*(.84+(i%4)*.045)+(i%3)*.015;relief+=blend*map_coordinates(field,[zz*191,x*1023],order=1,mode='nearest');total+=blend
 relief/=np.maximum(total,1e-9);delta=w*2*np.tanh(.75*(base-r+.12*relief)/2);nv=v.copy();nv[:,:2]+=xy/np.maximum(r[:,None],1)*delta[:,None];return nv.astype(np.float32)
stats=[]
for key,d in data.items():
 v=d['vertices'];nv=proposal(v);f=d['triangles'];before=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);after=np.cross(nv[f[:,1]].astype(float)-nv[f[:,0]],nv[f[:,2]].astype(float)-nv[f[:,0]]);area=np.linalg.norm(before,axis=1);na=np.linalg.norm(after,axis=1);valid=area>1e-8;cos=(before*after).sum(1)/np.maximum(area*na,1e-20)
 assert np.all(cos[valid]>.1),(key,float(cos[valid].min()),int((cos[valid]<.1).sum()));assert np.all(na[valid]/area[valid]>.15),(key,float((na[valid]/area[valid]).min()))
 normals=np.zeros_like(v)
 for k in range(3):np.add.at(normals,f[:,k],after)
 normals/=np.maximum(np.linalg.norm(normals,axis=1)[:,None],1e-20);changed=np.linalg.norm(nv-v.astype(np.float32),axis=1)>0;normals[~changed]=d['normals'][~changed];d.update(next_vertices=nv,next_normals=normals,changed=changed)
 stats.append(dict(key=key,vertices=len(v),triangles=len(f),changed_vertices=int(changed.sum()),max_displacement_m=float(np.linalg.norm(nv-v,axis=1).max()),minimum_face_normal_dot=float(cos[valid].min()),minimum_area_ratio=float((na[valid]/area[valid]).min())))
# Both meshes get the same shared edge and shading normals at the modified join.
ci=bc[shared];ui=bu[ix[shared]];active=c['changed'][ci]|u['changed'][ui];assert np.max(abs(c['next_vertices'][ci]-u['next_vertices'][ui]))<.0001
c['next_vertices'][ci[active]]=u['next_vertices'][ui[active]]
nn=c['next_normals'][ci[active]]+u['next_normals'][ui[active]];nn/=np.linalg.norm(nn,axis=1)[:,None];c['next_normals'][ci[active]]=nn;u['next_normals'][ui[active]]=nn
assert np.array_equal(c['next_vertices'][bc[~shared]],c['vertices'][bc[~shared]].astype(np.float32));assert np.array_equal(u['next_vertices'][bu[du>=.0001]],u['vertices'][bu[du>=.0001]].astype(np.float32));assert np.array_equal(u['next_vertices'][soil],u['vertices'][soil].astype(np.float32))
for row in stats:
 key=row['key'];d=data[key];out=H/('wall-'+key+'.npz');np.savez_compressed(out,vertices=d['next_vertices'],previous_vertices=d['vertices'].astype(np.float32),triangles=d['triangles'],normals=d['next_normals'],material_indices=d['material_indices'],singular_vertex=d['singular_vertex']);row.update(geometry_file=out.name,sha256=sha(out))
proof=dict(result='JOINED_CLIFF_WALL_PROPOSED',meshes=stats,source_sha256=read(P/'wall-source-manifest.json')['sha256'],shared_boundary_vertices=int(shared.sum()),modified_shared_vertices=int(active.sum()),seam_error_m=float(np.max(abs(c['next_vertices'][ci]-u['next_vertices'][ui]))),soil_vertices_exact=len(soil),outer_boundaries_exact=True,vegetation_unchanged=True,art_accepted=False)
(H/'wall-proposal.json').write_text(json.dumps(proof,indent=2));(H/'wall-design.json').write_text(json.dumps(dict(scope='Connected upper/lower cliff wall, removing the continuous meeting groove while retaining soil, shoreline and existing wooded composition.',angle_range_deg=[-56,82],height_range_m=[12,25],core_angle_range_deg=[-52,78],core_height_range_m=[16,21],flattening=.75,displacement_soft_limit_m=2,measured_relief=.12,scan_sha256=sha(scan),source='coastal_cliff_04',filter_sigma_samples=[10,16]),indent=2));print(json.dumps(proof))
