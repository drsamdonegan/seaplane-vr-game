"""Inspect and author the shoreline through official Blender MCP only."""
from pathlib import Path
import bpy,numpy as np,json,hashlib,os,runpy,gzip
from mathutils import Vector
from mathutils.bvhtree import BVHTree
H=Path(__file__).parent;P=H.with_name('shore-contact-v002')/'DriftwoodCove_BeachStones01.blend';BASE='2669dafe3f29a142d5e083f8cc3bcefc30dbbfb0df9559f5debd1d47a5155192'
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def array(c,k,n=1,dtype=np.float32):
 a=np.empty(len(c)*n,dtype);c.foreach_get(k,a);return a.reshape(-1,n) if n>1 else a
def write(n,r):(H/n).write_text(json.dumps(r,indent=2)+'\n')
def inspect():
 assert sha(P)==BASE;bpy.ops.wm.open_mainfile(filepath=str(P),use_scripts=False,load_ui=False)
 o=bpy.data.objects['SM_Island02_Continuous69'];m=o.data;assert list(o.location)==[0,0,0] and list(o.scale)==[1,1,1] and not o.modifiers
 v=array(m.vertices,'co',3);f=array(m.loops,'vertex_index',dtype=np.int32).reshape(-1,3);mat=array(m.polygons,'material_index',dtype=np.int32);cn=array(m.corner_normals,'vector',3).reshape(-1,3,3)
 old=H.with_name('shelf-transition-v001');record=json.loads((old/'export-manifest.json').read_text());assert sha(old/'native-expectations.npz')==record['expectations_sha256'];d=np.load(old/'native-expectations.npz')
 assert np.array_equal(v*np.array([100,-100,100],np.float32),d['vertices_cm']) and np.array_equal(f,d['triangles']) and np.array_equal(mat,d['material_indices']);assert np.array_equal(cn*np.array([1,-1,1],np.float32),d['normals'])
 np.savez_compressed(H/'terrain-before.npz',vertices=v,faces=f,materials=mat)
 bv=BVHTree.FromObject(o,bpy.context.evaluated_depsgraph_get());profiles=[]
 for x in [-35,-30,-25,-20,-15,-10,-5,0,5,10,15,20,25,30,35]:
  samples=[]
  for y in np.arange(214,242.001,.2):
   co,n,i,dist=bv.ray_cast(Vector((x,-float(y),6)),Vector((0,0,-1)),20);samples.append(dict(y=float(y),height=co.z if co else None,normal_z=n.z if n else None,material=int(mat[i]) if co else None,face=i))
  profiles.append(dict(x=x,samples=samples))
 write('source-profiles.json',profiles)
 props=[]
 for obj in bpy.context.scene.objects:
  if obj==o or obj.type!='MESH':continue
  p=obj.matrix_world.translation
  if -45<p.x<45 and -245<p.y<-214 and -2.5<p.z<2:props.append(dict(name=obj.name,position=list(p),mesh=obj.data.name,vertices=len(obj.data.vertices)))
 write('near-shore-props.json',props)
 r=dict(result='CURRENT_SHORELINE_SOURCE_INSPECTED',pid=os.getpid(),source=str(P),sha256=BASE,objects=len(bpy.context.scene.objects),terrain_vertices=len(v),terrain_triangles=len(f),material_slots=[x.name for x in m.materials],native_export_positions_topology_normals_roles_exact=True,terrain_archive_sha256=sha(H/'terrain-before.npz'),profiles=len(profiles),nearshore_props=len(props),clean=not bpy.data.is_dirty,whole_goal_accepted=False);write('source-inspection.json',r);return r
def close():
 assert not bpy.data.is_dirty;r=dict(result='SHORELINE_FORM_BLENDER_CLOSED',pid=os.getpid(),source=bpy.data.filepath,clean=True);write('source-closed.json',r)
 from bl_ext.user_default.mcp import mcp_to_blender_server
 mcp_to_blender_server.stop();return r
