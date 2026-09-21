"""Place existing shrubs into cliff ledge pockets through official Blender MCP."""
from pathlib import Path
import bpy,numpy as np,json,hashlib,math,os,time
from mathutils import Vector
from mathutils.bvhtree import BVHTree
H=Path(__file__).parent;T=H.with_name('shoreline-form-v001')/'DriftwoodCove_ShorelineForm01.blend';P=H.with_name('small-plants-v001')/'DriftwoodCove_SmallPlants.blend';TARGET=H/'LedgeGroups01.blend'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(n,d):(H/n).write_text(json.dumps(d,indent=2)+'\n')
def inspect():
 assert not bpy.data.is_dirty and bpy.data.filepath=='' and not TARGET.exists()
 assert sha(T)=='58f199118b2657fda7029aaf4df910c53a4c612dd41c836ed5db1bf7ab7b74b5';assert sha(P)==read(P.parent/'manifest.json')['blend_sha256']
 r=dict(result='LEDGE_GROUP_SOURCE_INSPECTED',pid=os.getpid(),initial=dict(path=bpy.data.filepath,objects=[o.name for o in bpy.context.scene.objects]),dependencies={str(T):sha(T),str(P):sha(P)},input_sha256=sha(H/'input.json'),config_sha256=sha(H/'config.json'));write('source-inspection.json',r);return r
