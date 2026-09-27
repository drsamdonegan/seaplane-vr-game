"""Serial native diagnosis of the existing upper soil/cliff rim."""
from pathlib import Path
import os,json,gzip,copy,math,runpy,traceback
H=Path(__file__).parent;KEY='_aaa232_soil_rim';DEST='/Game/SeaplaneVR/Islands/HomeSoilRim_V1'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def stable(w):return runpy.run_path(str(H.with_name('two-island-art-v001')/'native.py'))['stable_world'](w)
def verify(s,w):
 expected=copy.deepcopy(s['before'])
 for row in s.get('materials',[]):
  for key in ['materials','override_materials']:expected['actors'][row['actor']]['components'][row['component']][key][row['slot']]=row['new']
 for ap in s.get('hidden_trees',[]):
  expected['actors'][ap]['hidden']=True
  for c in expected['actors'][ap]['components'].values():
   if 'observable_render_eligible' in c:c['observable_render_eligible']=False
 for ap,cp in s.get('unshadowed',[]):expected['actors'][ap]['components'][cp]['cast_shadow']=False
 assert stable(w)==stable(expected),'Unexpected scene change'
def main(N,mode,run_id):
 try:return operate(N,mode,run_id)
 except Exception:
  r=dict(mode=mode,error=traceback.format_exc());N.write(H/(run_id+'-failure.json'),r);return json.dumps(r)
