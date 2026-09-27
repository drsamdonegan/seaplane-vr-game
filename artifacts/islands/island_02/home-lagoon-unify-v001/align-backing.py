"""Seat the hidden backing behind the current detailed visible front."""
from pathlib import Path
import bpy,numpy as np,json,math,hashlib
from mathutils import Vector
from mathutils.bvhtree import BVHTree
H=Path(__file__).parent;SOURCE=H/'HomeLagoonUnited.blend'
def main():
 assert not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==SOURCE.resolve();d=np.load(H/'Backing-geometry.npz');v=d['vertices'].copy();f=d['triangles'];before=v.copy();vs=[];fs=[];offset=0
 for key in ['Beach02A','Pier02B']:
  a=np.load(H/(key+'-geometry.npz'));vs.append(a['vertices']);fs.append(a['triangles']+offset);offset+=len(a['vertices'])
 tree=BVHTree.FromPolygons(np.concatenate(vs).tolist(),np.concatenate(fs).tolist(),all_triangles=True);moved=[]
 for i in np.flatnonzero(v[:,2]>2.5):
  p=v[i];r=math.hypot(p[0],p[1]-52.5);direction=Vector((p[0]/r,(p[1]-52.5)/r,0));point,normal,face,dist=tree.ray_cast(Vector((0,52.5,float(p[2]))),direction,220)
  if point is None or not -.25<dist-r<.75:continue
  shift=max(0,dist+.025-r)
  if shift>0:v[i,0]+=direction.x*shift;v[i,1]+=direction.y*shift;moved.append(shift)
 assert np.array_equal(v[v[:,2]<=2.5],before[before[:,2]<=2.5]);aa=np.linalg.norm(np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]),axis=1);assert aa.min()>1e-12
 (H/'Backing-before-alignment.npz').write_bytes((H/'Backing-geometry.npz').read_bytes());np.savez_compressed(H/'Backing-geometry.npz',vertices=v,triangles=f,materials=d['materials'],base_vertices=d['base_vertices'],delta_m=d['delta_m'])
 o=bpy.data.objects['HomeUnited_Backing_01'];o.data.vertices.foreach_set('co',v.ravel());o.data.update();bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE),compress=True);sha=hashlib.sha256(SOURCE.read_bytes()).hexdigest();bpy.ops.wm.open_mainfile(filepath=str(SOURCE),load_ui=False,use_scripts=False);assert not bpy.data.is_dirty
 report=dict(result='HIDDEN_BACKING_SEATED_BEHIND_VISIBLE_FRONT',vertices_moved=len(moved),maximum_offset_m=max(moved),front_clearance_m=.025,lower_shore_exact=True,source_sha256=sha);(H/'backing-alignment.json').write_text(json.dumps(report,indent=2));source=json.loads((H/'source.json').read_text());source['sha256']=sha;source['backing_alignment']=report;(H/'source.json').write_text(json.dumps(source,indent=2));return report
