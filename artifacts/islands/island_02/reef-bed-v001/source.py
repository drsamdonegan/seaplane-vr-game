"""Read current master through official Blender MCP before a broad reef-bed pass."""
from pathlib import Path
import bpy,json,numpy as np,hashlib,os,runpy,gzip
from mathutils import Vector
from mathutils.bvhtree import BVHTree
H=Path(__file__).parent
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(n,r):(H/n).write_text(json.dumps(r,indent=2)+'\n')
def inspect():
 base=json.loads((H/'baseline.json').read_text())['saved'];p=Path(base['source_file']);assert sha(p)==base['source_sha256'];assert not (H/'source-inspection.json').exists();bpy.ops.wm.open_mainfile(filepath=str(p),use_scripts=False,load_ui=False)
 terrain=bpy.data.objects['SM_Island02_Continuous69'];assert np.array_equal(np.array(terrain.matrix_world),np.eye(4)) and not terrain.modifiers;bv=BVHTree.FromObject(terrain,bpy.context.evaluated_depsgraph_get());survey=[]
 for x in range(-90,91,3):
  for y in range(40,253,3):
   co,n,i,d=bv.ray_cast(Vector((x,-y,.05)),Vector((0,0,-1)),30)
   if co is not None:survey.append(dict(x=x,y=y,z=co.z,normal_z=n.z,material=terrain.data.polygons[i].material_index,face=i,route=abs(x)<19 or (x/34)**2+((y-181)/31)**2<1))
 reef=[o for o in bpy.context.scene.objects if o.name.startswith('Island02_ReefShelf_')];assert len(reef)==599;meshes={};poses=[]
 for o in reef:
  poses.append(dict(name=o.name,mesh=o.data.name,position_m=[o.location.x,-o.location.y,o.location.z],matrix=[list(r) for r in o.matrix_world]))
  if o.data.name not in meshes:
   m=o.data;m.calc_loop_triangles();v=np.array([p.co[:] for p in m.vertices]);meshes[m.name]=dict(vertices=len(v),triangles=len(m.loop_triangles),bounds=[v.min(0).tolist(),v.max(0).tolist()],materials=[x.name for x in m.materials],uv_layers=[x.name for x in m.uv_layers])
 write('seabed-survey.json',survey);write('existing-reef.json',poses)
 r=dict(result='CURRENT_REEF_BED_SOURCE_INSPECTED',pid=os.getpid(),source=str(p),source_sha256=base['source_sha256'],objects=len(bpy.context.scene.objects),reef_stones=len(reef),meshes=meshes,terrain_materials=[x.name for x in terrain.data.materials],survey_samples=len(survey),clean=not bpy.data.is_dirty,whole_goal_accepted=False);write('source-inspection.json',r);return r
def close():
 assert not bpy.data.is_dirty;r=dict(result='REEF_BED_SOURCE_CLOSED',pid=os.getpid(),source=bpy.data.filepath);write('source-closed.json',r);from bl_ext.user_default.mcp import mcp_to_blender_server;mcp_to_blender_server.stop();return r
