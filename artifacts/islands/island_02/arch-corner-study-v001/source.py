"""Versioned underwater limestone relief derivative through Blender MCP; original master stays untouched."""
from pathlib import Path
import bpy,numpy as np,json,hashlib,os
H=Path(__file__).parent;S=H.with_name('shoreline-form-v001');P=S/'DriftwoodCove_ShorelineForm01.blend';BASE='58f199118b2657fda7029aaf4df910c53a4c612dd41c836ed5db1bf7ab7b74b5'
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def arr(c,k,n=1,dtype=np.float32):
 a=np.empty(len(c)*n,dtype);c.foreach_get(k,a);return a.reshape(-1,n) if n>1 else a
def write(n,r):(H/n).write_text(json.dumps(r,indent=2)+'\n')
def inspect():
 assert sha(P)==BASE;bpy.ops.wm.open_mainfile(filepath=str(P),use_scripts=False,load_ui=False);o=bpy.data.objects['SM_Island02_Continuous69'];m=o.data
 assert list(o.location)==[0,0,0] and list(o.scale)==[1,1,1] and not o.modifiers
 v=arr(m.vertices,'co',3);f=arr(m.loops,'vertex_index',dtype=np.int32).reshape(-1,3);d=np.load(S/'native-expectations.npz')
 assert np.array_equal(v*np.array([100,-100,100],np.float32),d['vertices_cm']) and np.array_equal(f,d['triangles'])
 r=dict(result='ARCH_CORNER_STUDY_SOURCE_INSPECTED',pid=os.getpid(),source=str(P),sha256=BASE,vertices=len(v),triangles=len(f),attributes=[dict(name=x.name,type=x.data_type,domain=x.domain,count=len(x.data)) for x in m.attributes],uvs=[x.name for x in m.uv_layers],colors=[dict(name=x.name,type=x.data_type,domain=x.domain) for x in m.color_attributes],materials=[x.name for x in m.materials],objects=len(bpy.context.scene.objects),clean=not bpy.data.is_dirty,scope='Original main terrain source inspected before local derivative authoring')
 write('source-inspection.json',r);return r
def close():
 assert not bpy.data.is_dirty;r=dict(result='ARCH_CORNER_STUDY_SOURCE_CLOSED',pid=os.getpid(),file=bpy.data.filepath);write('source-closed.json',r)
 from bl_ext.user_default.mcp import mcp_to_blender_server
 mcp_to_blender_server.stop();return r

def sections():
 assert Path(bpy.data.filepath).resolve()==P.resolve() and not bpy.data.is_dirty
 m=bpy.data.objects['SM_Island02_Continuous69'].data;v=arr(m.vertices,'co',3).astype(float)*[1,-1,1];f=arr(m.loops,'vertex_index',dtype=np.int32).reshape(-1,3);mat=arr(m.polygons,'material_index',dtype=np.int32);t=v[f];lo=t.min(1);hi=t.max(1);region=(lo[:,0]<40)&(hi[:,0]>-40)&(lo[:,1]<115)&(hi[:,1]>55);rows=[]
 for z in [-12.,-8.,-6.,-3.,-1.,.1,1.,2.,3.,5.]:
  ids=np.flatnonzero(region&(lo[:,2]<z)&(hi[:,2]>z));segments=[]
  for i in ids:
   tri=t[i];points=[]
   for j in range(3):
    a=tri[j];b=tri[(j+1)%3]
    if (a[2]<z and b[2]>=z) or (b[2]<z and a[2]>=z):points.append((a+(b-a)*(z-a[2])/(b[2]-a[2]))[:2].tolist())
   if len(points)==2:segments.append(dict(xy=points,material=int(mat[i]),face=int(i)))
  rows.append(dict(z=z,segments=segments))
 write('cross-sections.json',dict(result='EXACT_SOURCE_CROSS_SECTIONS',source_sha256=BASE,coordinates='Island local metres; XY intersections with exact current source triangles',rows=rows));return dict(result='EXACT_SOURCE_CROSS_SECTIONS',levels=len(rows),segments=sum(len(r['segments']) for r in rows),source_clean=not bpy.data.is_dirty)
