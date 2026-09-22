"""Read current terrain and current jetty footprint through official Blender MCP."""
from pathlib import Path
import bpy,numpy as np,json,hashlib,os,gzip
from mathutils import Vector,Quaternion,Matrix
from mathutils.bvhtree import BVHTree
H=Path(__file__).parent;P=H.with_name('shoreline-form-v001')/'DriftwoodCove_ShorelineForm01.blend'
BASE='58f199118b2657fda7029aaf4df910c53a4c612dd41c836ed5db1bf7ab7b74b5'
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def array(c,k,n=1,dtype=np.float32):
 a=np.empty(len(c)*n,dtype);c.foreach_get(k,a);return a.reshape(-1,n) if n>1 else a
def write(n,r):(H/n).write_text(json.dumps(r,indent=2)+'\n')
def inspect():
 assert sha(P)==BASE;bpy.ops.wm.open_mainfile(filepath=str(P),use_scripts=False,load_ui=False)
 o=bpy.data.objects['SM_Island02_Continuous69'];m=o.data;v=array(m.vertices,'co',3);f=array(m.loops,'vertex_index',dtype=np.int32).reshape(-1,3);mat=array(m.polygons,'material_index',dtype=np.int32)
 prev=np.load(H.with_name('shoreline-form-v001')/'proposal.npz');assert np.array_equal(v,prev['vertices']);assert len(f)==2985174
 np.savez_compressed(H/'terrain-before.npz',vertices=v,faces=f,materials=mat)
 world=json.loads(gzip.decompress((H.with_name('camp-detail-v003')/'production-world.json.gz').read_bytes()));actor=next(a for a in world['actors'].values() if a['label']=='Island02_BarrelJetty');jetty=json.loads((H.with_name('jetty-shape-v002')/'physical.json').read_text());bounds=[]
 # Native local geometry is in centimetres. Rotate native world back to island local metres.
 for name,role in [('SM_Island02_FloatingJetty','deck'),('SM_Island02_ShoreLink','shore_link')]:
  c=next(c for c in actor['components'].values() if c.get('mesh','').endswith('.'+name));t=c['world_transform'];q=Quaternion((t[6],t[3],t[4],t[5]));rot=q.to_matrix();row=next(r for r in jetty['geometry'] if r['name']==name);lo,hi=row['mesh_bounds_cm'];points=[]
  for x in (lo[0],hi[0]):
   for y in (lo[1],hi[1]):
    for z in (lo[2],hi[2]):
     w=rot@Vector((x*t[7],y*t[8],z*t[9]))+Vector(t[:3]);dx=(w.x-234000)/100;dy=(w.y-312000)/100;points.append([.8*dx-.6*dy,.6*dx+.8*dy,w.z/100])
  a=np.array(points);bounds.append(dict(role=role,component=c['mesh'],local_aabb_m=[a.min(0).tolist(),a.max(0).tolist()],world_transform=t))
 write('jetty-footprint.json',dict(bounds=bounds,scope='Conservative transformed native mesh AABBs. Same current mesh identities as JettyShape02 physical proof; not a swept dynamic envelope.'))
 r=dict(result='CURRENT_BANK_SOURCE_INSPECTED',pid=os.getpid(),source=str(P),sha256=BASE,objects=len(bpy.context.scene.objects),vertices=len(v),triangles=len(f),current_vertices_exact=True,clean=not bpy.data.is_dirty);write('source-inspection.json',r);return r
def close():
 assert not bpy.data.is_dirty;r=dict(result='SOURCE_CLOSED',pid=os.getpid(),source=bpy.data.filepath,clean=True);write('source-closed.json',r)
 from bl_ext.user_default.mcp import mcp_to_blender_server
 mcp_to_blender_server.stop();return r
