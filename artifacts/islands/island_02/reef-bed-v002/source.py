"""Official Blender MCP source inspection and bounded seabed authoring."""
from pathlib import Path
import bpy,json,hashlib,os,numpy as np,runpy,gzip,math
from mathutils import Vector,Matrix,Quaternion
from mathutils.bvhtree import BVHTree
H=Path(__file__).parent;R=H.parents[3]
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(n,r):(H/n).write_text(json.dumps(r,indent=2)+'\n')
def inspect():
 assert not bpy.data.is_dirty and not (H/'source-inspection.json').exists();path=R/'artifacts/environment/shore-rocks-v1/SM_ShoreLedge_01.blend';before=sha(path);bpy.ops.wm.open_mainfile(filepath=str(path),use_scripts=False,load_ui=False);meshes=[]
 for o in bpy.context.scene.objects:
  if o.type!='MESH':continue
  m=o.data;m.calc_loop_triangles();v=np.array([x.co[:] for x in m.vertices]);meshes.append(dict(object=o.name,mesh=m.name,vertices=len(v),triangles=len(m.loop_triangles),bounds=[v.min(0).tolist(),v.max(0).tolist()],matrix=[list(r) for r in o.matrix_world],materials=[x.name if x else None for x in m.materials],uv=[x.name for x in m.uv_layers],modifiers=[x.name for x in o.modifiers]))
 r=dict(result='FRACTURED_LEDGE_SOURCE_INSPECTED',pid=os.getpid(),source=str(path),sha256=before,meshes=meshes,images=[dict(name=x.name,file=x.filepath,packed=bool(x.packed_file),size=list(x.size)) for x in bpy.data.images],clean=not bpy.data.is_dirty);write('source-inspection.json',r);return r
def close():
 assert not bpy.data.is_dirty;r=dict(result='FRACTURED_BED_SOURCE_CLOSED',pid=os.getpid(),source=bpy.data.filepath);write('source-closed.json',r);from bl_ext.user_default.mcp import mcp_to_blender_server;mcp_to_blender_server.stop();return r

def review(neutral=False):
 info=json.loads((H/'source-inspection.json').read_text());path=Path(info['source']);name='source-clay.png' if neutral else 'source-preview.png';assert Path(bpy.data.filepath)==path and sha(path)==info['sha256'] and not bpy.data.is_dirty;assert not(H/name).exists()
 try:
  scene=bpy.context.scene
  for o in scene.objects:o.hide_render=o.name!='SM_ShoreLedge_01'
  scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=24;scene.cycles.use_denoising=True;scene.render.threads_mode='FIXED';scene.render.threads=12;scene.render.resolution_x=1280;scene.render.resolution_y=900;scene.render.resolution_percentage=100;scene.render.image_settings.file_format='PNG';scene.view_settings.view_transform='AgX';scene.world=bpy.data.worlds.new('Bedrock review sky');scene.world.use_nodes=True;bg=scene.world.node_tree.nodes.get('Background');bg.inputs['Color'].default_value=(.55,.7,1,1);bg.inputs['Strength'].default_value=.5
  light=bpy.data.lights.new('Bedrock review sun','SUN');light.energy=3;light.angle=math.radians(3);sun=bpy.data.objects.new(light.name,light);scene.collection.objects.link(sun);sun.rotation_euler=(.4,-.5,-.5);cam=bpy.data.cameras.new('Bedrock review camera');o=bpy.data.objects.new(cam.name,cam);scene.collection.objects.link(o);scene.camera=o;o.location=(3,-4,4);o.rotation_euler=(Vector((0,0,.3))-o.location).to_track_quat('-Z','Y').to_euler();cam.lens=48;scene.render.filepath=str(H/name)
  if neutral:
   scene.view_settings.exposure=0;scene.view_settings.gamma=1;scene.view_settings.look='None';scene.render.film_transparent=False;mat=bpy.data.materials.new('Neutral review clay');mat.diffuse_color=(.4,.4,.4,1);mat.use_nodes=True;bs=mat.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(.4,.4,.4,1);bs.inputs['Roughness'].default_value=.8;scene.view_layers[0].material_override=mat
  bpy.ops.render.render(write_still=True)
 finally:bpy.ops.wm.open_mainfile(filepath=str(path),use_scripts=False,load_ui=False)
 assert sha(path)==info['sha256'] and not bpy.data.is_dirty;r=dict(result='FRACTURED_LEDGE_SOURCE_RENDERED',image=str(H/name),neutral=neutral,source_unchanged=True,native_acceptance=False);write('source-clay-review.json' if neutral else 'source-review.json',r);return r
