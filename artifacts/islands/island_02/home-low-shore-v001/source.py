"""Blender MCP inspection and radial cross-section survey of current Rear03."""
from pathlib import Path
import bpy,numpy as np,json,hashlib,os,time
from mathutils import Vector
from mathutils.bvhtree import BVHTree
H=Path(__file__).parent;P=H.with_name('home-lagoon-unify-v001');SOURCE=P/'HomeLagoonUnited.blend';BASE='492eb4ad643df60cf2925502093712506a26d5ae1b815bee577481db1e54df94'
def arr(c,k,n=1,dtype=np.float32):
 a=np.empty(len(c)*n,dtype);c.foreach_get(k,a);return a.reshape(-1,n) if n>1 else a
def inspect():
 assert not bpy.data.is_dirty and hashlib.sha256(SOURCE.read_bytes()).hexdigest()==BASE
 bpy.ops.wm.open_mainfile(filepath=str(SOURCE),load_ui=False,use_scripts=False)
 o=bpy.data.objects['HomeUnited_Rear03_01'];m=o.data;v=arr(m.vertices,'co',3);f=arr(m.loops,'vertex_index',dtype=np.int32).reshape(-1,3);mat=arr(m.polygons,'material_index',dtype=np.int32);d=np.load(P/'Rear03-geometry.npz')
 assert np.array_equal(v,d['vertices'].astype(np.float32)) and np.array_equal(f,d['triangles']) and np.array_equal(mat,d['materials'])
 report=dict(result='CURRENT_REAR_SHORE_SOURCE_INSPECTED',pid=os.getpid(),source=str(SOURCE),sha256=BASE,objects=len(bpy.data.objects),vertices=len(v),triangles=len(f),uvs=[x.name for x in m.uv_layers],custom_normals=m.has_custom_normals,attributes=[dict(name=x.name,domain=x.domain,data_type=x.data_type) for x in m.attributes],matrix_world=[list(row) for row in o.matrix_world])
 (H/'source-inspection.json').write_text(json.dumps(report,indent=2));return report
def sections():
 assert not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==SOURCE.resolve();started=time.monotonic();m=bpy.data.objects['HomeUnited_Rear03_01'].data;v=arr(m.vertices,'co',3);f=arr(m.loops,'vertex_index',dtype=np.int32).reshape(-1,3)
 # Finite rays sample the actual front surface; no generated scenery is used.
 tree=BVHTree.FromPolygons(v.tolist(),f.tolist(),all_triangles=True);a=np.radians(np.arange(87,193,.18));z=np.arange(-8,3.01,.08);r=np.full((len(a),len(z)),np.nan)
 for i,theta in enumerate(a):
  direction=Vector((float(np.cos(theta)),float(np.sin(theta)),0))
  for j,height in enumerate(z):
   p,_,_,dist=tree.ray_cast(Vector((0,52.5,float(height))),direction,220)
   if p is not None:r[i,j]=dist
 np.savez_compressed(H/'radial-profile.npz',angles=a,heights=z,radii=r)
 report=dict(result='CURRENT_LOW_SHORE_RADIAL_SECTIONS',samples=r.size,valid=int(np.isfinite(r).sum()),elapsed=time.monotonic()-started);(H/'radial-profile.json').write_text(json.dumps(report,indent=2));return report
