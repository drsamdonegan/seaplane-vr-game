"""Read the currently accepted Blender terrain through official Blender MCP."""
from pathlib import Path
import bpy,numpy as np,json,hashlib,os
H=Path(__file__).parent;P=H.with_name('beach-remesh-v001')/'DriftwoodCove_BeachRemesh01.blend'
BASE='dbe13ab8080eda884e27b39d54895a6bcdabbcaa591a3919beb13ded7ca0b0eb'
def write(n,r):(H/n).write_text(json.dumps(r,indent=2)+'\n')

def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def array(c,k,n=1,dtype=np.float32):
 a=np.empty(len(c)*n,dtype);c.foreach_get(k,a);return a.reshape(-1,n) if n>1 else a
def inspect():
 assert not bpy.data.is_dirty
 expected=json.loads((H.with_name('shallow-colour-v001')/'production-manifest.json').read_text(encoding='utf-8'))['source']['sha256'];assert sha(P)==expected
 bpy.ops.wm.open_mainfile(filepath=str(P),use_scripts=False,load_ui=False)
 o=bpy.data.objects['SM_Island02_Continuous69'];m=o.data;v=array(m.vertices,'co',3);f=array(m.loops,'vertex_index',dtype=np.int32).reshape(-1,3);mat=array(m.polygons,'material_index',dtype=np.int32)
 prev=np.load(H.with_name('beach-remesh-v001')/'proposal.npz');assert np.array_equal(v,prev['vertices']) and np.array_equal(f,prev['faces']) and np.array_equal(mat,prev['materials'])
 np.savez_compressed(H/'terrain-before.npz',vertices=v,faces=f,materials=mat)
 r=dict(result='CURRENT_RETAINED_TERRAIN_INSPECTED',pid=os.getpid(),source=str(P),sha256=expected,objects=len(bpy.context.scene.objects),vertices=len(v),triangles=len(f),source_arrays_exact=True,clean=not bpy.data.is_dirty)
 (H/'source-inspection.json').write_text(json.dumps(r,indent=2)+'\n',encoding='utf-8');return r
def close():
 assert not bpy.data.is_dirty;r=dict(result='SOURCE_CLOSED',pid=os.getpid(),source=bpy.data.filepath,clean=True);(H/'source-closed.json').write_text(json.dumps(r,indent=2)+'\n',encoding='utf-8')
 from bl_ext.user_default.mcp import mcp_to_blender_server
 mcp_to_blender_server.stop();return r
