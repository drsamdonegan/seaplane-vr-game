"""Inspect current source and construct an explicit continuous arch-foot patch via MCP."""
from pathlib import Path
import bpy,numpy as np,json,hashlib,os
H=Path(__file__).parent;P=H.with_name('shore-grade-v001')/'DriftwoodCove_ShoreGrade01.blend';BASE='bbca346d9916202c9fd87ce4a704aac984cd56eab0568c979f3dde7954885127'
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def arr(c,k,n=1,dtype=np.float32):
 a=np.empty(len(c)*n,dtype);c.foreach_get(k,a);return a.reshape(-1,n) if n>1 else a
def write(n,x):(H/n).write_text(json.dumps(x,indent=2)+'\n')
def inspect():
 assert sha(P)==BASE;bpy.ops.wm.open_mainfile(filepath=str(P),use_scripts=False,load_ui=False)
 o=bpy.data.objects['SM_Island02_Continuous69'];m=o.data;assert list(o.location)==[0,0,0] and list(o.scale)==[1,1,1] and not o.modifiers
 v=arr(m.vertices,'co',3);f=arr(m.loops,'vertex_index',dtype=np.int32).reshape(-1,3);d=np.load(H.with_name('shore-grade-v001')/'native-expectations.npz')
 assert np.array_equal(v*np.array([100,-100,100],np.float32),d['vertices_cm']);assert np.array_equal(f,d['triangles'])
 r=dict(result='CURRENT_SHORE_GRADE_SOURCE_INSPECTED',pid=os.getpid(),source=str(P),sha256=BASE,vertices=len(v),triangles=len(f),attributes=[dict(name=a.name,type=a.data_type,domain=a.domain) for a in m.attributes],uvs=[x.name for x in m.uv_layers],colors=[dict(name=x.name,type=x.data_type,domain=x.domain) for x in m.color_attributes],objects=len(bpy.context.scene.objects),clean=not bpy.data.is_dirty,materials=[x.name for x in m.materials]);write('source-inspection.json',r);return r
def close():
 assert not bpy.data.is_dirty;r=dict(result='ARCH_JUNCTION_SOURCE_CLOSED',pid=os.getpid(),source=bpy.data.filepath,clean=True);write('source-closed.json',r)
 from bl_ext.user_default.mcp import mcp_to_blender_server
 mcp_to_blender_server.stop();return r

def inspect_boundary():
 assert not bpy.data.is_dirty
 d=np.load(H/'patch-input.npz');f=d['faces'];cut=d['cut'];loop=d['loop'];m=bpy.data.objects['SM_Island02_Continuous69'].data
 uv=arr(m.uv_layers.active.data,'uv',2).reshape(-1,3,2);normals=arr(m.corner_normals,'vector',3).reshape(-1,3,3);mat=arr(m.polygons,'material_index',dtype=np.int32);rows=[]
 cf=f[cut];ids=np.flatnonzero(cut)
 for vid in loop:
  fi,ci=np.where(cf==vid);rows.append(dict(vertex=int(vid),faces=ids[fi].tolist(),corners=ci.tolist(),uv=uv[ids[fi],ci].tolist(),normals=normals[ids[fi],ci].tolist(),materials=mat[ids[fi]].tolist()))
 r=dict(result='BOUNDARY_ATTRIBUTES_INSPECTED',vertices=rows,clean=True);write('boundary-attributes.json',r)
 return dict(result=r['result'],vertices=len(rows),uv_seam_vertices=sum(np.ptp(x['uv'],axis=0).max()>1e-6 for x in rows),normal_seam_vertices=sum(np.ptp(x['normals'],axis=0).max()>1e-5 for x in rows),clean=True)
