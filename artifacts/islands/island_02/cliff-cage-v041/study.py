"""Temporary paired source clay study. No save, export, or topology acceptance."""
from pathlib import Path
import bpy,bmesh,numpy as np,json,hashlib,runpy,math,os
from mathutils import Vector
H=Path(__file__).parent;R=Path('C:/Users/User/Desktop/seaplane-vr-game')
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(p,x):p.write_text(json.dumps(x,indent=2)+'\n')
def run(variant):
 assert variant in ('before2','weathered2');q=json.loads((H/'config.json').read_text());source=R/q['immediate_parent_source'];assert not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==source.resolve() and sha(source)==q['immediate_parent_sha256']
 assert not (H/('study-'+variant+'.json')).exists();changes=[];images=[]
 try:
  if variant!='before2':
   field=runpy.run_path(str(H/'surface-field.py'))['field']
   for sector in ('04','05'):
    name='SM_Island02_Sector_'+sector;o=bpy.data.objects[name];o.data=o.data.copy();mesh=o.data
    d=np.load(source.parent/(name+'.npz'));original=int(d['original_vertex_count']);inner=np.zeros(original,bool);inner[np.arange(33640).reshape(145,232)[:,3:132].ravel()]=True
    parents=np.all(inner[d['before_triangles']],axis=1);closure=runpy.run_path(str(H.with_name('cliff-cage-v039')/'shared-closure.py'));caps=closure['masks'](name,d['before_triangles']);parents[caps[0]|caps[1]]=False;wall=parents[d['parent_faces']];capcount=int(d['common_cap_face_count']);wall[-capcount:]=False
    bm=bmesh.new();bm.from_mesh(mesh);bm.faces.ensure_lookup_table();permit=bm.faces.layers.int.new('study_inner_wall')
    for i,f in enumerate(bm.faces):f[permit]=int(wall[i])
    # Internal coincident closing faces are hidden for the temporary union view.
    # A saved candidate must rebuild and qualify closed individual sector caps.
    bmesh.ops.delete(bm,geom=list(bm.faces)[-capcount:],context='FACES_ONLY')
    counts=[]
    for iteration in range(5):
     faces=[f for f in bm.faces if f[permit] and any(166 < -v.co.y < 219 and 3 < v.co.z < 42 for v in f.verts)]
     edges={ed for f in faces for ed in f.edges if ed.calc_length()>.22};counts.append(len(edges))
     if not edges:break
     bmesh.ops.subdivide_edges(bm,edges=list(edges),cuts=1,use_grid_fill=True);bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>3])
    bm.verts.index_update();allowed=np.zeros(len(bm.verts),bool)
    for f in bm.faces:
     if f[permit]:allowed[[v.index for v in f.verts]]=True
    bm.to_mesh(mesh);bm.free();mesh.update()
    v=np.empty(len(mesh.vertices)*3,np.float32);mesh.vertices.foreach_get('co',v);v=v.reshape(-1,3).astype(float);delta=field(q,v,'weathered');delta[~allowed]=0;assert abs(delta).max()<4,(name,float(abs(delta).max()));v[:,0]+=delta;mesh.vertices.foreach_set('co',v.astype(np.float32).ravel());mesh.normals_split_custom_set([(0,0,0)]*len(mesh.loops));mesh.update()
    changes.append(dict(name=name,vertices=len(v),faces=len(mesh.polygons),maximum_displacement_m=float(abs(delta).max()),moved_vertices=int(np.count_nonzero(delta)),refinement_edges_per_round=counts,temporary_internal_cap_faces_hidden=capcount,temporary_union_not_closed_sector_assets=True))
  scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=24;scene.cycles.use_denoising=True;scene.render.threads_mode='FIXED';scene.render.threads=8;scene.render.resolution_x=1120;scene.render.resolution_y=788;scene.render.resolution_percentage=100;scene.view_settings.view_transform='AgX'
  for o in bpy.data.objects:
   if o.name.startswith('Island02_Tree_'):o.hide_render=True
  mat=bpy.data.materials.new('StrataStudyClay');mat.use_nodes=True;bs=mat.node_tree.nodes['Principled BSDF'];bs.inputs['Base Color'].default_value=(.42,.40,.36,1);bs.inputs['Roughness'].default_value=.9;bpy.context.view_layer.material_override=mat
  world=bpy.data.worlds.new('StrataStudyWorld');world.use_nodes=True;world.node_tree.nodes['Background'].inputs['Color'].default_value=(.45,.5,.6,1);world.node_tree.nodes['Background'].inputs['Strength'].default_value=.5;scene.world=world
  light=bpy.data.lights.new('StrataStudySun','SUN');light.energy=3;light.angle=math.radians(3);sun=bpy.data.objects.new(light.name,light);scene.collection.objects.link(sun);sun.rotation_euler=Vector((35,-55,-85)).to_track_quat('-Z','Y').to_euler()
  data=bpy.data.cameras.new('StrataStudyCamera');camera=bpy.data.objects.new(data.name,data);scene.collection.objects.link(camera);scene.camera=camera;data.lens=40;data.clip_end=3000
  for view,pos,aim,lens in [('detail',(30,-174,10),(55,-189,21),40),('context',(0,-160,9),(49,-194,19),40),('lagoon',(0,-113,3.2),(0,-232,27),24)]:
   target=H/('study-'+variant+'-'+view+'.png');assert not target.exists();data.lens=lens;camera.location=pos;camera.rotation_euler=(Vector(aim)-camera.location).to_track_quat('-Z','Y').to_euler();scene.render.filepath=str(target);bpy.ops.render.render(write_still=True);images.append(dict(view=view,path=str(target),sha256=sha(target),position=pos,target=aim,lens_mm=lens))
 finally:bpy.ops.wm.open_mainfile(filepath=str(source),use_scripts=False,load_ui=False)
 assert not bpy.data.is_dirty and sha(source)==q['immediate_parent_sha256'];r=dict(result='TEMPORARY_COHERENT_STRATA_STUDY_RESTORED',variant=variant,pid=os.getpid(),images=images,source_sha256=sha(source),source_unchanged=True,changes=changes,geometry_qualified=False,native_accepted=False,field_sha256=sha(H/'surface-field.py'),config_sha256=sha(H/'config.json'))
 write(H/('study-'+variant+'.json'),r);return r
