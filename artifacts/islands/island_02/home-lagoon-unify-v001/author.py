"""Blender MCP source: continuous deformation through old section joins."""
from pathlib import Path
import bpy,numpy as np,json,os,runpy,hashlib,time
from mathutils import Vector
H=Path(__file__).parent;F=runpy.run_path(str(H/'field.py'));C=F['C'];SOURCE=H/'HomeLagoonUnited.blend'
def refine(v,f,m,field,locked):
 edges,inv=np.unique(np.sort(np.stack([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]],1).reshape(-1,2),axis=1),axis=0,return_inverse=True)
 q=v[edges];midpoint=q.mean(1);d=F['displacement'](v,field);dm=F['displacement'](midpoint,field)
 take=(np.maximum(abs(d[edges]).max(1),abs(dm))>.004)&(np.linalg.norm(q[:,1]-q[:,0],axis=1)>C['maximum_edge_m'])
 for i in np.flatnonzero(take):
  if tuple(edges[i]) in locked:take[i]=False
 mids=np.full(len(edges),-1,int);mids[take]=len(v)+np.arange(take.sum());v=np.r_[v,midpoint[take]];mid=mids[inv.reshape(-1,3)];flags=(mid>=0).astype(int);codes=flags[:,0]+2*flags[:,1]+4*flags[:,2];out=[];materials=[]
 patterns={0:[[0,1,2]],1:[[0,3,2],[3,1,2]],2:[[0,1,4],[0,4,2]],4:[[0,1,5],[1,2,5]],3:[[3,1,4],[0,3,2],[3,4,2]],5:[[0,3,5],[3,1,2],[3,2,5]],6:[[5,4,2],[0,1,5],[1,4,5]],7:[[0,3,5],[3,1,4],[5,4,2],[3,4,5]]}
 for code,pattern in patterns.items():
  sel=codes==code;a=np.c_[f[sel],mid[sel]];out.append(a[:,np.array(pattern)].reshape(-1,3));materials.append(np.repeat(m[sel],len(pattern)))
 return v,np.concatenate(out),np.concatenate(materials),int(take.sum())
def make(name,v,f,m):
 mesh=bpy.data.meshes.new(name);mesh.from_pydata(v.tolist(),[],f.tolist());mesh.update();o=bpy.data.objects.new(name,mesh);bpy.context.scene.collection.objects.link(o)
 for n in ['HomeDryLimestone','HomeSubmergedLimestone']:mesh.materials.append(bpy.data.materials.get(n) or bpy.data.materials.new(n))
 mesh.polygons.foreach_set('use_smooth',np.ones(len(f),bool));mesh.polygons.foreach_set('material_index',m)
 uv=mesh.uv_layers.new(name='UV0World');uvs=np.c_[F['angle'](v)*110,v[:,2]]/4;idx=np.empty(len(mesh.loops),int);mesh.loops.foreach_get('vertex_index',idx);uv.data.foreach_set('uv',uvs[idx].ravel());return o
def main():
 assert os.getpid()==23128 and not bpy.data.is_dirty and not bpy.data.filepath and not SOURCE.exists()
 field=F['load']();outer=F['kd'](field['outside']);report=[];started=time.monotonic();arrays={}
 for key in C['keys']:
  (H/'author-progress.json').write_text(json.dumps(dict(key=key,phase='refining',elapsed=time.monotonic()-started)))
  data=np.load(H/(key+'-source.npz'));ov=data['vertices'];of=data['triangles'];om=data['materials'];v,f,m=ov.copy(),of.copy(),om.copy();steps=[]
  boundary=data['boundary'];external=np.array([outer.find(Vector(p))[2]<.025 for p in ov[np.unique(boundary)]]);lockv=np.unique(boundary)[external];locked=set(map(tuple,boundary[np.isin(boundary,lockv).any(1)]))
  for _ in range(C['subdivide_passes']):
   v,f,m,n=refine(v,f,m,field,locked);steps.append(n)
   if not n:break
  base=v.copy();dr=F['displacement'](v,field);ids=np.flatnonzero(abs(dr)>0)
  distances=np.array([outer.find(Vector(v[i]))[2] for i in ids]);dr[ids]*=F['smooth'](distances/C['external_boundary_fade_m'])
  dr[lockv]=0
  a=F['angle'](v);v[:,0]+=dr*np.cos(a);v[:,1]+=dr*np.sin(a)
  assert np.array_equal(v[base[:,2]<=C['lower_fixed_m']],base[base[:,2]<=C['lower_fixed_m']])
  # The shared polar map leaves angle/height fixed. Orientations in this chart
  # cannot reverse; explicit area checks guard inherited thin facets.
  before=np.cross(base[f[:,1]]-base[f[:,0]],base[f[:,2]]-base[f[:,0]]);after=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);aa=np.linalg.norm(after,axis=1);ba=np.linalg.norm(before,axis=1)
  bad=(aa<ba*.015)|((ba>=1e-13)&(aa<1e-13))
  if bad.any():
   (H/'invalid-facets.json').write_text(json.dumps(dict(key=key,faces=f[bad].tolist(),before_area=ba[bad].tolist(),after_area=aa[bad].tolist(),positions=base[f[bad]].tolist(),delta=dr[f[bad]].tolist()),indent=2));raise AssertionError((key,int(bad.sum())))
  assert np.array_equal(v[lockv],ov[lockv])
  # Exact shared vertices use this same world field, including the backing.
  arrays[key]=(ov,of,om,v,f,m);np.savez_compressed(H/(key+'-geometry.npz'),vertices=v,triangles=f,materials=m,base_vertices=base,delta_m=dr)
  report.append(dict(key=key,vertices=len(v),triangles=len(f),subdivision=steps,changed_vertices=int((abs(dr)>1e-6).sum()),max_radial_delta_m=float(abs(dr).max()),minimum_area_m2=float(aa.min()*.5),inherited_tiny_facets=int((ba<1e-13).sum()),unchanged_low_shore=True,external_locked_vertices=len(lockv),external_locked_edges=len(locked)))
 for o in list(bpy.data.objects):bpy.data.objects.remove(o,do_unlink=True)
 for key,(ov,of,om,v,f,m) in arrays.items():
  old=make('Previous_'+key,ov,of,om);old.hide_render=True;old.hide_set(True)
  new=make('HomeUnited_'+key+'_01',v,f,m)
  if key=='Backing':new.hide_render=True;new.hide_set(True)
 bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE),compress=True);sha=hashlib.sha256(SOURCE.read_bytes()).hexdigest();bpy.ops.wm.open_mainfile(filepath=str(SOURCE),load_ui=False,use_scripts=False);assert not bpy.data.is_dirty
 result=dict(result='COHERENT_HOME_CLIFF_SOURCE_SAVED_REOPENED',source=str(SOURCE),sha256=sha,meshes=report,elapsed=time.monotonic()-started,visual_review_pending=True)
 (H/'source.json').write_text(json.dumps(result,indent=2));return result