def operate(N,mode,run_id):
 assert not (H/'native-slot-release.json').exists(),'H232 closed'
 U=N.U;E=U.MaterialEditingLibrary;assert os.getpid()==read(H/'editor-owner.json')['pid'];world=N.clean_world(mode=='OPEN');O=N.module('assign_production_cockpit');V=N.module('make_navigation_scene');ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);actors=U.get_editor_subsystem(U.EditorActorSubsystem);s=getattr(U,KEY,None);r=dict(mode=mode,pid=os.getpid())
 if mode=='OPEN':
  assert s is None;w=O.observe(U,V);assert stable(w)==stable(json.loads(gzip.decompress((H/'world-baseline.json.gz').read_bytes())));targets=[];bindings=[]
  for ap,a in w['actors'].items():
   for cp,c in a['components'].items():
    if '/HomeCliffJoin_V1/SM_HomeUpperJoin02.' not in (c.get('mesh') or ''):continue
    bindings.append(dict(key='upper',actor=ap,component=cp,label=a['label'],mesh=c['mesh'],transform=c['world_transform'],materials=c['materials']))
    if not c.get('observable_render_eligible'):continue
    assert len(c['override_materials'])==len(c['materials'])==2
    for j,m in enumerate(c['materials']):targets.append(dict(actor=ap,component=cp,slot=j,old=m))
  assert len(bindings)==3 and len(targets)==2;N.write(H/'bindings.json',bindings);W=N.module('new_island_water_native');graphs=[]
  for row in targets:
   mi=U.load_asset(row['old']);parent=mi.get_editor_property('parent');sig,graph=W.graph_proof(N,parent);graphs.append(dict(instance=mi.get_path_name(),parent=parent.get_path_name(),signature=sig,graph=graph,two_sided=parent.get_editor_property('two_sided'),blend_mode=str(parent.get_editor_property('blend_mode'))))
  N.write(H/'material-inspection.json',graphs);s=dict(before=w,camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view(),targets=targets,materials=[],owned_assets=[]);setattr(U,KEY,s);r.update(result='H231_SOIL_CLIFF_RIM_INSPECTED',actors=len(w['actors']),targets=targets)
 elif mode=='REFRESH':U.SystemLibrary.execute_console_command(world,'ModelContextProtocol.RefreshTools');r['result']='REFRESHED_RECONNECT_CLIENT'
 elif mode=='CLAY':
  assert not s['materials'];verify(s,O.observe(U,V));path=DEST+'/M_SoilRimClay01';assert not U.EditorAssetLibrary.does_asset_exist(path);m=U.AssetToolsHelpers.get_asset_tools().create_asset('M_SoilRimClay01',DEST,U.Material,U.MaterialFactoryNew());assert m;colour=E.create_material_expression(m,U.MaterialExpressionConstant3Vector);colour.set_editor_property('constant',U.LinearColor(.38,.36,.32,1));rough=E.create_material_expression(m,U.MaterialExpressionConstant);rough.set_editor_property('r',.88);assert E.connect_material_property(colour,'',U.MaterialProperty.MP_BASE_COLOR) and E.connect_material_property(rough,'',U.MaterialProperty.MP_ROUGHNESS);E.recompile_material(m);assert U.EditorAssetLibrary.save_loaded_asset(m,False);s['owned_assets'].append(m.get_path_name());rows=[]
  for row in s['targets']:
   c=U.find_object(None,row['component']);c.get_owner().modify();c.modify();c.set_material(row['slot'],m);rows.append(dict(row,new=m.get_path_name()))
  s['materials']=rows;r.update(result='UNSAVED_SOIL_RIM_CLAY_DIAGNOSIS',geometry_unchanged=True,two_sided=False)
 elif mode=='TWO_SIDED':
  assert s['materials'] and len(s['owned_assets'])==1;verify(s,O.observe(U,V));m=U.load_asset(s['owned_assets'][0]);assert not m.get_editor_property('two_sided');m.set_editor_property('two_sided',True);E.recompile_material(m);assert U.EditorAssetLibrary.save_loaded_asset(m,False);r.update(result='OWNED_CLAY_BACKFACE_DIAGNOSIS',two_sided=True)
 elif mode=='RESTORE':
  assert s['materials'] or s.get('hidden_trees') or s.get('unshadowed');verify(s,O.observe(U,V));assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);s['materials']=[];s['hidden_trees']=[];s['unshadowed']=[];r['result']='SAVED_H231_RESTORED'
 elif mode=='NO_TREE_SHADOWS':
  verify(s,O.observe(U,V));assert not s.get('unshadowed');s['unshadowed']=[]
  for ap,a in s['before']['actors'].items():
   if not a['label'].startswith('NAV_Veg_'):continue
   for cp,c in a['components'].items():
    if c.get('observable_render_eligible') and c.get('cast_shadow'):U.find_object(None,cp).set_cast_shadow(False);s['unshadowed'].append((ap,cp))
  r.update(result='UNSAVED_TREE_SHADOW_DIAGNOSIS',components=len(s['unshadowed']))
 elif mode=='ROOT_INPUTS':
  verify(s,O.observe(U,V));assert not s['materials'] and not s.get('hidden_trees') and not s.get('unshadowed');groups=[];meshes={};materials={};W=N.module('new_island_water_native')
  for ap,a in s['before']['actors'].items():
   if not a['label'].startswith(('NAV_Veg_SM_Veg_broadleaf','HomeArt_CoastalTrees_')):continue
   for cp,c in a['components'].items():
    if not c.get('observable_render_eligible') or not c.get('mesh'):continue
    mat=U.load_asset(c['materials'][0]);assert '/HomeRootContacts_V2/' in mat.get_path_name();mesh=U.load_asset(c['mesh']);groups.append(dict(actor=ap,component=cp,label=a['label'],mesh=c['mesh'],material=mat.get_path_name(),slot=0))
    if mat.get_path_name() not in materials:
     sig,graph=W.graph_proof(N,mat);materials[mat.get_path_name()]=dict(signature=sig,graph=graph)
    if c['mesh'] not in meshes:
     rows=[]
     for lod in range(mesh.get_num_lods()):
      sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem)
      for section in range(mesh.get_num_sections(lod)):
       if sub.get_lod_material_slot(mesh,lod,section)!=0:continue
       q=U.ProceduralMeshLibrary.get_section_from_static_mesh(mesh,lod,section);rows.append(dict(lod=lod,section=section,slot=0,vertices=[N.xyz(v) for v in q[0]],triangles=list(q[1]),uvs=[[v.x,v.y] for v in q[3]]))
     p=H/(mesh.get_name()+'-roots.json.gz');p.write_bytes(gzip.compress(json.dumps(rows).encode(),mtime=0));meshes[c['mesh']]=dict(file=p.name,sha256=N.sha(p))
  N.write(H/'root-inputs.json',dict(groups=groups,meshes=meshes,materials=materials));r.update(result='CURRENT_HOME_ROOT_CHARTS_INSPECTED',groups=len(groups),meshes=len(meshes),materials=len(materials))
 elif mode=='MASK_PREVIEW':
  verify(s,O.observe(U,V));assert not s['materials'] and not s['owned_assets'];proposal=read(H/'root-mask-proposal.json');inputs=read(H/'root-inputs.json');lookup={};graphs={};W=N.module('new_island_water_native')
  for i,old in enumerate(proposal['materials']):
   mat=U.load_asset(old);sig,graph=W.graph_proof(N,mat);assert sig==inputs['materials'][old]['signature'];dest=DEST+'/M_HomeRootClean%02d'%(i+1);assert not U.EditorAssetLibrary.does_asset_exist(dest);clone=U.EditorAssetLibrary.duplicate_asset(old,dest);assert clone;s['owned_assets'].append(clone.get_path_name());lookup[old]=clone.get_path_name();clone.set_editor_property('blend_mode',U.BlendMode.BLEND_MASKED);clone.set_editor_property('opacity_mask_clip_value',.5);uv=E.create_material_expression(clone,U.MaterialExpressionTextureCoordinate);uv.set_editor_property('coordinate_index',0);p=U.find_object(None,clone.get_path_name()+':MaterialExpressionVertexInterpolator_0');assert p;mask=E.create_material_expression(clone,U.MaterialExpressionCustom);mask.set_editor_property('description','H232 Remove protruding scanned ground charts');mask.set_editor_property('output_type',U.CustomMaterialOutputType.CMOT_FLOAT1);mask.set_editor_property('code',proposal['code']);pins=[]
   for name in ['UV','P']:
    q=U.CustomInput();q.set_editor_property('input_name',U.Name(name));pins.append(q)
   mask.set_editor_property('inputs',pins);assert E.connect_material_expressions(uv,'',mask,'UV') and E.connect_material_expressions(p,'PS',mask,'P') and E.connect_material_property(mask,'',U.MaterialProperty.MP_OPACITY_MASK);E.recompile_material(clone);assert U.EditorAssetLibrary.save_loaded_asset(clone,False);sig,newgraph=W.graph_proof(N,clone);graphs[clone.get_path_name()]=dict(original=old,signature=sig,graph=newgraph)
  for row in proposal['groups']:
   c=U.find_object(None,row['component']);assert c.get_material(0).get_path_name()==row['material'];c.get_owner().modify();c.modify();c.set_material(0,U.load_asset(lookup[row['material']]));s['materials'].append(dict(actor=row['actor'],component=row['component'],slot=0,old=row['material'],new=lookup[row['material']]))
  N.write(H/'root-mask-graphs.json',graphs);N.write(H/'root-mask-bindings.json',s['materials']);r.update(result='UNSAVED_ROOT_SKIRT_MASK_PREVIEW',materials=len(lookup),bindings=len(s['materials']))
 elif mode=='CLOSE_STUDY':
  assert not s['materials'] and not s.get('hidden_trees') and not s.get('unshadowed');verify(s,O.observe(U,V));N.clean_world();assert len(s['owned_assets'])==5;packages={}
  for p in s['owned_assets']:
   rel='unreal/SeaplaneVR/Content/'+p[6:].split('.')[0]+'.uasset';packages[rel]=N.sha(N.ROOT/rel)
  N.write(H/'root-mask-assets.json',packages);ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);r.update(result='ROOT_MASK_STUDY_CLOSED_MAP_RESTORED',packages=packages);N.write(H/(run_id+'.json'),r);U.SystemLibrary.execute_console_command(world,'QUIT_EDITOR');return json.dumps(r)
 elif mode=='REAPPLY':
  verify(s,O.observe(U,V));assert not s['materials'];source=read(H/'source-manifest.json');assert N.sha(Path(source['source']))==source['sha256'];assert read(H/'root-mask-verification.json')['result']=='ROOT_MASK_GRAPH_PRESERVATION_PASS'
  for p,digest in read(H/'root-mask-assets.json').items():assert N.sha(N.ROOT/p)==digest
  for row in read(H/'root-mask-bindings.json'):
   c=U.find_object(None,row['component']);assert c.get_material(row['slot']).get_path_name()==row['old'];c.get_owner().modify();c.modify();c.set_material(row['slot'],U.load_asset(row['new']));s['materials'].append(row)
  s['owned_assets']=list(read(H/'root-mask-graphs.json'));r.update(result='SOURCE_BACKED_ROOT_MASK_APPLIED',bindings=len(s['materials']))
 elif mode=='SAVE':
  assert len(s['materials'])==21 and len(s['owned_assets'])==5;assert read(H/'visual-review.json')['native_accepted_for_delivery'];source=read(H/'source-manifest.json');assert N.sha(Path(source['source']))==source['sha256'];before=O.observe(U,V);verify(s,before);assert U.EditorLoadingAndSavingUtils.save_map(world,N.MAP) and U.EditorLoadingAndSavingUtils.load_map(N.MAP);after=O.observe(U,V);assert stable(before)==stable(after);N.clean_world();s['saved']=True;s['after']=after;(H/'world-after.json.gz').write_bytes(gzip.compress(json.dumps(after).encode(),mtime=0));packages=read(H/'root-mask-assets.json')
  for p,digest in packages.items():assert N.sha(N.ROOT/p)==digest
  r.update(result='HOME_ROOT_MASK_SAVED_REOPENED',map_sha256=N.sha(N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap'),packages=packages,source_blends={Path(source['source']).name:source['sha256']},actor_count=len(after['actors']),changed_material_bindings=21,all_other_scene_fields_exact=True,flight_tests=False);N.write(H/'saved-manifest.json',r)
 elif mode=='CLOSE_SAVED':
  assert s.get('saved') and stable(O.observe(U,V))==stable(s['after']);N.clean_world();ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);r['result']='SAVED_SOIL_RIM_SESSION_CLOSED';N.write(H/(run_id+'.json'),r);U.SystemLibrary.execute_console_command(world,'QUIT_EDITOR');return json.dumps(r)
 elif mode=='HIDE_TREES':
  verify(s,O.observe(U,V));assert not s.get('hidden_trees');s['hidden_trees']=[]
  for ap,a in s['before']['actors'].items():
   if not a['label'].startswith('NAV_Veg_') or not any(c.get('observable_render_eligible') for c in a['components'].values()):continue
   actor=U.find_object(None,ap);actor.set_actor_hidden_in_game(True);s['hidden_trees'].append(ap)
  r.update(result='UNSAVED_MATURE_TREE_ISOLATION',hidden=len(s['hidden_trees']))
 elif mode=='REMOVE_DIAGNOSTIC':
  assert not s['materials'];verify(s,O.observe(U,V));assert s['owned_assets']==[DEST+'/M_SoilRimClay01.M_SoilRimClay01']
  for p in s['owned_assets']:assert U.EditorAssetLibrary.delete_asset(p)
  s['owned_assets']=[];r['result']='OWNED_CLAY_MATERIAL_REMOVED'
 elif mode.startswith('POSE_'):
  v=read(H/'views.json')[mode[5:].lower()];p=v['position_cm'];d=[b-a for a,b in zip(p,v['target_cm'])];ed.set_level_viewport_camera_info(U.Vector(*p),U.Rotator(math.degrees(math.atan2(d[2],math.hypot(d[0],d[1]))),math.degrees(math.atan2(d[1],d[0])),0));level.editor_set_game_view(True);actors.clear_actor_selection_set();r['result']='SOIL_RIM_CAMERA_SET'
 elif mode=='CLOSE_READONLY':
  assert not s['materials'] and not s['owned_assets'] and not s.get('hidden_trees');verify(s,O.observe(U,V));N.clean_world();ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);r['result']='SOIL_RIM_DIAGNOSIS_CLOSED';N.write(H/(run_id+'.json'),r);U.SystemLibrary.execute_console_command(world,'QUIT_EDITOR');return json.dumps(r)
 else:raise ValueError(mode)
 if s:verify(s,O.observe(U,V))
 N.write(H/(run_id+'.json'),r);return json.dumps(r)
