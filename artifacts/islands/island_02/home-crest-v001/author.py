"""Shared Blender crest shaping with existing strata and native topology retained."""
from pathlib import Path
import bpy,numpy as np,json,runpy,os,hashlib
H=Path(__file__).parent;F=runpy.run_path(str(H/'field.py'));C=F['C'];SOURCE=H/'HomeNaturalCrest.blend'
def make(name,v,f,m,ground=False):
 mesh=bpy.data.meshes.new(name);mesh.from_pydata(v.tolist(),[],f.tolist());mesh.update();o=bpy.data.objects.new(name,mesh);bpy.context.scene.collection.objects.link(o)
 for n in (['HomeGround'] if ground else ['HomeDryLimestone','HomeSubmergedLimestone']):mesh.materials.append(bpy.data.materials.get(n) or bpy.data.materials.new(n))
 mesh.polygons.foreach_set('use_smooth',np.ones(len(f),bool));mesh.polygons.foreach_set('material_index',m)
 uv=mesh.uv_layers.new(name='UV0World');a=np.arctan2(v[:,1]-142.75,v[:,0]);uvs=(v[:,:2]/4 if ground else np.c_[a*110,v[:,2]]/4);idx=np.empty(len(mesh.loops),int);mesh.loops.foreach_get('vertex_index',idx);uv.data.foreach_set('uv',uvs[idx].ravel());return o
def main():
 assert os.getpid()==9680 and not bpy.data.is_dirty and not bpy.data.filepath and not SOURCE.exists();report=[];arrays={}
 for key in C['keys']:
  d=np.load(H/(key+'-source.npz'));base=d['vertices'];f=d['triangles'];m=d['materials'];v=F['deform'](base);delta=v-base;changed=np.linalg.norm(delta,axis=1)>1e-6
  assert np.array_equal(v[:,:2],base[:,:2]);assert np.array_equal(v[base[:,2]<=C['fixed_below_m']],base[base[:,2]<=C['fixed_below_m']]);assert np.array_equal(v[F['weight'](base)==0],base[F['weight'](base)==0])
  before=np.cross(base[f[:,1]]-base[f[:,0]],base[f[:,2]]-base[f[:,0]]);after=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);aa=np.linalg.norm(after,axis=1);ba=np.linalg.norm(before,axis=1);assert not np.any(aa<ba*.10),(key,float((aa/ba).min()))
  # Equal source seam coordinates receive exactly equal world deformations.
  np.savez_compressed(H/(key+'-geometry.npz'),vertices=v,triangles=f,materials=m,base_vertices=base)
  region=(base[:,0]>60)&(base[:,0]<78)&(base[:,1]>123)&(base[:,1]<142)
  report.append(dict(key=key,vertices=len(v),triangles=len(f),changed_vertices=int(changed.sum()),maximum_lowering_m=float(-delta[:,2].min()),old_peak_m=float(base[region,2].max()),new_peak_m=float(v[region,2].max()),minimum_area_ratio=float((aa/ba).min()),xy_exact=True,low_and_outside_exact=True));arrays[key]=(base,v,f,m)
 for o in list(bpy.data.objects):bpy.data.objects.remove(o,do_unlink=True)
 for key,(base,v,f,m) in arrays.items():
  old=make('Previous_'+key,base,f,m,key=='Plateau');old.hide_render=True;old.hide_set(True);new=make('HomeCrest_'+key+'_01',v,f,m,key=='Plateau')
  if key=='Backing':new.hide_render=True;new.hide_set(True)
 bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE),compress=True);sha=hashlib.sha256(SOURCE.read_bytes()).hexdigest();bpy.ops.wm.open_mainfile(filepath=str(SOURCE),load_ui=False,use_scripts=False);assert not bpy.data.is_dirty
 result=dict(result='NATURAL_CREST_SOURCE_SAVED_REOPENED',source=str(SOURCE),sha256=sha,meshes=report,visual_review_pending=True);(H/'source.json').write_text(json.dumps(result,indent=2));return result