def author():
 assert read(H/'source-inspection.json')['pid']==os.getpid() and not TARGET.exists();began=time.monotonic();inp=read(H/'input.json');cfg=read(H/'config.json');rows=inp['placements'];anchors=inp['anchors'];deps=read(H/'source-inspection.json')['dependencies']
 for p,d in deps.items():assert sha(p)==d
 bpy.ops.wm.read_homefile(use_empty=True,use_factory_startup=True);scene=bpy.context.scene;scene.name='LedgeGroups01'
 with bpy.data.libraries.load(str(T),link=True) as (src,dst):dst.objects=['SM_Island02_Continuous69']
 terrain=dst.objects[0];scene.collection.objects.link(terrain);bvh=BVHTree.FromObject(terrain,bpy.context.evaluated_depsgraph_get())
 names=[row['name'] for row in read(P.parent/'manifest.json')['lods']]
 with bpy.data.libraries.load(str(P),link=True) as (src,dst):dst.objects=names
 protos={o.name:o for o in dst.objects};roots={};bounds={}
 for name in sorted(set(r['prototype'] for r in rows)):
  v=np.array([v.co[:] for v in protos[name].data.vertices]);threshold=v[:,2].min()+.15;bounds[name]=[v.min(0),v.max(0)];roots[name]=[]
  for lod in range(4):
   obj=protos[name+('_LOD'+str(lod) if lod else '')];v=np.unique(np.array([v.co[:] for v in obj.data.vertices]),axis=0);root=v[v[:,2]<=threshold];assert len(root)>0;roots[name].append(root)
 points=np.array([r['local'] for r in rows]);used=set();selected=[];rejected={};prisms=read(H.with_name('canopy-v026')/'authoring-config.json')['protected_prisms_m']
 def reject(k):rejected[k]=rejected.get(k,0)+1
 def ground(x,y):
  p,n,f,d=bvh.ray_cast(Vector((float(x),-float(y),150)),Vector((0,0,-1)),165);return (float(p.z),float(n.z)) if p is not None else None
 for ai,anchor in enumerate(anchors):
  ax,ay,az=anchor['local_after'];n=np.array([ax,ay-170.]);n/=np.linalg.norm(n);t=np.array([-n[1],n[0]]);count=0
  if az<cfg['minimum_anchor_z_m']:continue
  for oi,(tangent,outward) in enumerate(cfg['offsets_tangent_outward_m']):
   # Vary patch reach by anchor; retain asymmetric open rock between pockets.
   reach=.88+.08*(ai%4);x,y=np.array([ax,ay])+t*(tangent*reach)+n*outward;g=ground(x,y)
   if g is None or g[1]<cfg['minimum_ground_normal_z'] or abs(g[0]-az)>cfg['maximum_anchor_height_difference_m']:reject('slope_or_different_ledge');continue
   available=[i for i in np.argsort(np.linalg.norm(points[:,:2]-[x,y],axis=1)) if int(i) not in used and np.linalg.norm(points[i,:2]-[x,y])<=cfg['maximum_donor_distance_m']]
   if not available:reject('no_nearby_donor');continue
   j=int(available[0]);row=rows[j];near=[i for i in range(len(rows)) if i not in used and i!=j and abs(points[i,2]-g[0])<3]
   if any(np.linalg.norm(points[i,:2]-[x,y])<cfg['minimum_spacing_m'] for i in near) or any(np.linalg.norm(np.array(r['local_after'][:2])-[x,y])<cfg['minimum_spacing_m'] and abs(r['local_after'][2]-g[0])<3 for r in selected):reject('occupied');continue
   angle=math.radians(-row['yaw_deg']);rot=np.array([[math.cos(angle),-math.sin(angle)],[math.sin(angle),math.cos(angle)]]);scale=np.array(row['scale']);samples=[];all_heights=[]
   for lod,root0 in enumerate(roots[row['prototype']]):
    root=root0*scale;xy=root[:,:2]@rot.T+[x,-y];heights=[ground(p[0],-p[1]) for p in xy]
    if any(h is None for h in heights):break
    levels=np.array([h[0] for h in heights]);samples.append((lod,root,levels));all_heights.extend(levels-root[:,2])
   if len(samples)!=4:reject('unsupported_roots');continue
   z=float(min(all_heights)-.045);sink=g[0]-z
   if not 0<=sink<=cfg['maximum_foundation_sink_m']:reject('root_relief');continue
   lo,hi=bounds[row['prototype']];corners=np.array([[xx,yy] for xx in (lo[0],hi[0]) for yy in (lo[1],hi[1])])*scale[:2];corners=corners@rot.T+[x,-y];corners[:,1]*=-1;low=[*corners.min(0),z+lo[2]*scale[2]];high=[*corners.max(0),z+hi[2]*scale[2]]
   if any(all(low[k]<=p['high'][k] and high[k]>=p['low'][k] for k in range(3)) for p in prisms):reject('travel_prism');continue
   rec=dict(row,local_after=[float(x),float(y),z],anchor_index=ai,anchor_component=anchor['component'],anchor_instance=anchor['index'],ground_m=g[0],normal_z=g[1],sink_m=sink,bounds_m=[low,high],lod_foundations=[dict(lod=lod,samples=len(root),maximum_above_m=float(max(z+root[:,2]-levels))) for lod,root,levels in samples]);selected.append(rec);used.add(j);count+=1
   if count==cfg['maximum_per_anchor'] or len(selected)==cfg['maximum_relocations']:break
  if len(selected)==cfg['maximum_relocations']:break
 assert len(selected)>=20,(len(selected),rejected)
 chosen={(r['component'],r['index']):r for r in selected}
 for i,row in enumerate(rows):
  r=chosen.get((row['component'],row['index']),row);x,y,z=r.get('local_after',r['local']);o=bpy.data.objects.new('LedgeGroups01_%03d'%i,protos[row['prototype']].data);scene.collection.objects.link(o);o.location=(x,-y,z);o.rotation_euler.z=-math.radians(row['yaw_deg']);o.scale=row['scale'];o['native_component']=row['component'];o['native_instance_index']=row['index'];o['relocated']=(row['component'],row['index']) in chosen
 bpy.ops.wm.save_as_mainfile(filepath=str(TARGET),compress=True,relative_remap=True);bpy.ops.wm.open_mainfile(filepath=str(TARGET),use_scripts=False,load_ui=False);assert not bpy.data.is_dirty and len(bpy.context.scene.objects)==421
 for i,row in enumerate(rows):
  r=chosen.get((row['component'],row['index']),row);x,y,z=r.get('local_after',r['local']);o=bpy.data.objects['LedgeGroups01_%03d'%i];assert max(abs(a-b) for a,b in zip(o.location,[x,-y,z]))<1e-4;assert max(abs(a-b) for a,b in zip(o.scale,row['scale']))<1e-6
 for p,d in deps.items():assert sha(p)==d
 rec=dict(result='LEDGE_GROUP_SOURCE_SAVED_REOPENED',pid=os.getpid(),source=str(TARGET),source_sha256=sha(TARGET),input_sha256=sha(H/'input.json'),config_sha256=sha(H/'config.json'),dependencies=deps,placements=selected,relocated=len(selected),unchanged=420-len(selected),pockets=len(set(r['anchor_index'] for r in selected)),rejected=rejected,elapsed_seconds=time.monotonic()-began,scope='Existing420smallplant placement derivative; only listed translations change. FourLOD lower vertex samples below terrain heights and bounds avoid protected travel prisms. Not native WPO/footprint containment or gameplay approval.',whole_goal_accepted=False);write('source-manifest.json',rec);return {k:v for k,v in rec.items() if k!='placements'}
def close():
 assert not bpy.data.is_dirty;write('source-closed.json',dict(pid=os.getpid(),file=bpy.data.filepath,clean=True))
 from bl_ext.user_default.mcp import mcp_to_blender_server
 mcp_to_blender_server.stop();return dict(result='LEDGE_GROUP_SOURCE_CLOSED',pid=os.getpid())
