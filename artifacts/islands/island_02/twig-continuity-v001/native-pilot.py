"""Bounded serial MCP foliage diagnosis; preserve the saved ShelfFairing world."""
from pathlib import Path
import os,json,gzip,copy,traceback,array,runpy
H=Path(__file__).parent;P=H.with_name('shelf-transition-v001');KEY='_island02_twig_continuity1'

def main(N,mode,run_id):
 U=N.U;V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit');R=N.module('probe_production_water');W=N.module('new_island_water_native');ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem);observe=lambda:O.observe(U,V);s=getattr(U,KEY,None)
 if mode in ('MOTION_STATUS','MOTION_CANCEL'):
  assert s and s.get('motion',{}).get('run_id')==run_id
  if mode.endswith('CANCEL') and s['motion']['active']:s['motion']['finish']('Explicit cancellation')
  return json.dumps(s['motion']['record'])
 assert not s or not s.get('motion',{}).get('active')
 out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False);(out/'executed-helper.py').write_bytes(Path(__file__).read_bytes());r=dict(result='FAIL',mode=mode,pid=os.getpid(),whole_goal_accepted=False)
 proof=json.loads((P/'saved-manifest.json').read_text());content=N.ROOT/'unreal/SeaplaneVR/Content'
 def verify():
  N.clean_world(False);V.C.equal(observe(),s['after'],'Only declared twig diagnostic');assert N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1.umap')==s.get('saved_map_sha',proof['map_sha256']);assert N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1_BuiltData.uasset')==proof['built_data_sha256']
 def preserve_bounds(original,mesh):
  a=original.get_bounds();b=mesh.get_bounds();before=R.encode(b);lo=[x-y for x,y in zip(N.xyz(a.origin),N.xyz(a.box_extent))];hi=[x+y for x,y in zip(N.xyz(a.origin),N.xyz(a.box_extent))];blo=[x-y for x,y in zip(N.xyz(b.origin),N.xyz(b.box_extent))];bhi=[x+y for x,y in zip(N.xyz(b.origin),N.xyz(b.box_extent))];positive=N.xyz(mesh.get_editor_property('positive_bounds_extension'));negative=N.xyz(mesh.get_editor_property('negative_bounds_extension'));delta_positive=[max(0,x-y) for x,y in zip(hi,bhi)];delta_negative=[max(0,x-y) for x,y in zip(blo,lo)];assert max(delta_positive+delta_negative)<5
  if max(delta_positive+delta_negative)>1e-7:
   mesh.set_editor_property('positive_bounds_extension',U.Vector(*[x+y for x,y in zip(positive,delta_positive)]));mesh.set_editor_property('negative_bounds_extension',U.Vector(*[x+y for x,y in zip(negative,delta_negative)]))
  return dict(before=before,after=R.encode(mesh.get_bounds()),positive_extension_delta_cm=delta_positive,negative_extension_delta_cm=delta_negative,scope='Restore original culling/LOD bounds when a removed orphan defined an extreme. No inflated bounds beyond original tree envelope.')
 try:
  if mode=='LOAD_SAVED':
   assert not s;N.clean_world();saved=json.loads((H/'saved-candidate.json').read_text());world=observe();V.C.equal(world,json.loads(gzip.decompress((H/'world-candidate.json.gz').read_bytes())),'Fresh saved twig world');s=dict(pid=os.getpid(),before=json.loads(gzip.decompress((H/'world-before.json.gz').read_bytes())),after=world,camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view(),groups=json.loads((H/'groups.json').read_text()),materials=json.loads((H/'materials.json').read_text()),selected='SELECT_ALL',saved=True,saved_map_sha=saved['map_sha256']);setattr(U,KEY,s);verify()
   for path,digest in saved['new_packages'].items():assert N.sha(content/path)==digest,path
   r.update(runpy.run_path(str(H/'scope-proof.py'))['verify'](N,s,H));r.update(saved,result='TWIG_FRESH_EDITOR_VERIFIED',pid=os.getpid(),save_pid=saved['pid']);N.write(H/'saved-manifest.json',r)
  elif mode=='LOAD_BASELINE':
   assert not s;N.clean_world();world=observe();V.C.equal(world,json.loads(gzip.decompress((H/'world-before.json.gz').read_bytes())),'Fresh exact foliage baseline');s=dict(pid=os.getpid(),before=world,after=copy.deepcopy(world),camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view(),groups=json.loads((H/'groups.json').read_text()),materials=json.loads((H/'materials.json').read_text()),selected='Original');setattr(U,KEY,s);verify();r.update(result='TWIG_BASELINE_REOPENED',actors=593)
  elif mode=='INSPECT':
   assert not s;N.clean_world();world=observe();V.C.equal(world,json.loads(gzip.decompress((P/'world-candidate.json.gz').read_bytes())),'Saved ShelfFairing01');s=dict(pid=os.getpid(),before=world,after=copy.deepcopy(world),camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view(),groups=[],materials={},selected='Original');setattr(U,KEY,s)
   for actor,a in world['actors'].items():
    if not a['label'].startswith('Island02_Canopy_'):continue
    for path,c in a['components'].items():
     if not c.get('instance_count'):continue
     live=U.find_object(None,path);mesh=live.static_mesh;s['groups'].append(dict(actor=actor,component=path,label=a['label'],count=c['instance_count'],mesh=c['mesh'],materials=c['materials'],overrides=c['override_materials'],triangles=[mesh.get_num_triangles(i) for i in range(mesh.get_num_lods())],screens=list(sub.get_lod_screen_sizes(mesh)),forced_lod=live.get_editor_property('forced_lod_model'),custom=list(live.get_editor_property('per_instance_sm_custom_data')),lod_distance=live.get_lod_distance_scale()))
     for mat in c['materials']:
      if mat not in s['materials']:
       obj=U.load_asset(mat);parent=obj.get_editor_property('parent') if isinstance(obj,U.MaterialInstanceConstant) else obj;sig,graph=W.graph_proof(N,parent);s['materials'][mat]=dict(signature=sig,graph=graph)
   N.write(H/'groups.json',s['groups']);N.write(H/'materials.json',s['materials']);(H/'world-before.json.gz').write_bytes(gzip.compress(json.dumps(world).encode(),mtime=0));verify();r.update(result='TWIG_CONTINUITY_INSPECTED',groups=len(s['groups']),plants=sum(x['count'] for x in s['groups']),actors=len(world['actors']));N.write(H/'inspection.json',r)
  else:
   assert s and s['pid']==os.getpid();verify()
   if mode=='CHECK_BASELINE':
    assert s['selected']=='Original';verify();r.update(result='TWIG_BASELINE_CONFIRMED')
   elif mode.startswith('RESTORE_BOUNDS_'):
    name=mode.removeprefix('RESTORE_BOUNDS_');spec=next(x for x in json.loads((H/'variants.json').read_text())['variants'] if x['name']==name);old=U.load_asset(spec['old_mesh']);mesh=U.load_asset('/Game/SeaplaneVR/Islands/Island02/TwigContinuity_V1Trial/'+spec['new_name']);record=json.loads((H/name/'native-import.json').read_text());assert s['selected']=='Original';change=preserve_bounds(old,mesh);assert U.EditorAssetLibrary.save_loaded_asset(mesh,False);record.update(imported_bounds_before_restoration=record['bounds'],bounds=R.encode(mesh.get_bounds()),bounds_restoration=change);N.write(H/name/'native-import.json',record);r.update(result='TWIG_ORIGINAL_BOUNDS_RESTORED',change=change);verify()
   elif mode=='MOTION_START':return runpy.run_path(str(H/'motion.py'))['start'](N,s,out,run_id,observe)
   elif mode=='SCOPE_PROOF':r.update(runpy.run_path(str(H/'scope-proof.py'))['verify'](N,s,H))
   elif mode=='SAVE':
    assert s['selected']=='SELECT_ALL' and not s.get('saved');assert json.loads((H/'visual-review.json').read_text())['decision']=='retain_working_revision';r.update(runpy.run_path(str(H/'scope-proof.py'))['verify'](N,s,H));mapfile=content/'SeaplaneVR/Maps/L_IslandJourney_V1.umap';backup=H/'JourneyBeforeTwigContinuity.umap.rollback';assert not backup.exists();backup.write_bytes(mapfile.read_bytes());assert N.sha(backup)==proof['map_sha256'];assert level.save_current_level();N.clean_world();specs=json.loads((H/'variants.json').read_text())['variants'];folder=content/'SeaplaneVR/Islands/Island02/TwigContinuity_V1Trial';saved=dict(result='TWIG_SAVED_REOPEN_REQUIRED',pid=os.getpid(),map=N.MAP,map_sha256=N.sha(mapfile),prior_map_sha256=proof['map_sha256'],built_data_sha256=proof['built_data_sha256'],source_sha256=proof['source_sha256'],source_file=proof['source_file'],tree_source_sha256=proof['tree_source_sha256'],tree_derivatives={str(H/x['name']/'DriftwoodCove_TwigContinuity01.blend'):N.sha(H/x['name']/'DriftwoodCove_TwigContinuity01.blend') for x in specs},actors=593,plants=1162,new_packages={(folder/(x['new_name']+'.uasset')).relative_to(content).as_posix():N.sha(folder/(x['new_name']+'.uasset')) for x in specs});s.update(saved=True,saved_map_sha=saved['map_sha256']);verify();N.write(H/'saved-candidate.json',saved);r.update(saved)
   elif mode.startswith('IMPORT_'):
    name=mode.removeprefix('IMPORT_');spec=next(x for x in json.loads((H/'variants.json').read_text())['variants'] if x['name']==name);dest='/Game/SeaplaneVR/Islands/Island02/TwigContinuity_V1Trial/'+spec['new_name'];assert not U.EditorAssetLibrary.does_asset_exist(dest);original=U.load_asset(spec['old_mesh']);group=next(g for g in s['groups'] if g['mesh']==spec['old_mesh']);export=json.loads((H/name/'export-1/manifest.json').read_text());assert N.sha(H/name/'DriftwoodCove_TwigContinuity01.blend')==export['blend_sha256'];metadata=dict(bounds=R.encode(original.get_bounds()),positive=N.xyz(original.get_editor_property('positive_bounds_extension')),negative=N.xyz(original.get_editor_property('negative_bounds_extension')),screens=list(sub.get_lod_screen_sizes(original)),defaults=[m.get_path_name() if m else None for m in original.get_materials()] if hasattr(original,'get_materials') else [original.get_material(i).get_path_name() if original.get_material(i) else None for i in range(len(original.get_editor_property('static_materials')))],build=[R.encode(sub.get_lod_build_settings(original,i)) for i in range(4)],body={k:R.encode(original.get_editor_property('body_setup').get_editor_property(k)) for k in ('collision_trace_flag','double_sided_geometry')});N.write(out/'original-metadata.json',metadata)
    mesh=U.EditorAssetLibrary.duplicate_asset(spec['old_mesh'],dest);assert mesh;N.module('import_navigation_runtime').common.enable_interchange_fbx()
    for row in export['rows']:
     assert N.sha(N.ROOT/row['fbx'])==row['fbx_sha256'];assert sub.import_lod(mesh,row['lod'],str(N.ROOT/row['fbx']))==row['lod']
    assert len(mesh.get_editor_property('static_materials'))==4
    for i in range(4):
     mesh.set_material(i,original.get_material(i));sub.set_lod_build_settings(mesh,i,sub.get_lod_build_settings(original,i))
     for sec in range(mesh.get_num_sections(i)):sub.enable_section_collision(mesh,False,i,sec)
    assert sub.set_lod_screen_sizes(mesh,metadata['screens']);bounds_restoration=preserve_bounds(original,mesh);assert U.EditorAssetLibrary.save_loaded_asset(mesh,False);assert [mesh.get_num_triangles(i) for i in range(4)]==[258427,9891,8116,8116]
    rows=[]
    for lod in range(4):
     sections=[]
     for i in range(mesh.get_num_sections(lod)):
      data=U.ProceduralMeshLibrary.get_section_from_static_mesh(mesh,lod,i);files={};slot=sub.get_lod_material_slot(mesh,lod,i)
      for key,typ,values in [('positions','f',(x for p in data[0] for x in (p.x,p.y,p.z))),('normals','f',(x for p in data[2] for x in (p.x,p.y,p.z))),('uvs','f',(x for p in data[3] for x in (p.x,p.y))),('indices','I',data[1])]:
       file=out/f'lod{lod}-section{i}-{key}.bin';payload=array.array(typ,values)
       with file.open('wb') as stream:payload.tofile(stream)
       files[key]=dict(path=str(file),sha256=N.sha(file))
      sections.append(dict(section=i,slot=slot,vertices=len(data[0]),triangles=len(data[1])//3,files=files,collision=sub.is_section_collision_enabled(mesh,lod,i)))
     rows.append(dict(lod=lod,sections=sections))
    r.update(result='TWIG_VARIANT_IMPORTED_UNASSIGNED',name=name,mesh=mesh.get_path_name(),rows=rows,metadata_before=metadata,bounds_restoration=bounds_restoration,bounds=R.encode(mesh.get_bounds()),build_after=[R.encode(sub.get_lod_build_settings(mesh,i)) for i in range(4)],screens=list(sub.get_lod_screen_sizes(mesh)));N.write(H/name/'native-import.json',r);verify()
   elif mode in ('SELECT_PILOT','SELECT_ALL'):
    specs=json.loads((H/'variants.json').read_text())['variants'];selected=specs if mode=='SELECT_ALL' else [x for x in specs if x['name'] in ('SM_Island02_Crown_A01','SM_Island02_Crown_B04')];expected=copy.deepcopy(s['before'])
    for spec in selected:
     assert json.loads((H/spec['name']/'native-verification.json').read_text())['result']=='TWIG_SOURCE_NATIVE_PASS';dest='/Game/SeaplaneVR/Islands/Island02/TwigContinuity_V1Trial/'+spec['new_name'];c=U.find_object(None,spec['component']);c.get_owner().modify();c.modify();mesh=U.load_asset(dest)
     if c.static_mesh!=mesh:assert c.set_static_mesh(mesh)
     expected['actors'][spec['actor']]['components'][spec['component']]['mesh']=mesh.get_path_name()
    s.update(after=expected,selected=mode);verify();r.update(result='TWIG_VARIANTS_SELECTED',groups=len(selected),plants=sum(x['instances'] for x in selected));(H/'world-candidate.json.gz').write_bytes(gzip.compress(json.dumps(observe()).encode(),mtime=0))
   elif mode=='RESTORE':
    assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);N.clean_world();V.C.equal(observe(),s['before'],'Exact original map restored');s.update(after=copy.deepcopy(s['before']),selected='Original');verify();r.update(result='TWIG_BASELINE_RESTORED')
   elif mode.startswith('VIEW_'):
    p=json.loads((H.with_name('massing-v035')/'runtime-config.json').read_text());views=json.loads((N.ROOT/'scripts/game/new_island_art_views.json').read_text())['views'];views.update(canopy_detail=dict(position=[77,196,72],target=[65,224,48]),leaf_close=dict(position=[72,198,53],target=[65,204,53]));p['review_cameras_local_m']=views;name={'VIEW_LEAF':'leaf_close','VIEW_CANOPY':'canopy_detail','VIEW_AERIAL':'whole_island'}[mode];r.update(N.capture_view(p,out,name));r['camera']=views[name]
   elif mode.startswith('DUMP_CROWN_'):
    lod=int(mode.rsplit('_',1)[1]);assert lod in range(4);mesh=U.load_asset(s['groups'][0]['mesh']);sections=[]
    for i in range(mesh.get_num_sections(lod)):
     data=U.ProceduralMeshLibrary.get_section_from_static_mesh(mesh,lod,i);slot=sub.get_lod_material_slot(mesh,lod,i);files={}
     for name,typ,values in [('positions','f',(x for p in data[0] for x in (p.x,p.y,p.z))),('normals','f',(x for p in data[2] for x in (p.x,p.y,p.z))),('uvs','f',(x for p in data[3] for x in (p.x,p.y))),('indices','I',data[1])]:
      file=out/f'{i}-{name}.bin';payload=array.array(typ,values)
      with file.open('wb') as f:payload.tofile(f)
      files[name]=dict(path=str(file),sha256=N.sha(file))
     sections.append(dict(section=i,slot=slot,vertices=len(data[0]),triangles=len(data[1])//3,files=files,collision=sub.is_section_collision_enabled(mesh,lod,i)))
    r.update(result='TWIG_CROWN_DUMPED',mesh=mesh.get_path_name(),lod=lod,sections=sections);N.write(H/f'native-crown-lod{lod}.json',r)
   elif mode=='CLOSE':
    assert s['selected']=='Original' or s.get('saved');assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);N.clean_world();verify();ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);r.update(result='TWIG_DIAGNOSTIC_CLOSED',saved_map_exact=True);N.write(out/'result.json',r);U.SystemLibrary.execute_console_command(ed.get_editor_world(),'QUIT_EDITOR');return json.dumps(r)
   else:raise ValueError(mode)
  N.write(out/'result.json',r);return json.dumps(r)
 except Exception:r['error']=traceback.format_exc();N.write(out/'result.json',r);raise
