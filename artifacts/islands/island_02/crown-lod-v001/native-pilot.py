"""Serial Unreal MCP study of the remaining individual-leaf distant crown."""
from pathlib import Path
import os,json,gzip,traceback,runpy,copy
H=Path(__file__).parent;P=H.with_name('leaf-polish-v001');KEY='_island02_crown_lod1'
LABEL='Island02_Canopy_SM_Veg_broadleaf_a_00'
DEST='/Game/SeaplaneVR/Islands/Island02/CrownLOD_V1Trial/SM_Island02_CrownLOD01'

def main(N,mode,run_id):
 U=N.U;V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit');F=N.module('place_foliage_rollout');R=N.module('probe_production_water');E=U.MaterialEditingLibrary;observe=lambda:O.observe(U,V)
 ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem);s=getattr(U,KEY,None)
 def extras():
  expected=json.loads((P/'surface-fields-verified.json').read_text());fields=dict(lights={},canopy={})
  for a in U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors():
   for c in a.get_components_by_class(U.LightComponentBase):
    key=a.get_actor_label()+'/'+c.get_name();fields['lights'][key]={k:R.encode(c.get_editor_property(k)) for k in expected['lights'][key]}
   if a.get_actor_label().startswith('Island02_Canopy_'):
    c=F.live_hism(a);fields['canopy'][a.get_actor_label()]=dict(custom=list(c.get_editor_property('per_instance_sm_custom_data')),floats=c.get_editor_property('num_custom_data_floats'),lod=c.get_lod_distance_scale(),velocity=c.get_editor_property('world_position_offset_writes_velocity'),count=c.get_instance_count())
  mi=U.load_asset('/Game/SeaplaneVR/Islands/Island02/ShoreFinish_V1Trial/MI_ShoreFinish03');fields['beach']={str(n):E.get_material_instance_scalar_parameter_value(mi,n) for n in E.get_scalar_parameter_names(mi)}
  return fields
 def verify():
  assert s and s['pid']==os.getpid() and not level.is_in_play_in_editor();V.C.equal(observe(),s['after'],'Crown study world');V.C.equal(extras(),s['extras'],'Crown protected extras');assert not U.EditorLoadingAndSavingUtils.get_dirty_content_packages()
 if mode in ('PERF_STATUS','PERF_CANCEL','MOTION_STATUS','MOTION_CANCEL'):
  assert s and s.get('motion',{}).get('run_id')==run_id
  if mode.endswith('CANCEL') and s['motion']['active']:s['motion']['finish']('Explicit cancellation')
  return json.dumps(s['motion']['record'])
 assert not s or not s.get('motion',{}).get('active')
 out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False);(out/'executed-helper.py').write_bytes(Path(__file__).read_bytes());r=dict(result='FAIL',mode=mode,pid=os.getpid(),whole_goal_accepted=False)
 try:
  if mode=='INSPECT':
   N.clean_world();assert not s;world=observe();V.C.equal(world,json.loads(gzip.decompress((P/'world-candidate.json.gz').read_bytes())),'Current LeafPolish world');fields=extras();V.C.equal(fields,json.loads((P/'surface-fields-verified.json').read_text()),'Current protected fields');s=dict(pid=os.getpid(),before=world,after=world,extras=fields,camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view());setattr(U,KEY,s)
   a=next(a for a in U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors() if a.get_actor_label()==LABEL);c=F.live_hism(a);s['component']=c.get_path_name();mesh=c.static_mesh
   info=dict(actor=a.get_path_name(),component=c.get_path_name(),mesh=mesh.get_path_name(),count=c.get_instance_count(),triangles=[mesh.get_num_triangles(i) for i in range(mesh.get_num_lods())],screens=list(sub.get_lod_screen_sizes(mesh)),materials=[m.get_path_name() for m in c.get_materials()],visible=c.is_visible(),api={k:getattr(sub,k).__doc__ for k in dir(sub) if any(v in k for v in ('lod_from','import_lod','set_lod_screen'))},bounds=R.encode(mesh.get_bounds()))
   s['inspection']=info;N.write(H/'inspection.json',info);(H/'world-before.json.gz').write_bytes(gzip.compress(json.dumps(world).encode()));N.write(H/'extras-before.json',fields);verify();r.update(result='CROWN_LOD1_INSPECTED',inspection=info)
  elif mode=='RECOVER_PERF_AND_CLOSE':
   assert s and not s.get('motion',{}).get('active');c=U.find_object(None,s['component']);assert c.static_mesh.get_path_name().split('.')[0]==DEST
   for i,m in enumerate(s['inspection']['materials']+['/Game/SeaplaneVR/Islands/Island02/LeafPolish_V1Trial/M_Leaves03.M_Leaves03']):c.set_material(i,U.load_asset(m))
   verify();record=json.loads((P/'saved-manifest.json').read_text());content=N.ROOT/'unreal/SeaplaneVR/Content';assert N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1.umap')==record['map_sha256'];assert N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1_BuiltData.uasset')==record['built_data_sha256'];assert {p.get_path_name() for p in U.EditorLoadingAndSavingUtils.get_dirty_map_packages()}=={N.MAP}
   ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);r.update(result='CROWN_LOD1_TRIAL_DISCARDED_EDITOR_CLOSING',saved_map_exact=True,scope='Candidate mesh saved unassigned. Unsaved map trial discarded; fresh baseline verifies exact poses and clears temporary profiling cvars. Performance cleanup failed on same-mesh return False. No pass claimed.');N.write(out/'result.json',r);U.SystemLibrary.execute_console_command(ed.get_editor_world(),'QUIT_EDITOR');return json.dumps(r)
  elif mode=='INSPECT_BINDING_DELTA':
   actual=observe();expected=copy.deepcopy(s['after']);old=s['before']['actors'][s['inspection']['actor']]['components'][s['component']];now=actual['actors'][s['inspection']['actor']]['components'][s['component']];deltas={k:max(abs(a-b) for x,y in zip(old[k],now[k]) for a,b in zip(x,y)) for k in ('instance_local_transforms','instance_world_transforms') if k in old};N.write(out/'deltas.json',dict(deltas=deltas,before=old,after=now));assert max(deltas.values())<1e-10,deltas
   expected['actors'][s['inspection']['actor']]['components'][s['component']]['instance_transforms_sha256']=now['instance_transforms_sha256'];V.C.equal(actual,expected,'Only sub-1e-10 transform roundtrip and intended binding');s['after']=expected;verify();r.update(result='CROWN_LOD1_BINDING_DELTA_INSPECTED',maximum_pose_roundtrip=deltas,requires_fresh_exact_baseline_before_promotion=True)
  elif mode=='LOAD_SAVED':
   N.clean_world();assert not s;proof=json.loads((H/'saved-candidate.json').read_text());world=observe();V.C.equal(world,json.loads(gzip.decompress((H/'world-candidate.json.gz').read_bytes())),'Fresh saved crown world');fields=extras();V.C.equal(fields,json.loads((H/'extras-before.json').read_text()),'Fresh protected extras');s=dict(pid=os.getpid(),before=json.loads(gzip.decompress((H/'world-before.json.gz').read_bytes())),after=world,extras=fields,camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view(),saved=True,candidate=True,inspection=json.loads((H/'inspection.json').read_text()));s['component']=s['inspection']['component'];setattr(U,KEY,s);verify();content=N.ROOT/'unreal/SeaplaneVR/Content';assert N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1.umap')==proof['map_sha256'];assert N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1_BuiltData.uasset')==proof['built_data_sha256']
   for path,digest in proof['new_packages'].items():assert N.sha(content/path)==digest
   mesh=U.find_object(None,s['component']).static_mesh;assert [mesh.get_num_triangles(i) for i in range(4)]==[258676,10122,8347,8347];assert list(sub.get_lod_screen_sizes(mesh))==s['inspection']['screens'];r.update(proof,result='CROWN_LOD1_FRESH_EDITOR_VERIFIED',mode=mode,pid=os.getpid(),save_pid=proof['pid']);N.write(H/'saved-manifest.json',r)
  else:
   verify()
   if mode in ('PERF_START','MOTION_START'):
    helper=H/('perf.py' if mode=='PERF_START' else 'motion.py');(out/('executed-'+helper.name)).write_bytes(helper.read_bytes());return runpy.run_path(str(helper))['start'](N,s,out,run_id,observe)
   elif mode.startswith('VIEW_'):
    p=json.loads((H.with_name('massing-v035')/'runtime-config.json').read_text());views=json.loads((N.ROOT/'scripts/game/new_island_art_views.json').read_text())['views'];views.update(json.loads((H.with_name('cliff-cage-v063')/'native-config.json').read_text())['camera_overrides']);views['canopy_detail']=dict(position=[77,196,72],target=[65,224,48]);p['review_cameras_local_m']=views;name={'VIEW_CANOPY':'canopy_detail','VIEW_WHOLE':'whole_island','VIEW_OVERHEAD':'lagoon_overhead'}[mode];r.update(N.capture_view(p,out,name));r['view_definition']=views[name]
   elif mode=='IMPORT':
    original=U.load_asset(s['inspection']['mesh']);assert not U.EditorAssetLibrary.does_asset_exist(DEST)
    def collect(mesh,lod,suffix):
     slots=[str(x.get_editor_property('imported_material_slot_name')) for x in mesh.get_editor_property('static_materials')];sections=[]
     for section in range(mesh.get_num_sections(lod)):
      data=U.ProceduralMeshLibrary.get_section_from_static_mesh(mesh,lod,section);slot=sub.get_lod_material_slot(mesh,lod,section);sections.append(dict(slot=slot,role=slots[slot],vertices=[N.xyz(v) for v in data[0]],triangles=list(data[1]),normals=[N.xyz(v) for v in data[2]],uvs=[[v.x,v.y] for v in data[3]],collision=sub.is_section_collision_enabled(mesh,lod,section)))
     path=out/(suffix+'-render.json.gz');path.write_bytes(gzip.compress(json.dumps(sections).encode(),mtime=0));return dict(file=str(path),sha256=N.sha(path),render_triangles=mesh.get_num_triangles(lod),slots=slots,sections=[dict(role=x['role'],triangles=len(x['triangles'])//3,collision=x['collision']) for x in sections])
    before=collect(original,0,'original');N.write(out/'original-readback.json',before)
    mesh=U.EditorAssetLibrary.duplicate_asset(s['inspection']['mesh'],DEST);assert mesh
    source=json.loads((H/'export-1/manifest.json').read_text());assert N.sha(H/'DriftwoodCove_CrownLOD01.blend')==source['blend_sha256'];N.module('import_navigation_runtime').common.enable_interchange_fbx()
    for row in source['rows']:
     assert N.sha(N.ROOT/row['fbx'])==row['fbx_sha256']
     if row['lod']:assert sub.import_lod(mesh,row['lod'],str(N.ROOT/row['fbx']))==row['lod']
    slots=[str(x.get_editor_property('imported_material_slot_name')) for x in mesh.get_editor_property('static_materials')];assert slots==['ClusterBark','IndividualLeaves','ClusterBranches','LeafClusters'],slots
    for i in range(3):mesh.set_material(i,original.get_material(i))
    mesh.set_material(3,U.load_asset('/Game/SeaplaneVR/Islands/Island02/LeafPolish_V1Trial/M_Leaves03'))
    # Keep inherited bounds extensions; extend them only to cover the new far cards.
    box=mesh.get_bounding_box();lo=N.xyz(box.min);hi=N.xyz(box.max);negative=N.xyz(mesh.get_editor_property('negative_bounds_extension'));positive=N.xyz(mesh.get_editor_property('positive_bounds_extension'))
    wanted_lo=[min(x['bounds_unreal_cm'][0][i] for x in source['rows']) for i in range(3)];wanted_hi=[max(x['bounds_unreal_cm'][1][i] for x in source['rows']) for i in range(3)]
    mesh.set_editor_property('negative_bounds_extension',U.Vector(*[negative[i]+max(0,lo[i]-wanted_lo[i]+.05) for i in range(3)]));mesh.set_editor_property('positive_bounds_extension',U.Vector(*[positive[i]+max(0,wanted_hi[i]-hi[i]+.05) for i in range(3)]))
    assert sub.set_lod_screen_sizes(mesh,s['inspection']['screens'])
    for lod in range(1,4):
     settings=sub.get_lod_build_settings(mesh,lod);settings.set_editor_property('use_full_precision_u_vs',True);settings.set_editor_property('generate_lightmap_u_vs',False);settings.set_editor_property('recompute_normals',False);settings.set_editor_property('recompute_tangents',False);sub.set_lod_build_settings(mesh,lod,settings)
     for section in range(mesh.get_num_sections(lod)):sub.enable_section_collision(mesh,False,lod,section)
    assert U.EditorAssetLibrary.save_loaded_asset(mesh,False);after=collect(mesh,0,'candidate');assert before['sha256']==after['sha256'],'Near LOD geometry or material membership changed';rows=[]
    for lod in range(1,4):
     row=collect(mesh,lod,'lod'+str(lod));assert row['render_triangles']==source['rows'][lod]['triangles'];rows.append(row)
    r.update(result='CROWN_LOD1_IMPORTED_UNASSIGNED',mesh=mesh.get_path_name(),original=before,near=after,far=rows,near_geometry_and_membership_exact=True,slots=slots,triangles=[mesh.get_num_triangles(i) for i in range(4)],bounds=R.encode(mesh.get_bounds()));N.write(H/'native-import.json',r);verify()
   elif mode in ('SELECT_CANDIDATE','SELECT_BASELINE'):
    assert json.loads((H/'native-verification.json').read_text())['result']=='CROWN_LOD1_SOURCE_NATIVE_PASS'
    c=U.find_object(None,s['component']);wanted=mode=='SELECT_CANDIDATE';mesh=U.load_asset(DEST if wanted else s['inspection']['mesh']);assert mesh;poses=[c.get_instance_transform(i,True) for i in range(c.get_instance_count())];materials=[U.load_asset(x) for x in s['inspection']['materials']]
    if wanted:materials.append(U.load_asset('/Game/SeaplaneVR/Islands/Island02/LeafPolish_V1Trial/M_Leaves03'))
    c.modify();c.set_editor_property('override_materials',[],notify_mode=U.PropertyAccessChangeNotifyMode.NEVER)
    if c.static_mesh!=mesh:assert c.set_static_mesh(mesh)
    for i,m in enumerate(materials):c.set_material(i,m)
    assert c==U.find_object(None,s['component']);expected=copy.deepcopy(s['before']);item=expected['actors'][s['inspection']['actor']]['components'][s['component']];item['mesh']=mesh.get_path_name();item['materials']=[m.get_path_name() for m in materials];item['override_materials']=item['materials'];s['after']=expected;s['candidate']=wanted;verify();r.update(result='CROWN_LOD1_SELECTED',candidate=wanted)
   elif mode=='SAVE':
    assert s.get('candidate') and not s.get('saved');content=N.ROOT/'unreal/SeaplaneVR/Content';prior=json.loads((P/'saved-manifest.json').read_text());assert N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1.umap')==N.sha(H/'JourneyBeforeCrownLOD.umap.rollback')==prior['map_sha256'];assert {p.get_path_name() for p in U.EditorLoadingAndSavingUtils.get_dirty_map_packages()}=={N.MAP};assert level.save_current_level();N.clean_world();verify();s['saved']=True;r.update(result='CROWN_LOD1_SAVED_REOPEN_REQUIRED',map_sha256=N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1.umap'),built_data_sha256=N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1_BuiltData.uasset'),prior_map_sha256=prior['map_sha256'],source_sha256=prior['source_sha256'],tree_source_sha256=N.sha(H/'DriftwoodCove_CrownLOD01.blend'),new_packages={DEST[6:]+'.uasset':N.sha(content/(DEST[6:]+'.uasset'))},actors=len(s['after']['actors']),plants=sum(x['count'] for x in s['extras']['canopy'].values()),modified_group_instances=31);assert r['built_data_sha256']==prior['built_data_sha256'];N.write(H/'saved-candidate.json',r);(H/'world-candidate.json.gz').write_bytes(gzip.compress(json.dumps(observe()).encode()));N.write(H/'surface-fields-verified.json',extras())
   elif mode=='CLOSE':
    N.clean_world();ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);setattr(U,KEY,None);r.update(result='CROWN_LOD1_EDITOR_CLOSED');N.write(out/'result.json',r);U.SystemLibrary.execute_console_command(ed.get_editor_world(),'QUIT_EDITOR');return json.dumps(r)
   else:raise ValueError(mode)
  N.write(out/'result.json',r);return json.dumps(r)
 except Exception:r['error']=traceback.format_exc();N.write(out/'result.json',r);raise
