"""Source-derived bough LODs for Crown_A, authored through official Blender MCP."""
from pathlib import Path
import bpy,numpy as np,runpy,json,hashlib,os,importlib.util
H=Path(__file__).parent;ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game')
SOURCE=H.with_name('crown-prototype-v002')/'DriftwoodCove_DenseCrown.blend'
BASE='a93791d8b7a27574cb23a03e37a370948981e4ad23c1decf8d72640b1a210c71'
B=H.with_name('bough-crown-v001');NAME='SM_Island02_CrownLOD01'
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(name,value):(H/name).write_text(json.dumps(value,indent=2)+'\n')
def inspect():
 assert sha(SOURCE)==BASE;bpy.ops.wm.open_mainfile(filepath=str(SOURCE),use_scripts=False,load_ui=False)
 plan=json.loads((B/'bough-plan.json').read_text());assert plan['source_sha256']==BASE
 r=dict(result='CROWN_LOD1_SOURCE_INSPECTED',pid=os.getpid(),source=str(SOURCE),sha256=BASE,objects=[dict(name=o.name,polygons=len(o.data.polygons),materials=[m.name for m in o.data.materials]) for o in bpy.context.scene.objects],plan_sha256=sha(B/'bough-plan.json'),clean=not bpy.data.is_dirty);write('source-inspection.json',r);return r
def author():
 assert Path(bpy.data.filepath).resolve()==SOURCE.resolve() and not bpy.data.is_dirty and sha(SOURCE)==BASE
 cfg=json.loads((H/'authoring-config.json').read_text());dest=H/cfg['blend_name'];assert not dest.exists()
 spec=importlib.util.spec_from_file_location('existing_bough_author',ROOT/'scripts/game/author_new_island_bough_crown.py');module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module);A=module.A
 arr=runpy.run_path(str(ROOT/'scripts/game/export_new_island_crown_prototype.py'))['arrays'];originals=[bpy.data.objects['SM_Island02_Crown_A'+(f'_LOD{i}' if i else '')] for i in range(4)];near=arr(originals[0].data)
 for image in bpy.data.images:
  if image.source=='FILE':image.filepath=bpy.path.abspath(image.filepath)
 materials=list(originals[0].data.materials);cluster=bpy.data.materials.new('LeafClusters');cluster.diffuse_color=(.15,.1632,.1925,1);materials.append(cluster)
 plan=json.loads((B/'bough-plan.json').read_text());fit=plan['fit'];rot=np.asarray(fit['rotation']);positive=np.asarray(fit['positive']);negative=np.asarray(fit['negative']);cards=[]
 for card in plan['cards']:
  p=np.asarray(card['xyz']);scales=np.where(p>=0,positive,negative);x=(p/scales)@rot;n=(np.asarray(card['normal'])*scales)@rot;n/=np.linalg.norm(n,axis=1)[:,None];cards.append((x,n,np.asarray(card['uv'])))
 made=[];rows=[]
 for lod,wood in enumerate([0,2,3,3]):
  name=NAME+(f'_LOD{lod}' if lod else '')
  if lod==0:
   obj=originals[0].copy();obj.data=originals[0].data.copy();obj.name=name;obj.data.name=name;bpy.context.collection.objects.link(obj);obj.data.materials.append(cluster)
  else:
   data=A.empty();identity=dict(rotation=np.eye(3),positive=np.ones(3),negative=np.ones(3))
   for row in module.warped(originals[wood].data,identity,{0,2}):A.append_face(data,row['xyz'],row['normals'],row['uv'],row['role'])
   for xyz,normals,uv in cards:
    centre=xyz.mean(0);cn=normals.mean(0);cn/=np.linalg.norm(cn);cu=uv.mean(0)
    for i in range(len(xyz)):
     j=(i+1)%len(xyz);triangle=np.array([centre,xyz[i],xyz[j]])
     if np.linalg.norm(np.cross(triangle[1]-triangle[0],triangle[2]-triangle[0]))<1e-10:continue
     A.append_face(data,triangle,[cn,normals[i],normals[j]],[cu,uv[i],uv[j]],3)
   obj=A.make_mesh(name,data,materials)
  obj.hide_render=bool(lod);obj['island_feature']='island_02';obj['source_prototype']='SM_Veg_broadleaf_a_00';obj['lod']=lod;d=arr(obj.data);native=d['vertices_cm']*[100,-100,100]
  assert np.linalg.norm(d['corner_normals'],axis=2).min()>.99
  if lod==0:assert all(np.array_equal(v,d[k]) for k,v in near.items())
  made.append(obj);rows.append(dict(name=name,replaces='SM_Veg_broadleaf_a_00',lod=lod,triangles=len(d['faces']),materials=[m.name for m in materials],bounds_unreal_cm=[native.min(0).tolist(),native.max(0).tolist()],wood_source_lod=wood,bough_cards=len(cards) if lod else 0))
 for o in list(bpy.data.objects):
  if o not in made:bpy.data.objects.remove(o,do_unlink=True)
 for image in bpy.data.images:
  if image.source=='FILE':image.filepath=bpy.path.relpath(image.filepath,start=str(H))
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,check_existing=False,relative_remap=False);bpy.ops.wm.open_mainfile(filepath=str(dest),use_scripts=False,load_ui=False)
 reread=arr(bpy.data.objects[NAME].data);assert all(np.array_equal(v,reread[k]) for k,v in near.items()) and not bpy.data.is_dirty
 r=dict(result='CROWN_LOD1_SOURCE_SAVED_REOPENED',blend_sha256=sha(dest),source_sha256=BASE,author_sha256=sha(__file__),atlas_plan_sha256=sha(B/'bough-plan.json'),lods=rows,near_arrays_exact=True,whole_goal_accepted=False,scope='Near mesh exact. Far wood comes from original source LOD2/3. Existing 192 projected bough cards inverse-fitted to original crown coordinates; same UV atlas, inverse-transpose normals. Tangent normal atlas is reused and requires native visual review. No scene placement or source master change.');write('manifest.json',r);return r
def export():
 return runpy.run_path(str(ROOT/'scripts/game/export_new_island_crown_prototype.py'))['main'](H/'authoring-config.json','export-1')
