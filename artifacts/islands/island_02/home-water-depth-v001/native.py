"""Current home optical-depth inspection and one-at-a-time reversible diagnostics."""
from pathlib import Path
import os,json,gzip,math,runpy,copy
H=Path(__file__).parent;OWNER=None;KEY='_aaa212_home_depth'
DEST='/Game/SeaplaneVR/Islands/HomeDepth_V1'
BEDS=['Beach','DeepSeabed','EntranceSeabed','LagoonFloor','OuterShelf']
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def stable(w):return runpy.run_path(str(H.with_name('two-island-art-v001')/'native.py'))['stable_world'](w)
def verify(s,w):
 a=copy.deepcopy(w)
 for cp,b in s.get('bindings',{}).items():
  c=a['actors'][b['actor']]['components'][cp];old=s['before']['actors'][b['actor']]['components'][cp]
  assert c['materials']==[b['new']] and c['override_materials']==[b['new']]
  c['materials']=old['materials'];c['override_materials']=old['override_materials']
 assert stable(a)==stable(s['before']),'Unexpected scenery change'
 return dict(actors=len(w['actors']),material_bindings=len(s.get('bindings',{})),all_other_fields_exact=True)
def main(N,mode,run_id):
 import traceback
 try:return _main(N,mode,run_id)
 except Exception:
  r=dict(mode=mode,pid=os.getpid(),error=traceback.format_exc());N.write(H/(run_id+'-failure.json'),r);return json.dumps(r)
