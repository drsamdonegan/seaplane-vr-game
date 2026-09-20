"""Inspect the saved entrance bed through official Blender MCP."""
from pathlib import Path
import bpy,numpy as np,json,hashlib,os
from mathutils import Vector
from mathutils.bvhtree import BVHTree
H=Path(__file__).parent;P=H.with_name('shoreline-form-v001')
SOURCE=P/'DriftwoodCove_ShorelineForm01.blend'
EXPECTED='58f199118b2657fda7029aaf4df910c53a4c612dd41c836ed5db1bf7ab7b74b5'
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(name,data):(H/name).write_text(json.dumps(data,indent=2)+'\n')
def array(c,k,n=1,dtype=np.float32):
 a=np.empty(len(c)*n,dtype);c.foreach_get(k,a);return a.reshape(-1,n) if n>1 else a
def inspect():
 assert sha(SOURCE)==EXPECTED
 bpy.ops.wm.open_mainfile(filepath=str(SOURCE),use_scripts=False,load_ui=False)
 o=bpy.data.objects['SM_Island02_Continuous69'];m=o.data
 assert list(o.location)==[0,0,0] and list(o.scale)==[1,1,1] and not o.modifiers
 v=array(m.vertices,'co',3);f=array(m.loops,'vertex_index',dtype=np.int32).reshape(-1,3);mat=array(m.polygons,'material_index',dtype=np.int32)
 manifest=json.loads((P/'export-manifest.json').read_text());assert sha(P/'native-expectations.npz')==manifest['expectations_sha256']
 d=np.load(P/'native-expectations.npz');assert np.array_equal(v*np.array([100,-100,100],np.float32),d['vertices_cm']);assert np.array_equal(f,d['triangles']) and np.array_equal(mat,d['material_indices'])
 bv=BVHTree.FromObject(o,bpy.context.evaluated_depsgraph_get());profiles=[]
 for x in [-60,-40,-25,-15,-10,-5,0,5,10,15,25,40,60]:
  samples=[]
  for y in np.arange(-80,121,2):
   co,n,i,dist=bv.ray_cast(Vector((x,-float(y),5)),Vector((0,0,-1)),100)
   samples.append(dict(y=float(y),height=co.z if co else None,normal_z=n.z if n else None,material=int(mat[i]) if co else None,face=i))
  profiles.append(dict(x=x,samples=samples))
 write('source-profiles.json',profiles)
 # Retain the relevant actual triangles, not a synthesized depth surface.
 tri=v[f];local=tri*np.array([1,-1,1],np.float32)
 selected=(local[:,:,0].max(1)>=-70)&(local[:,:,0].min(1)<=70)&(local[:,:,1].max(1)>=-90)&(local[:,:,1].min(1)<=130)&(local[:,:,2].min(1)<=5)
 np.savez_compressed(H/'entrance-triangles.npz',triangles_local_m=local[selected],materials=mat[selected],source_face_indices=np.nonzero(selected)[0])
 bpy._aaa61_bed_inspection=dict(object=o,bvh=bv,materials=mat)
 r=dict(result='ENTRANCE_BED_SOURCE_INSPECTED',pid=os.getpid(),source=str(SOURCE),sha256=EXPECTED,objects=len(bpy.context.scene.objects),vertices=len(v),triangles=len(f),native_export_positions_topology_roles_exact=True,profiles=len(profiles),retained_triangles=int(selected.sum()),clean=not bpy.data.is_dirty,scope='Downward actual source rays from Z5m through Z-95m; native export arrays checked, no scene mutation or new collision measurement.',whole_goal_accepted=False)
 write('source-inspection.json',r);return r
def close():
 assert not bpy.data.is_dirty;r=dict(result='ENTRANCE_BED_BLENDER_CLOSED',pid=os.getpid(),source=bpy.data.filepath,clean=True);write('source-closed.json',r)
 from bl_ext.user_default.mcp import mcp_to_blender_server
 mcp_to_blender_server.stop();return r