def review_neutral():return review(True)

def author():
 info=json.loads((H/'source-inspection.json').read_text());scan=Path(info['source']);base=json.loads((H/'baseline.json').read_text())['saved'];cfg=json.loads((H/'recipe.json').read_text());parent=Path(base['source_file']);target=H/cfg['source'];assert not target.exists() and not(H/'placements.json').exists();assert not bpy.data.is_dirty and sha(scan)==info['sha256'] and sha(parent)==base['source_sha256']
 bpy.ops.wm.open_mainfile(filepath=str(parent),use_scripts=False,load_ui=False);protect=runpy.run_path(str(H.with_name('reef-bed-v001')/'author.py'))['protected'];before=protect();assert len(before)==8509;(H/'source-protected.json.gz').write_bytes(gzip.compress(json.dumps(before).encode(),mtime=0))
 with bpy.data.libraries.load(str(scan),link=False) as (a,b):b.meshes=[r['mesh'] for r in info['meshes']]
 meshes={m.name:m for m in b.meshes};assert len(meshes)==4;boundary=[];allverts=[];counts=[]
 for lod,name in enumerate([cfg['prototype']]+[cfg['prototype']+'_LOD'+str(i) for i in range(1,4)]):
  m=meshes[name];m.calc_loop_triangles();v=np.array([p.co[:] for p in m.vertices]);edges={}
  for p in m.polygons:
   for e in p.edge_keys:edges[e]=edges.get(e,0)+1
  ids=sorted(set(i for e,n in edges.items() if n==1 for i in e));assert ids;boundary.extend([Vector(v[i]) for i in ids]);allverts.extend([Vector(x) for x in v]);tri=np.array([p.vertices[:] for p in m.loop_triangles]);loops=np.array([p.loops[:] for p in m.loop_triangles]);normal=np.array([n.vector[:] for n in m.corner_normals]);uv=np.array([x.uv[:] for x in m.uv_layers.active.data]);np.savez_compressed(H/('ledge-lod'+str(lod)+'-expected.npz'),vertices_cm=v*np.array([100,-100,100]),triangles=tri,corner_normals=normal[loops]*np.array([1,-1,1]),corner_uv=uv[loops]);counts.append(dict(lod=lod,mesh=name,vertices=len(v),triangles=len(tri),boundary_vertices=len(ids),expected_sha256=sha(H/('ledge-lod'+str(lod)+'-expected.npz'))))
 terrain=bpy.data.objects['SM_Island02_Continuous69'];bv=BVHTree.FromObject(terrain,bpy.context.evaluated_depsgraph_get());rng=np.random.default_rng(cfg['seed']);coll=bpy.data.collections.new('Island02 fractured submerged bedrock');bpy.context.scene.collection.children.link(coll);rows=[];rejections=[];mirror=Matrix(((1,0,0),(0,-1,0),(0,0,1)))
 def sample(x,y):
  hit,n,i,d=bv.ray_cast(Vector((x,y,.05)),Vector((0,0,-1)),15)
  assert hit is not None and terrain.data.polygons[i].material_index in (1,3),'Pilot footprint must lie on submerged sand';return hit,n
 for cluster,(cx,cy) in enumerate(cfg['centres']):
  angle=cfg['yaw_radians'][cluster];cs,sn=math.cos(angle),math.sin(angle)
  for k,(dx,dy) in enumerate(cfg['offsets']):
   x=cx+cs*dx-sn*dy;y=cy+sn*dx+cs*dy;hit,n=sample(x,-y);scale=float(rng.uniform(*cfg['scale_range']));yaw=angle+float(rng.uniform(-.45,.45))+(math.pi if k%3==1 else 0);q=Vector((0,0,1)).rotation_difference(n)@Quaternion((0,0,1),-yaw)
   if n.z<cfg['minimum_normal_z'] or not cfg['depth_bounds_m'][0]<-hit.z<cfg['depth_bounds_m'][1]:rejections.append(dict(cluster=cluster,index=k,reason='depth/slope'));continue
   edgepoints=[hit+q@(v*scale) for v in boundary];burial=min(sample(v.x,v.y)[0].z-v.z+cfg['maximum_edge_height_m'] for v in edgepoints);location=hit+Vector((0,0,burial));points=[location+q@(v*scale) for v in allverts];heights=[p.z-sample(p.x,p.y)[0].z for p in points];maxedge=max(p.z+burial-sample(p.x,p.y)[0].z for p in edgepoints);route=min(abs(p.x)-cfg['route_half_width_m'] for p in points);turn=min((p.x/cfg['turn_radii'][0])**2+((-p.y-cfg['turn_centre'][1])/cfg['turn_radii'][1])**2 for p in points)
   if max(heights)>cfg['maximum_exposure_m'] or max(heights)<.3 or max(p.z for p in points)>-cfg['minimum_submergence_m'] or route<=0 or turn<1:rejections.append(dict(cluster=cluster,index=k,reason='actual geometry guard',exposure=max(heights),turn=turn));continue
   assert maxedge<=cfg['maximum_edge_height_m']+1e-5;o=bpy.data.objects.new('Island02_ReefBed_02_'+str(len(rows)).zfill(3),meshes[cfg['prototype']]);coll.objects.link(o);o.location=location;o.rotation_mode='QUATERNION';o.rotation_quaternion=q;o.scale=(scale,)*3;nq=(mirror@q.to_matrix()@mirror).to_quaternion();rows.append(dict(name=o.name,cluster=cluster,variant='ledge',position_m=[location.x,-location.y,location.z],quaternion_xyzw=[nq.x,nq.y,nq.z,nq.w],scale=[scale]*3,highest_vertex_m=max(p.z for p in points),surface_range_m=[min(heights),max(heights)],maximum_boundary_height_m=maxedge,route_margin_m=route,turn_equation_min=turn))
 assert 12<=len(rows)<=21,len(rows);bpy.context.view_layer.update()
 for row in rows:row['matrix']=[list(r) for r in bpy.data.objects[row['name']].matrix_world]
 assert protect()==before;write('placements.json',dict(rows=rows,rejections=rejections,config=cfg));write('mesh-source.json',dict(source=str(scan),sha256=info['sha256'],lods=counts,native_mesh=cfg['mesh'],mesh_geometry_modified=False,license='CC0-1.0',provenance=str(R/'artifacts/environment/polyhaven-source/coast_rocks_05/provenance.json')))
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True,check_existing=False);bpy.ops.wm.open_mainfile(filepath=str(target),use_scripts=False,load_ui=False);assert protect()==before and not bpy.data.is_dirty
 for row in rows:assert [list(r) for r in bpy.data.objects[row['name']].matrix_world]==row['matrix']
 r=dict(result='FRACTURED_BED_SOURCE_SAVED_REOPENED',pid=os.getpid(),source=str(target),sha256=sha(target),parent_sha256=base['source_sha256'],objects=len(bpy.context.scene.objects),protected_objects_exact=len(before),old_reef_stones_exact=599,new_ledge_instances=len(rows),vertices_checked=len(rows)*len(allverts),all_four_lod_boundaries_buried=True,minimum_route_margin_m=min(r['route_margin_m'] for r in rows),minimum_turn_equation=min(r['turn_equation_min'] for r in rows),highest_vertex_m=max(r['highest_vertex_m'] for r in rows),maximum_exposure_m=max(r['surface_range_m'][1] for r in rows),placements_sha256=sha(H/'placements.json'),source_cycles_total=2,native_cycles_total_before=1,native_visual_acceptance=False,clean=True);write('source-manifest.json',r);return r

def reset_failed():
 base=json.loads((H/'baseline.json').read_text())['saved'];before=json.loads(gzip.decompress((H/'source-protected.json.gz').read_bytes()));allrows=runpy.run_path(str(H.with_name('reef-bed-v001')/'author.py'))['protected']();ours={k:v for k,v in allrows.items() if k.startswith('Island02_ReefBed02_')};assert {k:v for k,v in allrows.items() if k not in ours}==before and len(before)==8509 and 0<len(ours)<=21;assert Path(bpy.data.filepath)==Path(base['source_file']) and sha(base['source_file'])==base['source_sha256'];write('failed-partial-scene.json',dict(reason='Third anchor reached cliff-foot slope outside the submerged-sand footprint. No source save; original8509objects exact. Shift third pilot to surveyed flat floor before retry; guards unchanged.',objects=ours))
 bpy.ops.wm.open_mainfile(filepath=base['source_file'],use_scripts=False,load_ui=False);assert not bpy.data.is_dirty;r=dict(result='SOURCE_PARTIAL_RESTORED',objects=len(bpy.context.scene.objects),source_sha256=sha(base['source_file']));write('source-recovery.json',r);return r
def author_retry():return author()
