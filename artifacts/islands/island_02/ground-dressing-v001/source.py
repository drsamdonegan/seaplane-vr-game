from pathlib import Path
import bpy,json,hashlib,math,random,os
from mathutils import Vector
from mathutils.bvhtree import BVHTree
H=Path('C:/Users/User/Desktop/seaplane-vr-game/artifacts/islands/island_02/ground-dressing-v001')
R=H.parents[3];P=H.with_name('root-contact-v001')/'DriftwoodCove_RootContacts.blend'
GRASS=R/'artifacts/environment/groundcover-v1/ShoreGrass.blend'
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def inspect():
 assert sha(P)=='9263c3ec44b0d84fd0141f2d94a9965f4cc3dd9c1b3fb962c53d7bf52b766119'
 bpy.ops.wm.open_mainfile(filepath=str(P),use_scripts=False,load_ui=False)
 terrain=bpy.data.objects['SM_Island02_Continuous69']
 report=dict(pid=os.getpid(),source=str(P),objects=len(bpy.data.objects),terrain=dict(materials=[m.name for m in terrain.data.materials],location=list(terrain.location),scale=list(terrain.scale),bounds=[list(x) for x in terrain.bound_box]),sample_objects=[dict(name=o.name,location=list(o.location),scale=list(o.scale)) for o in list(bpy.data.objects)[:10]])
 with bpy.data.libraries.load(str(GRASS),link=False) as (s,d):d.objects=[n for n in s.objects if n in ['SM_ShoreGrass_'+v for v in 'ABCDE']]
 report['grass']=[dict(name=o.name,bounds=[list(v) for v in o.bound_box],vertices=len(o.data.vertices),materials=[m.name for m in o.data.materials]) for o in d.objects]
 (H/'inspection.json').write_text(json.dumps(report,indent=2));return report
def survey():
 terrain=bpy.data.objects['SM_Island02_Continuous69'];bv=BVHTree.FromObject(terrain,bpy.context.evaluated_depsgraph_get())
 rows=[]
 for y in range(205,281,5):
  row=[]
  for x in range(-50,51,10):
   co,n,i,d=bv.ray_cast(Vector((x,-y,120)),Vector((0,0,-1)),200)
   row.append(None if co is None else [round(co.z,2),terrain.data.polygons[i].material_index,round(n.z,2)])
  rows.append(dict(y=y,values=row))
 (H/'beach-survey.json').write_text(json.dumps(rows,indent=2));return dict(rows=rows)
