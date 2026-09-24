"""Linked understorey placement derivative, authored only through Blender MCP."""
from pathlib import Path
import bpy,numpy as np,json,hashlib,math,os
from mathutils import Vector
from mathutils.bvhtree import BVHTree
H=Path(__file__).parent;T=H.with_name('shoreline-form-v001')/'DriftwoodCove_ShorelineForm01.blend';P=H.with_name('small-plants-v001')/'DriftwoodCove_SmallPlants.blend'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(n,d):(H/n).write_text(json.dumps(d,indent=2)+'\n')
def inspect():
 initial=dict(path=bpy.data.filepath,dirty=bpy.data.is_dirty,objects=len(bpy.data.objects));assert not bpy.data.is_dirty
 assert sha(T)=='58f199118b2657fda7029aaf4df910c53a4c612dd41c836ed5db1bf7ab7b74b5';assert sha(P)==read(P.parent/'manifest.json')['blend_sha256']
 bpy.ops.wm.open_mainfile(filepath=str(T),use_scripts=False,load_ui=False);o=bpy.data.objects['SM_Island02_Continuous69'];bvh=BVHTree.FromObject(o,bpy.context.evaluated_depsgraph_get());protos={}
 with bpy.data.libraries.load(str(P),link=True) as (src,dst):dst.objects=['SM_Island02_SmallPlant_%02d'%i for i in range(3)]
 for o in dst.objects:
  assert o is not None;verts=np.asarray([v.co[:] for v in o.data.vertices]);low=verts[:,2].min();roots=verts[verts[:,2]<low+.15];assert len(roots)>0;protos[o.name]=dict(obj=o,verts=verts,roots=roots)
 existing=[]
 for g in read(H/'groups.json'):
  if not g['label'].startswith('Island02_Canopy_'):continue
  for t in g['poses']:
   wx,wy,wz=t['location_cm'];existing.append([(.8*(wx-234000)-.6*(wy-312000))/100,(.6*(wx-234000)+.8*(wy-312000))/100,wz/100,0 if 'small_tree' in g['label'] else 1])
 bpy._aaa91=dict(bvh=bvh,protos=protos,existing=np.asarray(existing),dependencies={str(T):sha(T),str(P):sha(P)})
 r=dict(result='WOODLAND_SOURCE_INSPECTED',pid=os.getpid(),initial=initial,terrain=str(T),prototypes={n:dict(vertices=len(p['verts']),root_vertices=len(p['roots']),min=p['verts'].min(0).tolist(),max=p['verts'].max(0).tolist()) for n,p in protos.items()},plants=len(existing),dependencies=bpy._aaa91['dependencies']);write('source-inspection.json',r);return r
