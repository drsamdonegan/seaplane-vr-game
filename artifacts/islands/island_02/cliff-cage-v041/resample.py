"""Read-only coupled-wall tessellation study in physical bedding coordinates."""
from pathlib import Path
import bpy,numpy as np,json,runpy,hashlib
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt
from mathutils.bvhtree import BVHTree
H=Path(__file__).parent;S=H.with_name('cliff-cage-v038')
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(p,x):p.write_text(json.dumps(x,indent=2)+'\n')
def cross(a,b):return a[...,0]*b[...,1]-a[...,1]*b[...,0]
def run():
 q=json.loads((H/'config.json').read_text());source=S/'DriftwoodCove_CliffCage.blend';assert not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==source.resolve() and sha(source)==q['immediate_parent_sha256'];assert not (H/'resampled-study.npz').exists()
 closure=runpy.run_path(str(H.with_name('cliff-cage-v039')/'shared-closure.py'));vertices=[];faces=[];walls=[];offset=0
 for sector in ('04','05'):
  name='SM_Island02_Sector_'+sector;d=np.load(S/(name+'.npz'));v=d['blender_vertices_m'];f=d['triangles'];inner=np.zeros(int(d['original_vertex_count']),bool);inner[np.arange(33640).reshape(145,232)[:,3:132].ravel()]=True;parent=np.all(inner[d['before_triangles']],axis=1);caps=closure['masks'](name,d['before_triangles']);parent[caps[0]|caps[1]]=False;n=len(f)-int(d['common_cap_face_count']);vertices.append(v);faces.append(f[:n]+offset);walls.append(parent[d['parent_faces'][:n]]);offset+=len(v)
 # Exact coincident coordinates sew the two source walls for this union study.
 v,inverse=np.unique(np.vstack(vertices),axis=0,return_inverse=True);f=inverse[np.vstack(faces)];wall=np.concatenate(walls);coords=np.c_[-v[:,1],v[:,2]].astype(float);tri=coords[f]
 select=wall&np.all((tri[:,:,0]>170.0)&(tri[:,:,0]<215.5)&(tri[:,:,1]>6.3)&(tri[:,:,1]<37.7),axis=1)
 def largest_component(mask):
  ids=np.flatnonzero(mask);faces=f[ids];ed=np.sort(np.concatenate([faces[:,[0,1]],faces[:,[1,2]],faces[:,[2,0]]]),axis=1);own=np.tile(np.arange(len(faces)),3);order=np.lexsort((ed[:,1],ed[:,0]));ed=ed[order];own=own[order];same=np.all(ed[:-1]==ed[1:],axis=1);pairs=np.c_[own[:-1][same],own[1:][same]];parent=np.arange(len(faces))
  def root(a):
   while parent[a]!=a:parent[a]=parent[parent[a]];a=parent[a]
   return a
  for a,b in pairs:
   a=root(a);b=root(b)
   if a!=b:parent[b]=a
  roots=np.array([root(i) for i in range(len(faces))]);keys,counts=np.unique(roots,return_counts=True);keep=roots==keys[np.argmax(counts)];out=np.zeros_like(mask);out[ids[keep]]=True;return out,sorted(counts.tolist(),reverse=True)
 select,components=largest_component(select)
 # A face subset near coarse old boundaries can have ears touching only at a
 # vertex. Withdraw those local ears until the interface is an actual disk.
 # Only the replacement mask changes; source geometry is not modified.
 pruning=[]
 for iteration in range(40):
  sf=f[select];direct=np.concatenate([sf[:,[0,1]],sf[:,[1,2]],sf[:,[2,0]]]);ee,cc=np.unique(np.sort(direct,axis=1),axis=0,return_counts=True);boundary=ee[cc==1];assert np.all(cc<=2);adjacency={}
  for a,b in boundary:adjacency.setdefault(int(a),[]).append(int(b));adjacency.setdefault(int(b),[]).append(int(a))
  bad=[dict(vertex=k,position=v[k].tolist(),degree=len(x),neighbours=x) for k,x in adjacency.items() if len(x)!=2]
  if not bad:break
  ids=np.array([b['vertex'] for b in bad]);trim=select&np.any(np.isin(f,ids),axis=1);pruning.append(dict(bad_vertices=len(bad),faces_withdrawn=int(trim.sum())));select[trim]=False
 write(H/'resample-boundary-diagnostic.json',dict(selected_faces=int(select.sum()),boundary_edges=len(boundary),bad_vertices=bad,initial_component_faces=components,pruning=pruning,source_unchanged=not bpy.data.is_dirty))
 assert not bad,bad[:8];remaining=set(adjacency);loops=[]
 while remaining:
  start=min(remaining);loop=[start];previous=None;at=start
  while True:
   nxt=next(x for x in adjacency[at] if x!=previous)
   if nxt==start:break
   loop.append(nxt);previous,at=at,nxt;assert len(loop)<=len(adjacency)
  remaining-=set(loop);loops.append(loop)
 write(H/'resample-survey.json',dict(result='COUPLED_WALL_PATCH_SURVEY',source_unchanged=True,selected_faces=int(select.sum()),loops=[len(x) for x in loops],boundary_edges=len(boundary),selected_bounds=[coords[np.unique(sf)].min(0).tolist(),coords[np.unique(sf)].max(0).tolist()]))
 assert len(loops)==1,'Coupled patch must be one disk'
 loop=np.array(loops[0]);poly=coords[loop]
 if np.sum(cross(poly,np.roll(poly,-1,axis=0)))<0:loop=loop[::-1];poly=poly[::-1]
 centre=poly.mean(0)
 crossing=[]
 for i,(a,b) in enumerate(zip(poly,np.roll(poly,-1,axis=0))):
  js=np.arange(i+2,len(poly));js=js[js!=(i-1)%len(poly)];c=poly[js];d=poly[(js+1)%len(poly)];den=cross(b-a,d-c);valid=abs(den)>1e-14;u=np.zeros(len(js));w=u.copy();u[valid]=cross(c[valid]-a,d[valid]-c[valid])/den[valid];w[valid]=cross(c[valid]-a,b-a)/den[valid];crossing.extend([[i,int(j)] for j in js[valid&(u>1e-8)&(u<1-1e-8)&(w>1e-8)&(w<1-1e-8)]])
 write(H/'resample-projection.json',dict(boundary_proper_crossings=crossing,minimum_projected_boundary_edge_m=float(np.linalg.norm(poly-np.roll(poly,-1,axis=0),axis=1).min()),negative_projected_source_faces=int((cross(coords[sf][:,1]-coords[sf][:,0],coords[sf][:,2]-coords[sf][:,0])<0).sum())))
 assert not crossing,'Physical Y/Z is not a valid disk chart for this source. See README.md; do not retry CDT or weaken boundary preservation.'
 def inside_distance(points):
  inside=np.zeros(len(points),bool);distance=np.full(len(points),np.inf)
  for a,b in zip(poly,np.roll(poly,-1,axis=0)):
   d=b-a;t=np.clip(((points-a)*d).sum(1)/(d@d),0,1);distance=np.minimum(distance,np.linalg.norm(points-a-t[:,None]*d,axis=1))
   if a[1]!=b[1]:inside^=((a[1]>points[:,1])!=(b[1]>points[:,1]))&(points[:,0]<(b[0]-a[0])*(points[:,1]-a[1])/(b[1]-a[1])+a[0])
  return inside,distance
 field=runpy.run_path(str(H/'surface-field.py'));noise=field['noise'];columns=np.arange(poly[:,0].min()+.11,poly[:,0].max(),.18);levels=[]
 for b in q['beds']:
  if b['upper']<5.6 or b['lower']>38.4:continue
  knots=[0,b['lower_shoulder'],b['upper_shoulder'],1]
  for aa,bb in zip(knots[:-1],knots[1:]):
   span=(bb-aa)*(b['upper']-b['lower']);count=max(1,int(np.ceil(span/.18)))
   levels.extend(b['lower']+(aa+(bb-aa)*np.arange(count)/count)*(b['upper']-b['lower']))
 levels=np.unique(levels);Y=np.broadcast_to(columns[:,None],(len(columns),len(levels))).copy();T=np.broadcast_to(levels,Y.shape);Z=T.copy()
 for i in range(8):Z=T-.026*(Y-188)-.30*np.sin((Y-169)*.21)-.11*np.sin(Y*.71)-.13*noise(Y/4,Z/9,17)
 grid=np.stack([Y,Z],axis=2);flat=grid.reshape(-1,2);inside,dist=inside_distance(flat);keep=inside&(dist>.10);gid=np.full(len(flat),-1,np.int32);gid[keep]=np.arange(len(loop),len(loop)+keep.sum());gi=gid.reshape(Y.shape);points=np.vstack([poly,flat[keep]]);edges=[]
 for aa,bb in [(gi[:-1,:],gi[1:,:]),(gi[:,:-1],gi[:,1:])]:
  pairs=np.c_[aa.ravel(),bb.ravel()];pairs=pairs[np.all(pairs>=0,axis=1)];valid,dd=inside_distance(points[pairs].mean(1));edges.extend(pairs[valid&(dd>.03)].tolist())
 write(H/'resample-progress.json',dict(stage='CDT',boundary=len(loop),grid_points=int(keep.sum()),constraints=len(edges),source_unchanged=True))
 out=delaunay_2d_cdt([Vector(p-centre) for p in points],edges,[list(range(len(loop)))],1,1e-7,True);ov,oe,of,ancestry,_,_=out;xy=np.array([tuple(p) for p in ov])+centre;nf=np.array(of,np.int32);mapping=np.full(len(ov),-1,np.int32);preserved=set()
 for i,ids in enumerate(ancestry):
  assert len(ids)<=1,ids
  if ids and ids[0]<len(loop):mapping[i]=loop[ids[0]];xy[i]=poly[ids[0]];preserved.add(ids[0])
 assert len(preserved)==len(loop)
 # Backing interpolation supports exact boundary blending and a comparable
 # displacement limit; this is not source/collision qualification.
 oldxy=coords[sf];area=cross(oldxy[:,1]-oldxy[:,0],oldxy[:,2]-oldxy[:,0]);oldsf=sf[abs(area)>1e-12];tree=BVHTree.FromPolygons([Vector((p[0]-centre[0],p[1]-centre[1],0)) for p in coords],oldsf.tolist(),all_triangles=True)
 new=np.flatnonzero(mapping<0);newxy=xy[new];back=[]
 for p in newxy:
  loc,normal,index,distance=tree.ray_cast(Vector((p[0]-centre[0],p[1]-centre[1],1)),Vector((0,0,-1)),2)
  if loc is None:loc,normal,index,distance=tree.find_nearest(Vector((p[0]-centre[0],p[1]-centre[1],0)));assert loc is not None and distance<=2e-5,(p,distance)
  ids=oldsf[index];a,b,c=coords[ids];den=cross(b-a,c-a);u=cross(p-a,c-a)/den;w=cross(b-a,p-a)/den;back.append((1-u-w)*v[ids[0],0]+u*v[ids[1],0]+w*v[ids[2],0])
 nv=np.vstack([v,np.c_[back,-newxy[:,0],newxy[:,1]].astype(np.float32)]);mapping[new]=np.arange(len(v),len(nv));newfaces=mapping[nf]
 be,bc=np.unique(np.sort(np.concatenate([newfaces[:,[0,1]],newfaces[:,[1,2]],newfaces[:,[2,0]]]),axis=1),axis=0,return_counts=True);actual={tuple(x) for x in be[bc==1]};expected={tuple(x) for x in boundary}
 write(H/'resample-cdt-boundary.json',dict(expected=len(expected),actual=len(actual),missing_edges=[dict(ids=[int(x) for x in e],positions=nv[list(e)].tolist()) for e in expected-actual],extra_edges=[dict(ids=[int(x) for x in e],positions=nv[list(e)].tolist()) for e in actual-expected]))
 assert actual==expected
 allow=np.zeros(len(nv),bool);allow[np.unique(f[wall])]=True;allow[len(v):]=True;delta=field['field'](q,nv.astype(float),'weathered');delta[~allow]=0;assert abs(delta).max()<4
 original=nv.copy();nv[:,0]=(nv[:,0].astype(float)+delta).astype(np.float32);resultfaces=np.vstack([f[~select],newfaces]);xyz=nv[newfaces].astype(float);areas=np.linalg.norm(np.cross(xyz[:,1]-xyz[:,0],xyz[:,2]-xyz[:,0]),axis=1)*.5
 write(H/'resample-report.json',dict(result='COUPLED_ISOBED_TEMPORARY_MESH',source_unchanged=not bpy.data.is_dirty,source_sha256=sha(source),removed_faces=int(select.sum()),new_faces=len(newfaces),boundary_vertices=len(loop),boundary_edges_exact=True,new_vertices=len(new),total_vertices=len(nv),total_faces=len(resultfaces),minimum_new_triangle_area_m2=float(areas.min()),new_small_triangles=int((areas<=1e-10).sum()),maximum_wall_displacement_m=float(abs(delta).max()),shared_caps_omitted=True,individual_sector_closure_qualified=False,native_accepted=False))
 assert areas.min()>1e-10
 np.savez_compressed(H/'resampled-study.npz',vertices=nv,triangles=resultfaces,new_patch_faces=np.arange(len(f)-int(select.sum()),len(resultfaces)),backing_vertices=original,source_patch_triangles=sf,source_boundary_vertices=loop)
 r=json.loads((H/'resample-report.json').read_text());r.update(cache_sha256=sha(H/'resampled-study.npz'),script_sha256=sha(Path(__file__)),field_sha256=sha(H/'surface-field.py'));write(H/'resample-report.json',r);return r