def author():
 import numpy as np,runpy
 assert Path(bpy.data.filepath).resolve()==P.resolve()
 target=H/'DriftwoodCove_GroundDressing.blend';assert not target.exists()
 terrain=bpy.data.objects['SM_Island02_Continuous69'];bv=BVHTree.FromObject(terrain,bpy.context.evaluated_depsgraph_get())
 sig=runpy.run_path(str(H.with_name('massing-v035')/'author-qualified-source.py'))['signature']
 originals={o.name:json.loads(json.dumps(sig(o))) for o in bpy.context.scene.objects if o.type=='MESH'};assert len(originals)==823
 (H/'protected-source.json').write_text(json.dumps(originals))
 rng=random.Random(190926);collection=bpy.data.collections.new('Island02 coastal understorey and beach detail');bpy.context.scene.collection.children.link(collection)
 grasses={v:bpy.data.objects['SM_ShoreGrass_'+v] for v in 'ABCDE'}
 records=[];occupied={};rejections={};counts={}
 def reject(reason):rejections[reason]=rejections.get(reason,0)+1
 def hit(x,y):
  co,n,i,d=bv.ray_cast(Vector((x,-y,120)),Vector((0,0,-1)),200)
  return co,n,None if co is None else terrain.data.polygons[i].material_index
 def place(kind,x,y,zone):
  co,n,mat=hit(x,y)
  if co is None:return reject('no_terrain')
  if zone=='canopy':
   if not(co.z>18 and n.z>.88 and (mat==2 or (mat==0 and n.z>.96))):return reject('canopy_surface')
  else:
   if not(mat==1 and 1.05<co.z<2.7 and n.z>.94 and abs(x)>7):return reject('beach_surface_or_central_route')
   # Leave a broad central strip from the jetty/shorelink completely clear.
  spacing=.29 if kind=='grass' else .17;key=(int(x/spacing),int(y/spacing),zone,kind)
  if key in occupied:return reject('spacing')
  occupied[key]=1
  yaw=rng.uniform(-math.pi,math.pi)
  if kind=='grass':
   variant=rng.choice(list(grasses));base=grasses[variant];scale=rng.uniform(1.25,2.05) if zone=='canopy' else rng.uniform(.8,1.3)
   sc=[scale,scale,scale*rng.uniform(.8,1.1)];burial=.035
  else:
   variant=str(rng.randrange(4));base=bpy.data.objects['SM_CovePebble_'+variant];scale=rng.uniform(.5,1.5);sc=[scale*rng.uniform(.8,1.5),scale,scale*rng.uniform(.6,1.1)];burial=.018
  # Align to actual surface normal; native records carry the mirrored basis.
  from mathutils import Quaternion,Matrix
  q=Vector((0,0,1)).rotation_difference(n)@Quaternion((0,0,1),-yaw)
  o=bpy.data.objects.new('Island02_Dressing_'+str(len(records)).zfill(5),base.data);collection.objects.link(o);o.location=co-n*burial;o.rotation_mode='QUATERNION';o.rotation_quaternion=q;o.scale=sc
  refl=Matrix(((1,0,0),(0,-1,0),(0,0,1)));nq=(refl@q.to_matrix()@refl).to_quaternion()
  records.append(dict(name=o.name,kind=kind,variant=variant,zone=zone,position_m=[o.location.x,-o.location.y,o.location.z],quaternion_xyzw=[nq.x,nq.y,nq.z,nq.w],scale=sc,normal=[n.x,-n.y,n.z],terrain_material=mat))
  counts[zone+'_'+kind]=counts.get(zone+'_'+kind,0)+1
 # Four asymmetrical, flattened limestone pebbles; buried bottoms, rounded facets.
 stone=bpy.data.materials.new('Cove small limestone');stone.diffuse_color=(.47,.43,.34,1);stone.use_nodes=True;bs=stone.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(.47,.43,.34,1);bs.inputs['Roughness'].default_value=.78
 for v in range(4):
  verts=[(0,0,-.055)];faces=[];segments=14;rings=7
  for j in range(1,rings):
   phi=-math.pi/2+j*math.pi/rings
   for i in range(segments):
    a=i*math.tau/segments;f=1+.11*math.sin(a*3+v)+.06*math.sin(a*5-j*.8);verts.append((.14*math.cos(phi)*math.cos(a)*f,.11*math.cos(phi)*math.sin(a)*f,.065*math.sin(phi)+.008*math.sin(a*2+v)*math.cos(phi)))
  top=len(verts);verts.append((.008,-.008,.065))
  for i in range(segments):
   faces.append((0,1+(i+1)%segments,1+i));faces.append((top,1+(rings-2)*segments+i,1+(rings-2)*segments+(i+1)%segments))
  for j in range(rings-2):
   for i in range(segments):
    a=1+j*segments+i;b=1+j*segments+(i+1)%segments;c=b+segments;d=a+segments;faces.extend([(a,b,c),(a,c,d)])
  mesh=bpy.data.meshes.new('CovePebble_'+str(v));mesh.from_pydata(verts,[],faces);mesh.materials.append(stone);mesh.update()
  for p in mesh.polygons:p.use_smooth=True
  o=bpy.data.objects.new('SM_CovePebble_'+str(v),mesh)
 # Patch islands rather than a uniform lawn; deterministic scatter around accepted trees.
 trees=[o for o in bpy.context.scene.objects if o.name.startswith('Island02_Tree_') and o.location.z>18];rng.shuffle(trees)
 for tree in trees[:370]:
  a=rng.uniform(0,math.tau);radius=rng.uniform(1.2,3.8);cx=tree.location.x+math.cos(a)*radius;cy=-tree.location.y+math.sin(a)*radius
  for i in range(42):
   x=cx+rng.gauss(0,1.1);y=cy+rng.gauss(0,.8)
   if rng.random()<.24:continue
   place('grass',x,y,'canopy')
 # Back-beach grass and sparse pebble clusters; open foreground sand and water stay clear.
 for cx,cy in [(-36,216),(-30,224),(-22,232),(18,234),(25,231),(29,225)]:
  for i in range(75):place('grass',cx+rng.gauss(0,1.3),cy+rng.gauss(0,1.0),'beach')
  for i in range(100):place('pebble',cx+rng.gauss(0,2.3),cy+rng.gauss(0,1.5),'beach')
 assert counts.get('canopy_grass',0)>2000 and counts.get('beach_grass',0)>30 and counts.get('beach_pebble',0)>50,counts
 assert all(json.loads(json.dumps(sig(bpy.data.objects[n])))==v for n,v in originals.items())
 # Keep reusable source meshes out of the scene; exported pebbles use centimetre convention.
 exports={}
 for v in range(4):
  o=bpy.data.objects['SM_CovePebble_'+str(v)];bpy.context.scene.collection.objects.link(o);bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
  for vert in o.data.vertices:vert.co*=100
  bpy.context.scene.unit_settings.system='METRIC';bpy.context.scene.unit_settings.scale_length=.01
  f=H/(o.name+'.fbx');bpy.ops.export_scene.fbx(filepath=str(f),use_selection=True,object_types={'MESH'},global_scale=1,apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',use_mesh_modifiers=False,mesh_smooth_type='FACE',use_tspace=False,add_leaf_bones=False,bake_anim=False,axis_forward='X',axis_up='Z',use_space_transform=False,bake_space_transform=False,path_mode='STRIP',embed_textures=False)
  for vert in o.data.vertices:vert.co*=.01
  bpy.context.scene.collection.objects.unlink(o);exports[f.name]=sha(f)
 bpy.context.scene.unit_settings.scale_length=1
 # Relink imported grass images to the immutable asset's absolute texture paths.
 texture_root=R/'artifacts/environment/polyhaven-source/grass_medium_02/textures'
 for image in bpy.data.images:
  candidate=texture_root/Path(image.filepath.replace('\\','/')).name
  if candidate.is_file():image.filepath=str(candidate)
 (H/'placements.json').write_text(json.dumps(dict(seed=190926,counts=counts,rows=records),indent=2))
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True,check_existing=False)
 bpy.ops.wm.open_mainfile(filepath=str(target),use_scripts=False,load_ui=False)
 assert all(json.loads(json.dumps(sig(bpy.data.objects[n])))==v for n,v in originals.items())
 assert len([o for o in bpy.context.scene.objects if o.name.startswith('Island02_Dressing_')])==len(records)
 r=dict(result='GROUND_DRESSING_SOURCE_SAVED_REOPENED',source=str(target),sha256=sha(target),counts=counts,rejections=rejections,original_823_meshes_poses_exact=True,pebble_exports=exports,grass_source=str(GRASS),grass_sha256=sha(GRASS),placements_sha256=sha(H/'placements.json'),whole_goal_accepted=False)
 (H/'source-manifest.json').write_text(json.dumps(r,indent=2));return r
def close():
 bpy.ops.wm.open_mainfile(filepath=str(P),use_scripts=False,load_ui=False)
 return dict(result='PARENT_RESTORED_CLOSING',pid=os.getpid())
def quit_now():
 assert Path(bpy.data.filepath).resolve()==P.resolve() and not bpy.data.is_dirty
 (H/'source-closed.json').write_text(json.dumps(dict(pid=os.getpid(),parent_restored=True,clean=True)))
 from bl_ext.user_default.mcp import mcp_to_blender_server
 mcp_to_blender_server.stop()
 return dict(result='CLEAN_SOURCE_MCP_STOPPED',pid=os.getpid())
