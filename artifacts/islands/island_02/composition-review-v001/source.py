"""Author the native-reviewed23-tree placement derivative through official Blender MCP."""
from pathlib import Path
import bpy,numpy as np,json,hashlib,math,os,runpy,time
from mathutils import Vector
from mathutils.bvhtree import BVHTree
H=Path(__file__).parent;R=H.parents[3];T=H.with_name('shoreline-form-v001')/'DriftwoodCove_ShorelineForm01.blend';TARGET=H/'CliffsideGrowth01.blend'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(name,v):(H/name).write_text(json.dumps(v,indent=2)+'\n')
def inspect():
 assert bpy.data.filepath=='' and not TARGET.exists();assert sha(T)=='58f199118b2657fda7029aaf4df910c53a4c612dd41c836ed5db1bf7ab7b74b5'
 rec=dict(result='CLIFFSIDE_SOURCE_INPUTS_INSPECTED',pid=os.getpid(),current_file=bpy.data.filepath,objects=[o.name for o in bpy.context.scene.objects],terrain=str(T),terrain_sha256=sha(T),recipe_sha256=sha(H/'preview-recipe.json'),selected=len(read(H/'preview-recipe.json')['placements']))
 write('source-inspection.json',rec);return rec
def author_fit():
 assert bpy.data.filepath=='' and not TARGET.exists()
 assert all(o.name=='SM_Island02_Continuous69' or o.name.startswith('CliffsideGrowth01_') for o in bpy.context.scene.objects)
 write('failed-attempt-scene.json',dict(pid=os.getpid(),objects=[o.name for o in bpy.context.scene.objects],progress=read(H/'source-progress.json')))
 return author()

