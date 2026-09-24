"""Current shelf source inspection and bounded authoring, through official Blender MCP."""
from pathlib import Path
import bpy,numpy as np,json,hashlib,os,runpy,gzip,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
H=Path(__file__).parent;P=H.with_name('reef-clusters-v001')/'DriftwoodCove_ReefClusters01.blend';BASE='5a7d46a7136320b0d5d1319ca182d4227b8ac17cfdaecc31db58a595dc091d75'
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def array(c,k,n=1,dtype=np.float32):
 a=np.empty(len(c)*n,dtype);c.foreach_get(k,a);return a.reshape(-1,n) if n>1 else a
def write(n,r):(H/n).write_text(json.dumps(r,indent=2)+'\n')

def inspect():
 assert sha(P)==BASE;bpy.ops.wm.open_mainfile(filepath=str(P),use_scripts=False,load_ui=False);o=bpy.data.objects['SM_Island02_Continuous69'];m=o.data;assert list(o.location)==[0,0,0] and list(o.scale)==[1,1,1] and not o.modifiers
 v=array(m.vertices,'co',3);f=array(m.loops,'vertex_index',dtype=np.int32).reshape(-1,3);mat=array(m.polygons,'material_index',dtype=np.int32);normals=array(m.corner_normals,'vector',3).reshape(-1,3,3)
 prior=H.with_name('beach-foot-v001')/'transition-v002';record=json.loads((prior/'export-manifest.json').read_text());assert sha(prior/'native-expectations.npz')==record['expectations_sha256'];d=np.load(prior/'native-expectations.npz');sign=np.array([100,-100,100],np.float32)
 assert np.array_equal(v*sign,d['vertices_cm']) and np.array_equal(f,d['triangles']) and np.array_equal(mat,d['material_indices']);assert np.array_equal(normals*np.array([1,-1,1],np.float32),d['normals'])
 np.savez_compressed(H/'terrain-before.npz',vertices=v,faces=f,materials=mat)
 bv=BVHTree.FromObject(o,bpy.context.evaluated_depsgraph_get());profiles=[]
 for x in [20,25,30,35,40,45,50]:
  samples=[]
  for y in np.arange(207,231.001,.2):
   co,n,i,dist=bv.ray_cast(Vector((x,-float(y),5)),Vector((0,0,-1)),18);samples.append(dict(y=float(y),height=co.z if co else None,normal_z=n.z if n else None,material=int(mat[i]) if co else None,face=i))
  profiles.append(dict(x=x,samples=samples))
 write('source-profiles.json',profiles)
 result=dict(result='SHELF_TRANSITION_CURRENT_SOURCE_INSPECTED',pid=os.getpid(),source=str(P),sha256=BASE,objects=len(bpy.context.scene.objects),terrain_vertices=len(v),terrain_triangles=len(f),material_slots=[x.name for x in m.materials],native_export_positions_topology_normals_roles_exact=True,terrain_archive_sha256=sha(H/'terrain-before.npz'),profiles=len(profiles),clean=not bpy.data.is_dirty,whole_goal_accepted=False);write('source-inspection.json',result);return result

def close():
 assert not bpy.data.is_dirty;write('source-closed.json',dict(pid=os.getpid(),source=bpy.data.filepath,clean=True));from bl_ext.user_default.mcp import mcp_to_blender_server;mcp_to_blender_server.stop();return dict(result='SHELF_TRANSITION_BLENDER_CLOSED',pid=os.getpid())
