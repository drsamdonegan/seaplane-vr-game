"""Read-only all-LOD shrub foundation check through official Blender MCP."""
from pathlib import Path
import bpy,json,hashlib,math,os,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
H=Path(__file__).parent;P=H.with_name('woodland-review-v001')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def check():
 assert not bpy.data.is_dirty;initial=dict(path=bpy.data.filepath,objects=len(bpy.data.objects));s=read(P/'source-manifest.json');assert sha(s['source'])==s['source_sha256']
 for path,digest in s['dependencies'].items():assert sha(path)==digest
 terrain=P.with_name('shoreline-form-v001')/'DriftwoodCove_ShorelineForm01.blend';plants=P.with_name('small-plants-v001')/'DriftwoodCove_SmallPlants.blend';manifest=read(plants.parent/'manifest.json');bpy.ops.wm.open_mainfile(filepath=str(terrain),use_scripts=False,load_ui=False);bvh=BVHTree.FromObject(bpy.data.objects['SM_Island02_Continuous69'],bpy.context.evaluated_depsgraph_get())
 names=[row['name'] for row in manifest['lods']]
 with bpy.data.libraries.load(str(plants),link=True) as (src,dst):dst.objects=names
 objects={o.name:o for o in dst.objects};roots={}
 for base in sorted({r['prototype'] for r in s['placements']}):
  vertices=np.array([v.co[:] for v in objects[base].data.vertices]);threshold=vertices[:,2].min()+.15
  for lod in range(4):
   name=base+('_LOD'+str(lod) if lod else '');o=objects[name];v=np.unique(np.array([v.co[:] for v in o.data.vertices]),axis=0);r=v[v[:,2]<=threshold];assert len(r)>0;roots[(base,lod)]=r
 rows=[]
 for row in s['placements']:
  x,y,z=row['location_m'];a=math.radians(-row['yaw_deg']);rot=np.array([[math.cos(a),-math.sin(a)],[math.sin(a),math.cos(a)]])
  for lod in range(4):
   root=roots[row['prototype'],lod]*np.asarray(row['scale']);xy=root[:,:2]@rot.T+np.array([x,-y]);deltas=[]
   for point,co in zip(root,xy):
    hit,n,face,d=bvh.ray_cast(Vector((float(co[0]),float(co[1]),140)),Vector((0,0,-1)),155);assert hit is not None;deltas.append(z+point[2]-hit.z)
   rows.append(dict(index=row['index'],lod=lod,samples=len(root),maximum_above_m=max(deltas),minimum_above_m=min(deltas)))
 for path,digest in s['dependencies'].items():assert sha(path)==digest
 failures=[r for r in rows if r['maximum_above_m']>.005];r=dict(result='UNDERSTOREY_ALL_LOD_FOUNDATIONS_PASS' if not failures else 'UNDERSTOREY_FOUNDATIONS_NEED_REPAIR',pid=os.getpid(),initial=initial,source_sha256=s['source_sha256'],placements=420,lods=4,total_unique_vertex_samples=sum(r['samples'] for r in rows),maximum_above_m=max(r['maximum_above_m'] for r in rows),failures=failures,rows=rows,scope='Source lower foundation vertices below terrain height at all four retained LODs. Terrain containment and render WPO/contact still need native review; no player/collision sweep or whole-goal acceptance.',whole_goal_accepted=False);(H/'all-lod-contact.json').write_text(json.dumps(r,indent=2)+'\n');return {k:v for k,v in r.items() if k not in ('rows','failures')}
def close():
 # Only library loading occurred; no accepted file was saved or modified.
 r=dict(result='READ_ONLY_SOURCE_OWNER_CLOSED',pid=os.getpid(),path=bpy.data.filepath);(H/'source-closed.json').write_text(json.dumps(r,indent=2))
 from bl_ext.user_default.mcp import mcp_to_blender_server
 mcp_to_blender_server.stop();return r