def author():
 assert read(H/'source-inspection.json')['pid']==os.getpid() and bpy.data.filepath=='' and not TARGET.exists();started=time.monotonic();recipe=read(H/'preview-recipe.json');rows=recipe['placements'];assert len(rows)==23
 bpy.ops.wm.read_homefile(use_empty=True,use_factory_startup=True);scene=bpy.context.scene;scene.name='CliffsideGrowth01'
 with bpy.data.libraries.load(str(T),link=True) as (src,dst):dst.objects=['SM_Island02_Continuous69']
 terrain=dst.objects[0];scene.collection.objects.link(terrain);tree=BVHTree.FromObject(terrain,bpy.context.evaluated_depsgraph_get());protos={};deps={str(T):sha(T)};samples_cache={};proof=[]
 F=runpy.run_path(str(H.with_name('root-contact-v001')/'smooth-fit.py'));parity=runpy.run_path(str(H.with_name('root-contact-v001')/'propose-all.py'))['parity'];group,sid,did=runpy.run_path(str(H.with_name('root-contact-v001')/'author-source.py'))['group']()
 native={(r['component'],r['index']):r for r in read(H/'root-surfaces.json')['rows']}
 for variant in sorted(set(r['variant'] for r in rows)):
  folder=H.with_name('twig-continuity-v001')/('SM_Island02_'+variant);m=read(folder/'manifest.json');path=folder/'DriftwoodCove_TwigContinuity01.blend';assert sha(path)==m['blend_sha256'];deps[str(path)]=sha(path)
  with bpy.data.libraries.load(str(path),link=True) as (src,dst):dst.objects=[m['lods'][0]['name']]
  protos[variant]=dst.objects[0];arrays=[]
  for lod in read(folder/'export-1/manifest.json')['rows']:
   path=R/lod['arrays'];assert sha(path)==lod['arrays_sha256'];deps[str(path)]=sha(path);a=np.load(path);v=a['vertices_cm'].astype(float)/100;v[:,1]*=-1;faces=a['faces'];xyz=v[faces];cross=(xyz[:,:,2].min(1)<.03)&(xyz[:,:,2].max(1)>.03);segments=[]
   for tri in xyz[cross]:
    points=[]
    for i,j in ((0,1),(1,2),(2,0)):
     if (tri[i,2]<.03)!=(tri[j,2]<.03):points.append(tri[i]+(tri[j]-tri[i])*((.03-tri[i,2])/(tri[j,2]-tri[i,2])))
    if len(points)==2:segments.append(points)
   arrays.append(dict(lod=lod['lod'],lower=v[v[:,2]<=.03],segments=segments))
  samples_cache[variant]=arrays
 for i,row in enumerate(rows):
  x,y,z=row['local'];hit=tree.ray_cast(Vector((x,-y,150)),Vector((0,0,-1)),160);assert hit[0] is not None
  ground_error=abs(hit[0].z-native[(row['component'],row['index'])]['vertical']['impact_point_cm'][2]/100);assert ground_error<.002,ground_error
  o=bpy.data.objects.new('CliffsideGrowth01_%02d'%i,protos[row['variant']].data);scene.collection.objects.link(o);o.location=(x,-y,z);o.rotation_euler.z=-math.radians(row['yaw_deg']);o.scale=row['scale_after'];bpy.context.view_layer.update();M=np.array(o.matrix_world);checks=[]
  o['native_component']=row['component'];o['native_instance_index']=row['index'];o['root_width_delta']=row['root_width_delta'];o['root_depth_local_cm']=row['root_depth_local_cm'];o['scale_factor']=.55
  foundations=[]
  for arr in samples_cache[row['variant']]:
   points=list(arr['lower'])
   for a,b in arr['segments']:
    length=np.linalg.norm(M[:3,:3]@(b-a));points.extend(np.linspace(a,b,max(2,int(math.ceil(length/.05))+1)))
   points=np.array(points);assert len(points)>0;world=F['deform'](points,1+row['root_width_delta'],row['root_depth_local_cm']/100)@M[:3,:3].T+M[:3,3];foundations.append((arr['lod'],world))
  initial=None
  for step in range(21):
   sink=step*.025;checks=[]
   for lod,world0 in foundations:
    world=world0-np.array([0,0,sink]);signed=F['signed'](tree,world);bad=[]
    for j in np.linspace(0,len(world)-1,min(12,len(world))).astype(int):
     votes=[parity(tree,world[j],d) for d in ((1,.371,.237),(-.263,1,.149),(.191,-.311,1))]
     if sum(votes)<2:bad.append(int(j))
    checks.append(dict(lod=lod,samples=len(world),maximum_signed_m=float(signed.max()),parity_failures=bad))
   if initial is None:initial=checks
   if all(c['maximum_signed_m']<=.02 and not c['parity_failures'] for c in checks):break
  proof.append(dict(index=i,component=row['component'],native_index=row['index'],ground_error_m=ground_error,sink_m=sink,initial_lods=initial,lods=checks));write('source-progress.json',dict(processed=i+1,rows=proof))
  assert all(c['maximum_signed_m']<=.02 and not c['parity_failures'] for c in checks),proof[-1]
  o.location.z-=sink;o['contact_sink_m']=sink;row['local_after']=[x,y,z-sink];row['contact_sink_m']=sink
  mod=o.modifiers.new('Preserved native root contact','NODES');mod.show_viewport=False;mod.show_render=True;mod.node_group=group;getattr(mod.properties.inputs,sid).value=1+row['root_width_delta'];getattr(mod.properties.inputs,did).value=row['root_depth_local_cm']/100
  assert max(abs(a*.55-b) for a,b in zip(row['scale_before'],row['scale_after']))<1e-10
 bpy.ops.wm.save_as_mainfile(filepath=str(TARGET),compress=True,relative_remap=True);bpy.ops.wm.open_mainfile(filepath=str(TARGET),use_scripts=False,load_ui=False)
 assert len(bpy.context.scene.objects)==24 and not bpy.data.is_dirty
 for i,row in enumerate(rows):
  o=bpy.data.objects['CliffsideGrowth01_%02d'%i];assert max(abs(o.scale[k]-row['scale_after'][k]) for k in range(3))<1e-6;assert len(o.modifiers)==1 and o.modifiers[0].show_render
 for path,digest in deps.items():assert sha(path)==digest
 rec=dict(result='CLIFFSIDE_GROWTH_SOURCE_SAVED_REOPENED',pid=os.getpid(),source=str(TARGET),source_sha256=sha(TARGET),recipe_sha256=sha(H/'preview-recipe.json'),trees=23,linked_dependencies=deps,footprints=proof,placements=rows,scope='23existing tree scales multiply.55 with bounded0..0.5m downward contact corrections; same horizontal position,heading,mesh,material,root parameters. All4LOD foundation samples and source/native ground checks. No live breeze/played route claim.',elapsed_seconds=time.monotonic()-started);write('source-manifest.json',rec);return {k:v for k,v in rec.items() if k not in ('linked_dependencies','footprints','placements')}
def close():
 assert not bpy.data.is_dirty;write('source-closed.json',dict(pid=os.getpid(),file=bpy.data.filepath,clean=True))
 from bl_ext.user_default.mcp import mcp_to_blender_server
 mcp_to_blender_server.stop();return dict(result='CLIFFSIDE_SOURCE_CLOSED',pid=os.getpid())
