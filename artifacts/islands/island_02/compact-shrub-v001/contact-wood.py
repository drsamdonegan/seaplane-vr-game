"""Read-only solid root containment diagnostic through Blender MCP."""
from pathlib import Path
import bpy,numpy as np,json,hashlib,os,math,runpy,time
from mathutils import Vector
from mathutils.bvhtree import BVHTree
H=Path(__file__).parent;T=H.with_name('shoreline-form-v001')/'DriftwoodCove_ShorelineForm01.blend';P=H/'CompactShrubs01.blend'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(n,v):(H/n).write_text(json.dumps(v,indent=2)+'\n')
def inspect():
 assert not bpy.data.is_dirty and not bpy.data.filepath
 assert sha(T)=='58f199118b2657fda7029aaf4df910c53a4c612dd41c836ed5db1bf7ab7b74b5' and sha(P)==read(H/'manifest.json')['blend_sha256']
 v=dict(result='COMPACT_CONTACT_INPUTS_INSPECTED',pid=os.getpid(),terrain_sha256=sha(T),plant_sha256=sha(P),initial_objects=[o.name for o in bpy.context.scene.objects]);write('contact-wood-inspection.json',v);return v
def check():
 assert read(H/'contact-wood-inspection.json')['pid']==os.getpid() and not bpy.data.filepath and not bpy.data.is_dirty;started=time.monotonic()
 bpy.ops.wm.open_mainfile(filepath=str(T),use_scripts=False,load_ui=False);tree=BVHTree.FromObject(bpy.data.objects['SM_Island02_Continuous69'],bpy.context.evaluated_depsgraph_get())
 parity=runpy.run_path(str(H.with_name('root-contact-v001')/'propose-all.py'))['parity'];signed=runpy.run_path(str(H.with_name('root-contact-v001')/'smooth-fit.py'))['signed'];names=[r['name'] for r in read(H/'manifest.json')['lods']]
 with bpy.data.libraries.load(str(P),link=True) as (src,dst):dst.objects=names
 objs={o.name:o for o in dst.objects};samples={}
 for variant in ('00','01','02'):
  base='SM_Island02_CompactShrubs01_'+variant;cut=min(v.co.z for v in objs[base].data.vertices)+.15
  for lod in range(4):
   mesh=objs[base+('_LOD'+str(lod) if lod else '')].data;mesh.calc_loop_triangles();v=np.array([v.co[:] for v in mesh.vertices]);wood_ids=np.unique(np.array([list(f.vertices) for f in mesh.loop_triangles if f.material_index!=2]).ravel());wood=v[wood_ids];lower=np.unique(wood[wood[:,2]<=cut],axis=0);cross=[]
   for face in mesh.loop_triangles:
    if face.material_index==2:continue
    tri=v[list(face.vertices)]
    if not (tri[:,2].min()<cut<tri[:,2].max()):continue
    pts=[]
    for a,b in ((0,1),(1,2),(2,0)):
     if (tri[a,2]<cut)!=(tri[b,2]<cut):pts.append(tri[a]+(tri[b]-tri[a])*((cut-tri[a,2])/(tri[b,2]-tri[a,2])))
    if len(pts)==2:cross.extend(np.linspace(*pts,max(2,math.ceil(np.linalg.norm(pts[1]-pts[0])/.025)+1)))
   samples[variant,lod]=np.unique(np.concatenate([lower,np.array(cross).reshape(-1,3)]),axis=0)
 rows=[]
 for row in read(H.with_name('ledge-grouping-v001')/'source-manifest.json')['placements']:
  angle=-math.radians(row['yaw_deg']);rot=np.array([[math.cos(angle),-math.sin(angle),0],[math.sin(angle),math.cos(angle),0],[0,0,1]]);x,y,z=row['local_after'];lods=[]
  for lod in range(4):
   points=(samples[row['prototype'][-2:],lod]*np.array(row['scale']))@rot.T+[x,-y,z];d=signed(tree,points);failed=[]
   for j,p in enumerate(points):
    votes=[parity(tree,p,direction) for direction in ((1,.371,.237),(-.263,1,.149),(.191,-.311,1))]
    if sum(votes)<2:failed.append(dict(sample=j,position_m=p.tolist(),votes=votes))
   lods.append(dict(lod=lod,samples=len(points),maximum_signed_m=float(d.max()),outside_votes=failed))
  rows.append(dict(component=row['component'],index=row['index'],local_after=row['local_after'],lods=lods));write('contact-wood-progress.json',dict(processed=len(rows),total=50,elapsed_seconds=time.monotonic()-started))
 failures=[dict(component=r['component'],index=r['index']) for r in rows if any(l['maximum_signed_m']>.005 or l['outside_votes'] for l in r['lods'])]
 v=dict(result='COMPACT_STATIC_FOUNDATIONS_SOLID_PASS' if not failures else 'COMPACT_STATIC_FOUNDATIONS_NEED_REPAIR',pid=os.getpid(),terrain_sha256=sha(T),plant_sha256=sha(P),plants=50,samples=sum(l['samples'] for r in rows for l in r['lods']),maximum_signed_m=max(l['maximum_signed_m'] for r in rows for l in r['lods']),failures=failures,rows=rows,elapsed_seconds=time.monotonic()-started,scope='Four LOD wood-only lower vertices plus dense root rim samples; foliage excluded from root classification; nearest-normal sign and three-direction parity at every sample. Static undeformed geometry only; native shader custom data and live breeze/contact still need review. No source/map changes.')
 write('solid-contact-wood.json',v);return {k:v for k,v in v.items() if k!='rows'}
def close():
 assert sha(P)==read(H/'manifest.json')['blend_sha256'] and sha(T)==read(H/'contact-wood-inspection.json')['terrain_sha256']
 v=dict(result='READ_ONLY_COMPACT_CONTACT_CLOSED',pid=os.getpid(),file=bpy.data.filepath);write('contact-wood-closed.json',v)
 from bl_ext.user_default.mcp import mcp_to_blender_server
 mcp_to_blender_server.stop();return v
