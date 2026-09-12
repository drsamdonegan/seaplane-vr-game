"""Blender MCP: paired source views, shared joins and actual tree-root contacts."""
from pathlib import Path
import bpy,bmesh,numpy as np,json,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
ROOT=Path(__file__).resolve().parents[2]

def main(revision=62, geometry_normals=False, review_suffix=''):
 folder=ROOT/f'artifacts/environment/continuation/cliff-mass-v{revision}'
 assert Path(bpy.data.filepath).resolve()==(folder/'CliffMass.blend').resolve() and not bpy.data.is_dirty
 out=ROOT/f'gates/environment-art-next/cliff{revision}-source-review{ "-geometry-normals" if geometry_normals else ""}{review_suffix}';assert not out.exists();out.mkdir()
 rows=json.loads((folder/'manifest.json').read_text())['meshes'];arrays=np.load(folder/'shape-comparison.npz');trees={};boundaries={};mapped_trees={};mapped_faces={}
 if geometry_normals:
  for row in rows:
   mesh=bpy.data.objects[row['candidate']].data
   if mesh.attributes.get('custom_normal'):mesh.attributes.remove(mesh.attributes['custom_normal'])
   mesh.update()
 for row in rows:
  m=bpy.data.objects[row['candidate']].data
  mapped_faces[row['candidate']]=np.array([f.vertices[:] for f in m.polygons])
  mapped_trees[row['candidate']]=BVHTree.FromPolygons(arrays[row['candidate']+'_before'].tolist(),mapped_faces[row['candidate']].tolist(),all_triangles=True)
  for phase in ['previous','candidate']:
   m=bpy.data.objects[row[phase]].data;trees[row[phase]]=BVHTree.FromPolygons([v.co[:] for v in m.vertices],[f.vertices[:] for f in m.polygons],all_triangles=True)
  bm=bmesh.new();bm.from_mesh(bpy.data.objects[row['candidate']].data);bm.verts.ensure_lookup_table();bm.verts.index_update();boundaries[row['candidate']]=sorted({v.index for e in bm.edges if e.is_boundary for v in e.verts});bm.free()
 joins=[]
 for row in rows:
  before,after=[arrays[row['candidate']+'_'+phase] for phase in ['before','after']]
  for other in rows:
   if row==other:continue
   samples=[]
   for i in boundaries[row['candidate']]:
    if np.linalg.norm(after[i]-before[i])<1e-6:continue
    _,_,_,old=trees[other['previous']].find_nearest(Vector(before[i]))
    if old>.001:continue
    _,_,_,new=trees[other['candidate']].find_nearest(Vector(after[i]));samples.append(dict(vertex=i,before_m=old,after_m=new))
   joins.append(dict(source=row['candidate'],target=other['candidate'],count=len(samples),max_after_m=max([s['after_m'] for s in samples],default=0),samples=samples))
 roots=json.loads((ROOT/'gates/environment-art-next/cliff62-tree-roots.json').read_text())['roots'];contacts=[]
 for root in roots:
  x,y,z=root['source_point'];surfaces={}
  proposed=np.array([x,y,z]);mapped_surface=None
  if revision>=63:
   hits=[]
   for row in rows:
    point,normal,face,dist=mapped_trees[row['candidate']].ray_cast(Vector((x,y,100)),Vector((0,0,-1)),130)
    if point is not None:hits.append((point.z,row['candidate'],face,np.array(point)))
   if hits:
    _,name,face,point=max(hits,key=lambda hit:hit[0]);ids=mapped_faces[name][face]
    before=arrays[name+'_before'][ids];after=arrays[name+'_after'][ids]
    ab,ac=before[1]-before[0],before[2]-before[0]
    uv=np.linalg.lstsq(np.stack([ab,ac],axis=1),point-before[0],rcond=None)[0]
    weights=np.array([1-uv.sum(),uv[0],uv[1]])
    mapped_surface=weights@after;proposed[1]+=mapped_surface[1]-point[1]
  for phase in ['previous','candidate']:
   hits=[]
   px,py=(proposed[:2] if phase=='candidate' else [x,y])
   for row in rows:
    point,normal,face,dist=trees[row[phase]].ray_cast(Vector((px,py,100)),Vector((0,0,-1)),130)
    if point is not None:hits.append([point.z,row[phase]])
   surfaces[phase]=max(hits) if hits else None
  placement_note='Barycentric transport of supporting surface; original root depth preserved.'
  if revision>=64 and all(surfaces.values()) and abs(surfaces['candidate'][0]-surfaces['previous'][0])>.02:
   choices=[]
   for radius in np.arange(0,4.01,.25):
    for angle in np.arange(0,2*math.pi,.3926990817):
     point=proposed.copy();point[:2]+=radius*np.array([math.cos(angle),math.sin(angle)]);hits=[]
     for row in rows:
      hit,_,_,_=trees[row['candidate']].ray_cast(Vector((point[0],point[1],100)),Vector((0,0,-1)),130)
      if hit is not None:hits.append([hit.z,row['candidate']])
     if not hits:continue
     surface=max(hits);difference=surface[0]-surfaces['previous'][0]
     if abs(difference)<=.1:choices.append((radius+20*abs(difference),point,surface))
   if choices:
    _,proposed,surfaces['candidate']=min(choices,key=lambda c:c[0])
    placement_note='Nearby roof contact selected after mapped root lay beneath an overhang; original root burial preserved.'
   else:
    placement_note='No same-height exposed roof within four source metres. Raise this single root onto the actual upper roof, preserving original root burial; inspect canopy in native preview.'
   proposed[2]+=surfaces['candidate'][0]-surfaces['previous'][0]
  contacts.append(dict(**root,surfaces=surfaces,height_change_m=surfaces['candidate'][0]-surfaces['previous'][0] if all(surfaces.values()) else None,candidate_source_point=proposed.tolist(),native_displacement_cm=[float((proposed[0]-x)*70),float(-(proposed[1]-y)*70),float((proposed[2]-z)*100)],mapped_surface_point=mapped_surface.tolist() if mapped_surface is not None else None,placement_note=placement_note))
 report=dict(joins=joins,tree_contacts=contacts,scope='Source surface proximity and visible production tree origins. Not native contact or visual acceptance.')
 (out/'support-inspection.json').write_text(json.dumps(report,indent=2)+'\n')
 scene=bpy.context.scene
 for obj in scene.objects:obj.hide_render=True
 clay=bpy.data.materials.new('LeftCliffReviewClay');clay.use_nodes=True;clay.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.5,.46,.39,1);clay.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.85;scene.view_layers[0].material_override=clay
 for row in rows:
  for phase in ['previous','candidate']:
   obj=bpy.data.objects[row[phase]];obj.scale=(.7,.7,1);obj.location=(0,57,0)
 bpy.ops.mesh.primitive_plane_add(size=1500,location=(0,0,0));bpy.context.object.hide_render=False
 camera=bpy.data.objects.new('LeftCliffReviewCamera',bpy.data.cameras.new('LeftCliffReviewCamera'));scene.collection.objects.link(camera);scene.camera=camera;camera.data.sensor_fit='HORIZONTAL';camera.data.angle=math.pi/2;camera.data.clip_end=1500
 sun=bpy.data.objects.new('LeftCliffReviewSun',bpy.data.lights.new('LeftCliffReviewSun','SUN'));scene.collection.objects.link(sun);sun.data.energy=3;sun.rotation_euler=(.6,-.5,-.7)
 scene.world=bpy.data.worlds.new('LeftCliffReviewWorld');scene.world.use_nodes=True;scene.world.node_tree.nodes['Background'].inputs['Strength'].default_value=.55
 scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=12;scene.render.threads_mode='FIXED';scene.render.threads=10
 scene.render.resolution_x=1600;scene.render.resolution_y=619;scene.render.resolution_percentage=100;scene.render.image_settings.file_format='PNG';scene.view_settings.view_transform='AgX'
 views=json.loads((ROOT/'gates/environment-art-next/cliff62-views.json').read_text())['views']
 for view in views:
  if geometry_normals and view['name']!='left-front':continue
  transform=view['arguments']['captureTransform'];p=transform['location'];r=transform['rotation'];a,b=math.radians(r['pitch']),math.radians(r['yaw']);camera.location=(p['x']/100,-p['y']/100,p['z']/100);camera.rotation_euler=Vector((math.cos(a)*math.cos(b),-math.cos(a)*math.sin(b),math.sin(a))).to_track_quat('-Z','Y').to_euler()
  for phase in ['previous','candidate']:
   if geometry_normals and phase=='previous':continue
   for row in rows:
    for key in ['previous','candidate']:bpy.data.objects[row[key]].hide_render=key!=phase
   scene.render.filepath=str(out/(phase+'-'+view['name']+'.png'));bpy.ops.render.render(write_still=True)
 result=dict(result='SOURCE_REVIEWED',joins=[{k:v for k,v in j.items() if k!='samples'} for j in joins],trees=len(contacts),trees_changed=sum(abs(r['height_change_m'] or 0)>.02 for r in contacts),max_tree_change_m=max(abs(r['height_change_m'] or 0) for r in contacts),views=1 if geometry_normals else 8,geometry_normals=geometry_normals)
 (out/'result.json').write_text(json.dumps(result,indent=2)+'\n');bpy.ops.wm.open_mainfile(filepath=str(folder/'CliffMass.blend'),use_scripts=False,load_ui=False);return result