def author():
 s=bpy._aaa91;c=read(H/'config.json');target=H/'DriftwoodCove_Understorey01.blend';assert not target.exists();bvh=s['bvh'];old=s['existing'];trees=old[old[:,3]==1,:2];small=old[old[:,3]==0,:2];selected=[];reject={};prisms=read(H.with_name('canopy-v026')/'authoring-config.json')['protected_prisms_m']
 def drop(k):reject[k]=reject.get(k,0)+1
 def ground(x,y):
  hit,n,face,d=bvh.ray_cast(Vector((float(x),-float(y),140)),Vector((0,0,-1)),155)
  return (float(hit.z),float(n.z)) if hit is not None else None
 groups={g['mesh'].split('.')[-1]:g for g in read(H/'groups.json') if 'small_tree' in g['label']}
 for i in range(c['candidates']):
  q=i+c['seed'];x=-155+310*((q*.7548776662466927)%1);y=-10+336*((q*.5698402909980532)%1);h=ground(x,y)
  if not h or h[0]<c['minimum_height'] or h[1]<c['minimum_normal_z']:drop('height_or_slope');continue
  # Broad patches with open rocky channels, not a uniformly spaced hedge.
  patch=math.sin(x*.087+math.sin(y*.043))*math.cos(y*.093-x*.021)
  if patch<-.08:drop('open_rock_patch');continue
  near=float(np.linalg.norm(trees-[x,y],axis=1).min())
  if not c['minimum_existing_tree_distance']<near<c['maximum_existing_tree_distance'] or float(np.linalg.norm(small-[x,y],axis=1).min())<c['minimum_existing_small_distance']:drop('existing_plant');continue
  if any(math.hypot(x-a['location_m'][0],y-a['location_m'][1])<c['minimum_new_distance'] for a in selected):drop('new_spacing');continue
  name='SM_Island02_SmallPlant_%02d'%(i%3);proto=s['protos'][name];lo=proto['verts'].min(0);hi=proto['verts'].max(0);height=c['height_m'][0]+(c['height_m'][1]-c['height_m'][0])*((q*.381966)%1);width=c['width_scale'][0]+(c['width_scale'][1]-c['width_scale'][0])*((q*.618034)%1);scale=np.array([width,width,height/(hi[2]-lo[2])]);yaw=(q*137.507764)%360;ang=math.radians(-yaw);rot=np.array([[math.cos(ang),-math.sin(ang)],[math.sin(ang),math.cos(ang)]])
  roots=proto['roots']*scale;rootxy=roots[:,:2]@rot.T+np.array([x,-y]);hits=[ground(rx,-ry) for rx,ry in rootxy]
  if any(v is None for v in hits):drop('root_unsupported');continue
  z=min(v[0]-root[2] for v,root in zip(hits,roots))-.06;sink=h[0]-z
  if sink>c['maximum_sink_m'] or sink<0:drop('root_relief');continue
  corners=np.array([[xx,yy] for xx in (lo[0],hi[0]) for yy in (lo[1],hi[1])])*scale[:2];corners=corners@rot.T+np.array([x,-y]);corners[:,1]*=-1;low=[*corners.min(0),z+lo[2]*scale[2]];high=[*corners.max(0),z+hi[2]*scale[2]]
  if any(all(low[k]<=p['high'][k] and high[k]>=p['low'][k] for k in range(3)) for p in prisms):drop('travel_prism');continue
  g=groups[name];selected.append(dict(index=len(selected),candidate=i,component=g['component'],mesh=g['mesh'],prototype=name,location_m=[x,y,z],yaw_deg=yaw,scale=scale.tolist(),ground_m=h[0],normal_z=h[1],root_samples=len(roots),root_max_above_m=max(z+root[2]-hit[0] for root,hit in zip(roots,hits)),sink_m=sink,bounds_m=[low,high]))
  if len(selected)>=c['maximum_additions']:break
 assert len(selected)>100,len(selected)
 bpy.ops.wm.read_homefile(use_empty=True,use_factory_startup=True);scene=bpy.context.scene;scene.name='Understorey01'
 with bpy.data.libraries.load(str(T),link=True) as (src,dst):dst.objects=['SM_Island02_Continuous69']
 scene.collection.objects.link(dst.objects[0])
 with bpy.data.libraries.load(str(P),link=True) as (src,dst):dst.objects=['SM_Island02_SmallPlant_%02d'%i for i in range(3)]
 prototypes={o.name:o for o in dst.objects}
 for row in selected:
  obj=bpy.data.objects.new('Understorey01_%04d'%row['index'],prototypes[row['prototype']].data);scene.collection.objects.link(obj);x,y,z=row['location_m'];obj.location=(x,-y,z);obj.rotation_euler.z=math.radians(-row['yaw_deg']);obj.scale=row['scale'];obj['native_component']=row['component'];obj['placement_id']=row['index']
 for oldscene in list(bpy.data.scenes):
  if oldscene!=scene:bpy.data.scenes.remove(oldscene)
 bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True,relative_remap=True);bpy.ops.wm.open_mainfile(filepath=str(target),use_scripts=False,load_ui=False)
 for row in selected:
  o=bpy.data.objects['Understorey01_%04d'%row['index']];assert max(abs(o.location[k]-[row['location_m'][0],-row['location_m'][1],row['location_m'][2]][k]) for k in range(3))<.0001;assert max(abs(o.scale[k]-row['scale'][k]) for k in range(3))<.00001
 for path,digest in s['dependencies'].items():assert sha(path)==digest
 assert not bpy.data.is_dirty;r=dict(result='UNDERSTOREY_SOURCE_SAVED_REOPENED',pid=os.getpid(),source=str(target),source_sha256=sha(target),config_sha256=sha(H/'config.json'),dependencies=s['dependencies'],placements=selected,added=len(selected),existing=1337,rejected=reject,root_samples=sum(row['root_samples'] for row in selected),geometry_unchanged=True,native_accepted=False,whole_goal_accepted=False);write('source-manifest.json',r);return {k:v for k,v in r.items() if k!='placements'}
def close():
 assert not bpy.data.is_dirty;r=dict(result='UNDERSTOREY_SOURCE_CLOSED',pid=os.getpid(),source=bpy.data.filepath);write('source-closed.json',r)
 from bl_ext.user_default.mcp import mcp_to_blender_server
 mcp_to_blender_server.stop();return r
