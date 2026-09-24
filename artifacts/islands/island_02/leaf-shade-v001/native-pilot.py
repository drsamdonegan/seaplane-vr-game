"""Inspect and trial leaf shading through serial official Unreal MCP."""
from pathlib import Path
import json,gzip,os,copy,runpy,traceback
H=Path(__file__).parent;P=H.with_name('water-bake-v001');KEY='_island02_leaf_shade1';DEST='/Game/SeaplaneVR/Islands/Island02/LeafShade_V1Trial'
def main(N,mode,run_id):
 U=N.U;E=U.MaterialEditingLibrary;W=N.module('new_island_water_native');R=N.module('probe_production_water');V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit');F=N.module('place_foliage_rollout');observe=lambda:O.observe(U,V)
 ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);content=N.ROOT/'unreal/SeaplaneVR/Content';record=json.loads((P/'saved-manifest.json').read_text());s=getattr(U,KEY,None)
 def extras():
  fields=dict(lights={},canopy={});expected=json.loads((P/'surface-fields-verified.json').read_text())
  for a in U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors():
   for c in a.get_components_by_class(U.LightComponentBase):
    key=a.get_actor_label()+'/'+c.get_name();fields['lights'][key]={k:R.encode(c.get_editor_property(k)) for k in expected['lights'][key]}
   if a.get_actor_label().startswith('Island02_Canopy_'):
    c=F.live_hism(a);fields['canopy'][a.get_actor_label()]=dict(custom=list(c.get_editor_property('per_instance_sm_custom_data')),floats=c.get_editor_property('num_custom_data_floats'),lod=c.get_lod_distance_scale(),velocity=c.get_editor_property('world_position_offset_writes_velocity'),count=c.get_instance_count())
  mi=U.load_asset('/Game/SeaplaneVR/Islands/Island02/ShoreFinish_V1Trial/MI_ShoreFinish03');fields['beach']={str(n):E.get_material_instance_scalar_parameter_value(mi,n) for n in E.get_scalar_parameter_names(mi)};return fields
 def verify():
  assert s and s['pid']==os.getpid() and not level.is_in_play_in_editor();expected=copy.deepcopy(s['after'])
  if s.get('capture_actor'):expected['actors'][s['capture_actor']]=s['capture_world']
  V.C.equal(observe(),expected,'Only declared leaf and refreshed local reflection bindings');V.C.equal(extras(),s['extras'],'Protected canopy/light/beach extras');assert not U.EditorLoadingAndSavingUtils.get_dirty_content_packages();assert N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1.umap')==s.get('saved_map_sha',record['map_sha256']);assert N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1_BuiltData.uasset')==record['built_data_sha256']
 if mode in ('PERF_STATUS','PERF_CANCEL','MOTION_STATUS','MOTION_CANCEL'):
  assert s and s.get('motion',{}).get('run_id')==run_id
  if mode.endswith('_CANCEL') and s['motion']['active']:s['motion']['finish']('Explicit cancellation')
  return json.dumps(s['motion']['record'])
 assert not s or not s.get('motion',{}).get('active')
 out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False);(out/'executed-helper.py').write_bytes(Path(__file__).read_bytes());r=dict(result='FAIL',mode=mode,pid=os.getpid(),whole_goal_accepted=False)
 try:
  if mode=='INSPECT':
   N.clean_world();assert not s;world=observe();V.C.equal(world,json.loads(gzip.decompress((P/'world-candidate.json.gz').read_bytes())),'Current WaterBake world');fields=extras();V.C.equal(fields,json.loads((P/'surface-fields-verified.json').read_text()),'Current protected extras');s=dict(pid=os.getpid(),before=world,after=world,extras=fields,camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view(),applied=False);setattr(U,KEY,s);verify();rows=[];materials={};sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem)
   for a in U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors():
    if not a.get_actor_label().startswith('Island02_Canopy_'):continue
    c=F.live_hism(a);mesh=c.static_mesh;rows.append(dict(actor=a.get_path_name(),label=a.get_actor_label(),component=c.get_path_name(),count=c.get_instance_count(),mesh=mesh.get_path_name(),triangles=[mesh.get_num_triangles(i) for i in range(mesh.get_num_lods())],screens=list(sub.get_lod_screen_sizes(mesh)),materials=[m.get_path_name() for m in c.get_materials()],first_instance=R.encode(c.get_instance_transform(0,True))))
    for m in c.get_materials():
     if 'M_Leaves' not in m.get_name() or m.get_path_name() in materials:continue
     sig,graph=W.graph_proof(N,m);materials[m.get_path_name()]=dict(signature=sig,graph=graph,extra={k:R.encode(m.get_editor_property(k)) for k in ['opacity_mask_clip_value','two_sided','shading_model']},outputs={p:dict(node=R.encode(E.get_material_property_input_node(m,getattr(U.MaterialProperty,p))),output=E.get_material_property_input_node_output_name(m,getattr(U.MaterialProperty,p))) for p in ['MP_OPACITY_MASK','MP_SUBSURFACE_COLOR','MP_AMBIENT_OCCLUSION']})
   s.update(rows=rows,materials=materials);N.write(H/'inspection.json',dict(rows=rows,materials=materials));(H/'world-before.json.gz').write_bytes(gzip.compress(json.dumps(world).encode(),mtime=0));N.write(H/'surface-fields-verified.json',fields);r.update(result='LEAF_SHADE1_INSPECTED',groups=len(rows),plants=sum(x['count'] for x in rows),leaf_materials=len(materials))
  elif mode=='LOAD_SAVED':
   N.clean_world();assert not s;proof=json.loads((H/'saved-candidate.json').read_text());world=observe();V.C.equal(world,json.loads(gzip.decompress((H/'world-candidate.json.gz').read_bytes())),'Fresh saved leaf world');inspection=json.loads((H/'inspection.json').read_text());s=dict(pid=os.getpid(),before=json.loads(gzip.decompress((H/'world-before.json.gz').read_bytes())),after=world,extras=json.loads((H/'surface-fields-verified.json').read_text()),camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view(),applied=True,saved=True,saved_map_sha=proof['map_sha256'],rows=inspection['rows'],materials=inspection['materials'],candidate=json.loads((H/'ao-trial.json').read_text())['materials'],water=json.loads((H/'reflection.json').read_text()));setattr(U,KEY,s);verify()
   for path,digest in proof['new_packages'].items():assert N.sha(content/path)==digest,path
   r.update(runpy.run_path(str(H/'scope-proof.py'))['verify'](N,s,H));r.update(proof,result='LEAF_SHADE1_FRESH_EDITOR_VERIFIED',mode=mode,pid=os.getpid(),save_pid=proof['pid']);N.write(H/'saved-manifest.json',r)
  else:
   verify()
   if mode.startswith('VIEW_'):
    p=json.loads((H.with_name('massing-v035')/'runtime-config.json').read_text());views=json.loads((N.ROOT/'scripts/game/new_island_art_views.json').read_text())['views'];views.update(json.loads((H.with_name('cliff-cage-v063')/'native-config.json').read_text())['camera_overrides']);views.update(canopy_detail=dict(position=[77,196,72],target=[65,224,48]),leaf_close=dict(position=[72,198,53],target=[65,204,53]));p['review_cameras_local_m']=views;name={'VIEW_CANOPY':'canopy_detail','VIEW_CLOSE':'leaf_close','VIEW_OVERHEAD':'lagoon_overhead','VIEW_BEACH':'beach_to_water','VIEW_WHOLE':'whole_island'}[mode];r.update(N.capture_view(p,out,name));r['candidate']=s['applied'];r['view_definition']=views[name]
   elif mode in ('PREPARE','PREPARE_AO'):
    assert not s['applied'];helper=H/('prepare-ao.py' if mode=='PREPARE_AO' else 'prepare-material.py');(out/'executed-material.py').write_bytes(helper.read_bytes());r.update(runpy.run_path(str(helper))['prepare'](N,s,DEST,out));verify()
   elif mode in ('PERF_START','MOTION_START'):
    if mode=='PERF_START':assert s['applied']
    helper=H/('perf.py' if mode=='PERF_START' else 'motion.py');(out/'executed-motion.py').write_bytes(helper.read_bytes());return runpy.run_path(str(helper))['start'](N,s,out,run_id,observe)
   elif mode in ('PREPARE_REFLECTION','CAPTURE_REFLECTION','SAVE_REFLECTION'):
    helper=H/'reflection.py';(out/'executed-reflection.py').write_bytes(helper.read_bytes());r.update(runpy.run_path(str(helper))['run'](N,s,mode,H,DEST,observe));verify()
   elif mode in ('REVISE_AO','PREPARE_REVISED_REFLECTION','SAVE_REVISED_REFLECTION'):
    helper=H/'revise-ao.py';(out/'executed-revision.py').write_bytes(helper.read_bytes());r.update(runpy.run_path(str(helper))['run'](N,s,mode,H,DEST,observe));verify()
   elif mode=='SAVE_REVISION':
    assert s.get('ao_revised') and not s.get('capture_actor') and s['water']['cube'].endswith('T_LagoonReflection03.T_LagoonReflection03');r.update(runpy.run_path(str(H/'scope-proof.py'))['verify'](N,s,H));assert level.save_current_level();N.clean_world();proof=json.loads((H/'saved-candidate.json').read_text());proof.update(result='LEAF_SHADE1_REVISION_SAVED_REOPEN_REQUIRED',pid=os.getpid(),mode=mode,map_sha256=N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1.umap'),new_packages={p.relative_to(content).as_posix():N.sha(p) for p in (content/'SeaplaneVR/Islands/Island02/LeafShade_V1Trial').glob('*.uasset')},revision='02');N.write(H/'saved-candidate.json',proof);s['saved_map_sha']=proof['map_sha256'];verify();(H/'world-candidate.json.gz').write_bytes(gzip.compress(json.dumps(observe()).encode(),mtime=0));r.update(proof)
   elif mode=='SCOPE_PROOF':r.update(runpy.run_path(str(H/'scope-proof.py'))['verify'](N,s,H))
   elif mode=='SAVE':
    assert s['applied'] and s.get('water') and not s.get('saved') and not s.get('capture_actor');r.update(runpy.run_path(str(H/'scope-proof.py'))['verify'](N,s,H));mapfile=content/'SeaplaneVR/Maps/L_IslandJourney_V1.umap';backup=H/'JourneyBeforeLeafShade.umap.rollback';assert not backup.exists();backup.write_bytes(mapfile.read_bytes());assert N.sha(backup)==record['map_sha256'];assert {p.get_path_name() for p in U.EditorLoadingAndSavingUtils.get_dirty_map_packages()}=={N.MAP};assert level.save_current_level();N.clean_world();r.update(result='LEAF_SHADE1_SAVED_REOPEN_REQUIRED',map_sha256=N.sha(mapfile),built_data_sha256=N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1_BuiltData.uasset'),prior_map_sha256=record['map_sha256'],source_sha256=record['source_sha256'],tree_source_sha256=record['tree_source_sha256'],new_packages={p.relative_to(content).as_posix():N.sha(p) for p in (content/'SeaplaneVR/Islands/Island02/LeafShade_V1Trial').glob('*.uasset')},actors=584,plants=1162);N.write(H/'saved-candidate.json',r);s.update(saved=True,saved_map_sha=r['map_sha256']);verify();(H/'world-candidate.json.gz').write_bytes(gzip.compress(json.dumps(observe()).encode(),mtime=0))
   elif mode in ('SELECT_CANDIDATE','SELECT_BASELINE'):
    assert not s.get('water') and not s.get('saved');mapping=s['candidate'] if mode=='SELECT_CANDIDATE' else {};expected=copy.deepcopy(s['before'])
    for row in s['rows']:
     c=U.find_object(None,row['component']);item=expected['actors'][row['actor']]['components'][row['component']]
     for slot,m in enumerate(row['materials']):
      if m in s['materials']:c.set_material(slot,U.load_asset(mapping.get(m,m)))
     item['materials']=[mapping.get(m,m) for m in item['materials']];item['override_materials']=[mapping.get(m,m) if m else m for m in item['override_materials']]
    s.update(after=expected,applied=bool(mapping));verify();r.update(result='LEAF_SHADE1_SELECTED',candidate=s['applied'])
   elif mode=='CLOSE':
    assert not s.get('capture_actor')
    if s.get('saved'):N.clean_world()
    else:assert not s['applied'];V.C.equal(observe(),s['before'],'Original WaterBake world');assert {p.get_path_name() for p in U.EditorLoadingAndSavingUtils.get_dirty_map_packages()}<={N.MAP}
    ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);r.update(result='LEAF_SHADE1_CLOSE_REQUESTED',saved=bool(s.get('saved')));N.write(out/'result.json',r);U.SystemLibrary.execute_console_command(ed.get_editor_world(),'QUIT_EDITOR');return json.dumps(r)
   else:raise ValueError(mode)
  N.write(out/'result.json',r);return json.dumps(r)
 except Exception:r['error']=traceback.format_exc();N.write(out/'result.json',r);raise
