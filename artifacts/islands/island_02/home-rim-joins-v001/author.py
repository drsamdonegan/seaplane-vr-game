from pathlib import Path
import bpy,numpy as np,json,hashlib,os
from mathutils.kdtree import KDTree
H=Path(__file__).parent;SOURCE=H/'HomeRimContinuous01.blend'
def main():
 assert os.getpid()==14788 and not SOURCE.exists();inspection=json.loads((H/'source-inspection.json').read_text());objects={};before={}
 coast=next(r for r in inspection['sources'] if r['key']=='Coast');bpy.ops.wm.open_mainfile(filepath=coast['source'],load_ui=False,use_scripts=False)
 for o in list(bpy.data.objects):
  if o.name!=coast['object']:bpy.data.objects.remove(o,do_unlink=True)
 for row in inspection['sources']:
  assert hashlib.sha256(Path(row['source']).read_bytes()).hexdigest()==row['sha256']
  if row['key']=='Coast':o=bpy.data.objects[row['object']]
  else:
   with bpy.data.libraries.load(row['source'],link=False) as (src,dst):dst.objects=[row['object']]
   o=dst.objects[0];bpy.context.scene.collection.objects.link(o)
  o.name='HomeRimJoin_'+row['key']+'_01';o.hide_set(False);o.hide_viewport=False;o.hide_render=False
  if row['key']=='Coast':
   v=np.array([x.co[:] for x in o.data.vertices]);v[:,1]+=90.25;o.data.vertices.foreach_set('co',v.ravel());o.data.update()
  o.data.update();objects[row['key']]=o;before[row['key']]=(np.array([v.co[:] for v in o.data.vertices]),np.array([p.vertices[:] for p in o.data.polygons]),np.array([v.normal[:] for v in o.data.vertices]))
 v,f,n=before['Plateau'];w,g,m=before['Coast'];tree=KDTree(len(w))
 for i,p in enumerate(w):tree.insert(p,i)
 tree.balance();pairs=[]
 for i,p in enumerate(v):
  _,j,dist=tree.find(p)
  if dist<.001:pairs.append((i,j,float(dist)))
 assert len(pairs)==536,len(pairs);nn=n.copy();mm=m.copy();angles=[]
 for i,j,dist in pairs:
  avg=n[i]+m[j];avg/=np.linalg.norm(avg);nn[i]=mm[j]=avg;angles.append(float(np.degrees(np.arccos(np.clip(n[i]@m[j],-1,1)))))
 for key,normals in [('Plateau',nn),('Coast',mm)]:
  o=objects[key];o.data.normals_split_custom_set_from_vertices(normals.tolist());o.data.update();assert np.array_equal(np.array([x.co[:] for x in o.data.vertices]),before[key][0]);assert np.array_equal(np.array([p.vertices[:] for p in o.data.polygons]),before[key][1]);np.savez_compressed(H/(key+'-source.npz'),vertices=before[key][0],triangles=before[key][1],normals=normals)
 bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE),compress=True);sha=hashlib.sha256(SOURCE.read_bytes()).hexdigest();bpy.ops.wm.open_mainfile(filepath=str(SOURCE),load_ui=False,use_scripts=False);assert not bpy.data.is_dirty
 result=dict(result='SHARED_RIM_NORMAL_SOURCE_SAVED_REOPENED',source=str(SOURCE),sha256=sha,shared_vertices=len(pairs),seam_gap_m=max(x[2] for x in pairs),old_normal_disagreement_degrees=dict(median=float(np.median(angles)),maximum=max(angles)),geometry_and_topology_exact=True,visual_review_pending=True);(H/'source.json').write_text(json.dumps(result,indent=2));(H/'seam-pairs.json').write_text(json.dumps(pairs));return result