def _main(N,mode,run_id):
 U=N.U;assert os.getpid()==OWNER;world=N.clean_world(mode=='OPEN');E=U.MaterialEditingLibrary
 actors=U.get_editor_subsystem(U.EditorActorSubsystem);ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem)
 O=N.module('assign_production_cockpit');V=N.module('make_navigation_scene');W=N.module('new_island_water_native');s=getattr(U,KEY,None);r=dict(mode=mode,pid=os.getpid())
 if mode=='OPEN':
  assert s is None;before=O.observe(U,V);expected=json.loads(gzip.decompress((H.with_name('home-seabed-v001')/'world-after.json.gz').read_bytes()));assert stable(before)==stable(expected)
  s=dict(before=before,camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view(),beds=[],bindings={},water=None);setattr(U,KEY,s);(H/'world-before.json.gz').write_bytes(gzip.compress(json.dumps(before).encode(),mtime=0));originals={};graphs={}
  for ap,a in before['actors'].items():
   if a['label'] not in ['NavRuntime_SM_NAV_'+n for n in BEDS]+['GEN_Sea']:continue
   cp,facts=next((p,c) for p,c in a['components'].items() if c.get('mesh'));c=U.find_object(None,cp);mi=c.get_material(0);mat=mi.get_editor_property('parent')
   sig,g=W.graph_proof(N,mat);graphs[a['label']]=dict(material=mi.get_path_name(),parent=mat.get_path_name(),signature=sig,graph=g)
   P=N.module('probe_production_water');graphs[a['label']]['parameters']={}
   for kind in ['scalar','vector','texture']:
    getter=getattr(E,'get_material_instance_'+kind+'_parameter_value');graphs[a['label']]['parameters'][kind]={str(n):P.encode(getter(mi,n)) for n in getattr(E,'get_'+kind+'_parameter_names')(mi)}
   row=dict(actor=ap,label=a['label'],component=cp,mesh=c.static_mesh.get_path_name(),facts=facts,material=mi.get_path_name(),parent=mat.get_path_name(),forced_lod_model=c.get_editor_property('forced_lod_model'))
   assets=[mi,mat]
   if a['label']=='GEN_Sea':s['water']=row
   else:
    mesh=c.static_mesh;row.update(lods=mesh.get_num_lods(),triangles=[mesh.get_num_triangles(i) for i in range(mesh.get_num_lods())]);s['beds'].append(row);sections=[]
    for i in range(mesh.get_num_sections(0)):
     d=U.ProceduralMeshLibrary.get_section_from_static_mesh(mesh,0,i);sections.append(dict(vertices_cm=[N.xyz(c.get_world_transform().transform_location(v)) for v in d[0]],triangles=list(d[1]),normals_local=[N.xyz(v) for v in d[2]]))
    p=H/(a['label']+'-geometry.json.gz');p.write_bytes(gzip.compress(json.dumps(dict(metadata=row,sections=sections)).encode(),mtime=0));assets.append(mesh)
   for asset in assets:
    p='unreal/SeaplaneVR/Content/'+asset.get_path_name()[6:].split('.')[0]+'.uasset';originals[p]=N.sha(N.ROOT/p)
  assert len(s['beds'])==5 and s['water'];assert graphs['GEN_Sea']['signature']==read(H.with_name('water-naturalness-v001')/'graph-final.json')['signature']
  N.write(H/'inspection.json',dict(water=s['water'],beds=s['beds']));N.write(H/'graphs-before.json',graphs);N.write(H/'original-assets.json',originals);r.update(result='CURRENT_HOME_DEPTH_SURFACES_AND_MATERIALS_INSPECTED',beds=[dict(label=b['label'],mesh=b['mesh'],lods=b['lods'],triangles=b['triangles'],material=b['material']) for b in s['beds']],water=s['water']['material'])
 elif mode=='FORCE_LOD0':
  assert not s.get('forced')
  for row in s['beds']:
   c=U.find_object(None,row['component']);assert c.get_editor_property('forced_lod_model')==row['forced_lod_model'];c.set_forced_lod_model(1)
  s['forced']=True;r['result']='FIVE_BEDS_TEMPORARILY_FORCED_TO_LOD0'
 elif mode=='RESTORE_LOD':
  assert s.get('forced')
  for row in s['beds']:U.find_object(None,row['component']).set_forced_lod_model(row['forced_lod_model'])
  s['forced']=False;r['result']='ALL_ORIGINAL_BED_LOD_SELECTION_RESTORED'
 elif mode=='INSPECT_PREPARE':
  r['state_keys']=list(s);r['assets']={}
  for name in ['M_HomeDepth01','MI_HomeDepth01','T_HomeBathymetry01']:
   a=U.load_asset(DEST+'/'+name);facts=dict(exists=bool(a))
   if a:
    facts['path']=a.get_path_name()
    if name.startswith('T_'):facts.update(size=[a.blueprint_get_size_x(),a.blueprint_get_size_y()],properties={k:str(a.get_editor_property(k)) for k in ['srgb','compression_settings','address_x','address_y','filter','mip_gen_settings','lod_group','virtual_texture_streaming']})
   r['assets'][name]=facts
  r['result']='PARTIAL_PREPARATION_INSPECTED'
 elif mode=='FINISH_PREPARE':
  assert not s.get('candidate') and not s.get('forced') and s.get('old_texture')
  mat=U.load_asset(DEST+'/M_HomeDepth01');mi=U.load_asset(DEST+'/MI_HomeDepth01');tex=U.load_asset(DEST+'/T_HomeBathymetry01');assert mat and mi and tex
  sig,g=W.graph_proof(N,mat);assert sig==read(H/'graphs-before.json')['GEN_Sea']['signature'];assert mi.get_editor_property('parent')==mat
  U.SystemLibrary.execute_console_command(world,'Editor.AsyncTextureCompilationFinishAll')
  assert not tex.get_editor_property('srgb') and tex.get_editor_property('compression_settings')==U.TextureCompressionSettings.TC_GRAYSCALE
  assert [tex.blueprint_get_size_x(),tex.blueprint_get_size_y()]==[1024,1024]
  s.update(candidate=mat.get_path_name(),instance=mi.get_path_name(),texture=tex.get_path_name());r.update(result='EXACT_PARTIAL_PREPARATION_RECOVERED',texture=s['texture'])
 elif mode=='PREPARE':
  assert not s.get('candidate') and not s.get('forced');row=s['water'];assert not U.EditorAssetLibrary.does_asset_exist(DEST+'/M_HomeDepth01');mat=U.EditorAssetLibrary.duplicate_asset(row['parent'],DEST+'/M_HomeDepth01');assert mat
  sig,g=W.graph_proof(N,mat);assert sig==read(H/'graphs-before.json')['GEN_Sea']['signature'];mi=U.EditorAssetLibrary.duplicate_asset(row['material'],DEST+'/MI_HomeDepth01');assert mi;E.set_material_instance_parent(mi,mat);E.update_material_instance(mi)
  node=next(n for n in E.get_material_expressions(mat) if n.get_name()=='MaterialExpressionTextureSample_0');old=node.get_editor_property('texture');s['old_texture']=old.get_path_name();props={k:str(old.get_editor_property(k)) for k in ['srgb','compression_settings','address_x','address_y','filter','mip_gen_settings','lod_group']};N.write(H/'old-texture.json',dict(asset=s['old_texture'],size=[old.blueprint_get_size_x(),old.blueprint_get_size_y()],properties=props));originals=read(H/'original-assets.json');p='unreal/SeaplaneVR/Content/'+s['old_texture'][6:].split('.')[0]+'.uasset';originals[p]=N.sha(N.ROOT/p);N.write(H/'original-assets.json',originals)
  proof=read(H/'atlas-manifest.json');image=H/proof['image'];assert N.sha(image)==proof['image_sha256'];task=U.AssetImportTask();task.filename=str(image);task.destination_path=DEST;task.destination_name='T_HomeBathymetry01';task.automated=True;task.save=False;task.replace_existing=False;task.factory=U.TextureFactory();U.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task]);assert len(task.imported_object_paths)==1;tex=U.load_asset(task.imported_object_paths[0])
  for key in ['srgb','compression_settings','address_x','address_y','filter','mip_gen_settings','lod_group']:tex.set_editor_property(key,old.get_editor_property(key))
  tex.set_virtual_texture_streaming(False);assert not tex.get_editor_property('srgb') and tex.get_editor_property('compression_settings')==U.TextureCompressionSettings.TC_GRAYSCALE;assert [tex.blueprint_get_size_x(),tex.blueprint_get_size_y()]==[1024,1024];U.SystemLibrary.execute_console_command(world,'Editor.AsyncTextureCompilationFinishAll')
  s.update(candidate=mat.get_path_name(),instance=mi.get_path_name(),texture=tex.get_path_name());r.update(result='CURRENT_DEPTH_ATLAS_AND_EXACT_WATER_COPY_PREPARED',texture=s['texture'])
 elif mode in ['TRIAL_CURRENT','TRIAL_SCENE_ONLY','RESTORE_WATER']:
  assert s.get('candidate');mat=U.load_asset(s['candidate']);nodes={n.get_name():n for n in E.get_material_expressions(mat)};base=read(H/'graphs-before.json')['GEN_Sea']['graph'];original=next(n for n in base['nodes'] if n['node'].endswith(':MaterialExpressionCustom_16'))['properties']['code'];nodes['MaterialExpressionCustom_16'].set_editor_property('code','return D;' if mode=='TRIAL_SCENE_ONLY' else original);nodes['MaterialExpressionTextureSample_0'].set_editor_property('texture',U.load_asset(s['texture'] if mode=='TRIAL_CURRENT' else s['old_texture']));errors=list(E.recompile_material(mat));assert not errors
  mi=U.load_asset(s['instance']);E.update_material_instance(mi);row=s['water'];c=U.find_object(None,row['component'])
  if mode=='RESTORE_WATER':c.set_material(0,U.load_asset(row['material']));s['bindings']={};s['trial']=None
  else:c.get_owner().modify();c.modify();c.set_material(0,mi);s['bindings']={row['component']:dict(actor=row['actor'],old=row['material'],new=mi.get_path_name())};s['trial']=mode
  sig,g=W.graph_proof(N,mat);N.write(H/(mode.lower()+'-graph.json'),dict(signature=sig,graph=g));r.update(result='ONE_HOME_DEPTH_TRIAL_SET',trial=s['trial'],compile_errors=errors,world_delta=verify(s,O.observe(U,V)))
 elif mode=='BED_UNLIT':
  assert not s['bindings'] and not s.get('bed_trial');row=s['beds'][0];mat=U.EditorAssetLibrary.duplicate_asset(row['parent'],DEST+'/M_BedDiagnostic');assert mat;mi=U.EditorAssetLibrary.duplicate_asset(row['material'],DEST+'/MI_BedDiagnostic');assert mi
  E.set_material_instance_parent(mi,mat);mat.set_editor_property('shading_model',U.MaterialShadingModel.MSM_UNLIT);base=next(n for n in E.get_material_expressions(mat) if n.get_name()=='MaterialExpressionMultiply_16');assert E.connect_material_property(base,'',U.MaterialProperty.MP_EMISSIVE_COLOR);assert not list(E.recompile_material(mat));E.update_material_instance(mi)
  for row in s['beds']:
   c=U.find_object(None,row['component']);c.set_material(0,mi);s['bindings'][row['component']]=dict(actor=row['actor'],new=mi.get_path_name())
  s['bed_trial']=True;r['result']='UNLIT_BED_ALBEDO_DIAGNOSTIC_SET'
 elif mode in ['BED_DEPTH','BED_VERTEX','BED_NO_CAVITY']:
  assert s.get('bed_trial');mat=U.load_asset(DEST+'/M_BedDiagnostic');mi=U.load_asset(DEST+'/MI_BedDiagnostic');nodes={n.get_name():n for n in E.get_material_expressions(mat)}
  if mode=='BED_DEPTH':
   G=N.module('build_forest_floor_materials').Graph;node=G(mat).custom('Diagnostic world bed depth','return max(-P.z,0)/2000;',dict(P=nodes['MaterialExpressionWorldPosition_0']),1)
  elif mode=='BED_VERTEX':node=nodes['MaterialExpressionVertexColor_0']
  else:node=nodes['MaterialExpressionMultiply_16'];E.set_material_instance_scalar_parameter_value(mi,'SandCavityAmount',0.)
  assert E.connect_material_property(node,'',U.MaterialProperty.MP_EMISSIVE_COLOR);assert not list(E.recompile_material(mat));E.update_material_instance(mi);r['result']='BED_INPUT_DIAGNOSTIC_SET'
 elif mode=='RESTORE_BEDS':
  assert s.get('bed_trial')
  for row in s['beds']:U.find_object(None,row['component']).set_material(0,U.load_asset(row['material']));s['bindings'].pop(row['component'])
  s['bed_trial']=False;r['result']='FIVE_ORIGINAL_BED_MATERIALS_RESTORED'
 elif mode in ['VIEW_UNLIT','VIEW_LIT']:
  U.SystemLibrary.execute_console_command(world,'viewmode '+('unlit' if mode=='VIEW_UNLIT' else 'lit'));s['unlit']=mode=='VIEW_UNLIT';r['result']='EDITOR_SHADING_DIAGNOSTIC_SET'
 elif mode in ['HIDE_WATER','SHOW_WATER']:
  a=U.find_object(None,s['water']['actor'])
  if mode=='HIDE_WATER':
   assert not s.get('water_hidden');s['water_hidden_before']=a.is_temporarily_hidden_in_editor();assert not s['water_hidden_before'];a.set_is_temporarily_hidden_in_editor(True);s['water_hidden']=True
  else:
   assert s.get('water_hidden');a.set_is_temporarily_hidden_in_editor(s['water_hidden_before']);s['water_hidden']=False
  r.update(result='EDITOR_ONLY_WATER_VISIBILITY_DIAGNOSTIC',hidden=a.is_temporarily_hidden_in_editor())
 elif mode.startswith('POSE_'):
  v=read(H/'views.json')[mode[5:].lower()];p=v['position_cm'];d=[b-a for a,b in zip(p,v['target_cm'])];rot=U.Rotator(math.degrees(math.atan2(d[2],math.hypot(d[0],d[1]))),math.degrees(math.atan2(d[1],d[0])),0);ed.set_level_viewport_camera_info(U.Vector(*p),rot);level.editor_set_game_view(True);actors.clear_actor_selection_set();r['result']='HOME_DEPTH_CAMERA_SET'
 elif mode=='DISCARD_DIAGNOSTICS':
  assert not s.get('forced') and not s.get('bindings') and not s.get('water_hidden') and not s.get('bed_trial') and not s.get('unlit');verify(s,O.observe(U,V))
  paths=[DEST+'/'+n for n in ['MI_HomeDepth01','MI_BedDiagnostic','M_HomeDepth01','M_BedDiagnostic','T_HomeBathymetry01']]
  for path in paths:
   assert not any(path in str(c.get('materials',[])) for a in O.observe(U,V)['actors'].values() for c in a['components'].values())
   assert U.EditorAssetLibrary.delete_asset(path)
  assert level.load_level(N.MAP);verify(s,O.observe(U,V));N.clean_world();s['diagnostics_discarded']=True;r['result']='REJECTED_DIAGNOSTIC_ASSETS_DISCARDED_AND_ORIGINAL_MAP_RELOADED'
 elif mode=='CLOSE_READONLY':
  assert not s.get('forced') and not s.get('bindings');verify(s,O.observe(U,V));N.clean_world();ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);actors.clear_actor_selection_set();r['result']='READ_ONLY_DEPTH_SESSION_CLOSED';N.write(H/(run_id+'.json'),r);U.SystemLibrary.execute_console_command(world,'QUIT_EDITOR');return json.dumps(r)
 else:raise ValueError(mode)
 verify(s,O.observe(U,V));N.write(H/(run_id+'.json'),r);return json.dumps(r)
