"""Feathered beach contact, operated serially through Unreal MCP."""
from pathlib import Path
import json,gzip,copy,os,runpy,traceback,array,gc
H=Path(__file__).parent;P=H.parent.with_name('beach-scatter-v001');KEY='_island02_beach_foot2';DEST='/Game/SeaplaneVR/Islands/Island02/BeachFoot_V1Trial'
def main(N,mode,run_id):
 U=N.U;V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit');W=N.module('new_island_water_native');E=U.MaterialEditingLibrary;R=N.module('probe_production_water')
 ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);actors=U.get_editor_subsystem(U.EditorActorSubsystem);observe=lambda:O.observe(U,V)
 record=json.loads((P/'saved-manifest.json').read_text());content=N.ROOT/'unreal/SeaplaneVR/Content';s=getattr(U,KEY,None)
 if mode in ('MOTION_STATUS','MOTION_CANCEL','PERF_STATUS','PERF_CANCEL'):
  assert s and s.get('motion',{}).get('run_id')==run_id
  if mode.endswith('_CANCEL') and s['motion']['active']:s['motion']['finish']('Explicit cancellation')
  return json.dumps(s['motion']['record'])
 assert not s or not s.get('motion',{}).get('active'),'Native camera/performance operation is active'
 out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False);(out/'executed-helper.py').write_bytes(Path(__file__).read_bytes());r=dict(result='FAIL',mode=mode,pid=os.getpid(),whole_goal_accepted=False)
 def verify():
  assert s and s['pid']==os.getpid();N.clean_world(False);expected=copy.deepcopy(s['after'])
  if s.get('capture_actor'):expected['actors'][s['capture_actor']]=s['capture_world']
  V.C.equal(observe(),expected,'Scoped beach transition world')
  assert N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1.umap')==s.get('saved_map_sha',record['map_sha256'])
  assert N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1_BuiltData.uasset')==record['built_data_sha256']
 try:
  if mode=='INSPECT':
   N.clean_world();assert not s;world=observe();V.C.equal(world,json.loads(gzip.decompress((P/'world-candidate.json.gz').read_bytes())),'Current BeachScatter world')
   a=next(a for a in actors.get_all_level_actors() if a.get_actor_label()=='Island02_Continuous69_Diagnostic');c=a.static_mesh_component
   s=dict(pid=os.getpid(),before=world,after=world,camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view(),actor=a.get_path_name(),component=c.get_path_name(),materials=[m.get_path_name() for m in c.get_materials()],applied=False);setattr(U,KEY,s);verify()
   facts=json.loads((H.parent/'inspection.json').read_text());assert facts['component']==s['component'] and facts['materials']==s['materials']
   for row in facts['material_data'].values():assert W.graph_proof(N,U.load_asset(row['parent']))[0]==row['signature']
   N.write(H/'inspection.json',dict(pid=os.getpid(),actor=s['actor'],component=s['component'],mesh=c.static_mesh.get_path_name(),materials=s['materials']));(H/'world-before.json.gz').write_bytes(gzip.compress(json.dumps(world).encode(),mtime=0));r.update(result='BEACH_FOOT2_CURRENT_WORLD_INSPECTED',actors=len(world['actors']))
  elif mode=='LOAD_SAVED':
   N.clean_world();assert not s;proof=json.loads((H/'saved-candidate.json').read_text());world=observe();V.C.equal(world,json.loads(gzip.decompress((H/'world-candidate.json.gz').read_bytes())),'Fresh saved BeachFoot02 world');facts=json.loads((H/'inspection.json').read_text())
   s=dict(pid=os.getpid(),before=json.loads(gzip.decompress((H/'world-before.json.gz').read_bytes())),after=world,camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view(),actor=facts['actor'],component=facts['component'],materials=facts['materials'],applied=True,saved=True,saved_map_sha=proof['map_sha256'],water=json.loads((H/'reflection.json').read_text()));setattr(U,KEY,s);verify()
   for path,digest in proof['new_packages'].items():assert N.sha(content/path)==digest,path
   r.update(runpy.run_path(str(H/'scope-proof.py'))['verify'](N,s,H));r.update(proof,result='BEACH_FOOT2_FRESH_EDITOR_VERIFIED',pid=os.getpid(),save_pid=proof['pid']);N.write(H/'saved-manifest.json',r)
  elif mode=='RECOVER_EXPECTATION':
   assert s and s['applied'] and not s.get('saved');c=U.find_object(None,s['component']);expected=copy.deepcopy(s['before']);target=expected['actors'][s['actor']]['components'][s['component']];export=json.loads((H/'export-manifest.json').read_text());mesh_path=DEST+'/'+export['mesh']+'.'+export['mesh'];material=DEST+'/MI_BeachContactBlend01.MI_BeachContactBlend01'
   assert c.static_mesh.get_path_name()==mesh_path and c.get_material(4).get_path_name()==material;target['mesh']=mesh_path;target['materials']=s['materials']+[material];target['override_materials']=target['override_materials']+[material];s['after']=expected;verify();(H/'world-candidate.json.gz').write_bytes(gzip.compress(json.dumps(observe()).encode(),mtime=0));r.update(result='BEACH_FOOT2_EXPECTATION_CORRECTED',scope='Preserve baseline inherited null material slot; no scene mutation')
  else:
   verify()
   if mode.startswith('VIEW_'):
    p=json.loads((H.parent.with_name('massing-v035')/'runtime-config.json').read_text());views=json.loads((N.ROOT/'scripts/game/new_island_art_views.json').read_text())['views'];views.update(json.loads((H.parent.with_name('cliff-cage-v063')/'native-config.json').read_text())['camera_overrides']);views.update(beach_detail=dict(position=[7,225,3.4],target=[-23,234,2]),pebble_close=dict(position=[-22,228,3],target=[-25,232,1.5]),contact_close=dict(position=[-25,232,2.7],target=[-25,235,2.0]),beach_broad=dict(position=[0,207,6],target=[0,237,2]))
    name={'VIEW_SAND':'beach_detail','VIEW_CLOSE':'pebble_close','VIEW_CONTACT':'contact_close','VIEW_BROAD':'beach_broad','VIEW_BEACH':'beach_to_water'}[mode];p['review_cameras_local_m']=views;r.update(N.capture_view(p,out,name));r['view_definition']=views[name]
   elif mode=='IMPORT':
    assert (H.parent/'protected-before.json').exists() and not s['applied'];export=json.loads((H/'export-manifest.json').read_text());asset=DEST+'/'+export['mesh'];assert not U.EditorAssetLibrary.does_asset_exist(asset);assert N.sha(Path(export['fbx']))==export['fbx_sha256']
    c=U.find_object(None,s['component']);old=c.static_mesh;sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem);I=N.module('import_s21');I.FBX=export['fbx'];I.DEST=DEST;override,pipeline=I.get_fbx_pipeline();N.write(out/'pipeline.json',pipeline);I.import_fbx(override)
    mesh=U.load_asset(asset);assert isinstance(mesh,U.StaticMesh);assert [str(x.material_slot_name) for x in mesh.get_editor_property('static_materials')]==export['material_slots'];sub.set_lod_build_settings(mesh,0,sub.get_lod_build_settings(old,0));body=mesh.get_editor_property('body_setup');oldbody=old.get_editor_property('body_setup')
    for key in ['collision_trace_flag','double_sided_geometry']:body.set_editor_property(key,oldbody.get_editor_property(key))
    for i,material in enumerate(s['materials']+[DEST+'/MI_BeachContactBlend01']):mesh.set_material(i,U.load_asset(material))
    U.EditorAssetLibrary.set_metadata_tag(mesh,'SeaplaneVR.SourceFbxSha256',export['fbx_sha256']);assert U.EditorAssetLibrary.save_loaded_asset(mesh,False);verify();r.update(result='BEACH_FOOT2_MESH_IMPORTED_UNASSIGNED',mesh=mesh.get_path_name(),build_settings=R.encode(sub.get_lod_build_settings(mesh,0)),body={k:R.encode(body.get_editor_property(k)) for k in ['collision_trace_flag','double_sided_geometry']});N.write(H/'native-import.json',r)
   elif mode=='DUMP_CANDIDATE':
    export=json.loads((H/'export-manifest.json').read_text());mesh=U.load_asset(DEST+'/'+export['mesh']);sections=[]
    for section in range(mesh.get_num_sections(0)):
     values=U.ProceduralMeshLibrary.get_section_from_static_mesh(mesh,0,section);files={}
     for label,typ,items in [('positions','f',(v for p in values[0] for v in (p.x,p.y,p.z))),('normals','f',(v for p in values[2] for v in (p.x,p.y,p.z))),('uv','f',(v for p in values[3] for v in (p.x,p.y))),('indices','I',values[1])]:
      path=out/f'section{section}-{label}.bin';payload=array.array(typ,items)
      with path.open('wb') as stream:payload.tofile(stream)
      files[label]=dict(path=str(path),sha256=N.sha(path),bytes=path.stat().st_size);del payload
     sections.append(dict(section=section,role=str(mesh.get_editor_property('static_materials')[section].material_slot_name),vertices=len(values[0]),triangles=len(values[1])//3,files=files));del values;gc.collect()
    r.update(result='BEACH_FOOT2_NATIVE_ARRAYS_DUMPED',sections=sections)
   elif mode=='SCOPE_PROOF':r.update(runpy.run_path(str(H/'scope-proof.py'))['verify'](N,s,H))
   elif mode=='COLLISION_PROOF':r.update(runpy.run_path(str(H/'collision-proof.py'))['run'](N,s,H));verify()
   elif mode in ('MOTION_START','PERF_START'):
    assert s['applied'];return runpy.run_path(str(H/('motion.py' if mode=='MOTION_START' else 'perf.py')))['start'](N,s,out,run_id,observe)
   elif mode in ('PREPARE_REFLECTION','CAPTURE_REFLECTION','SAVE_REFLECTION'):
    assert s['applied'];r.update(runpy.run_path(str(H/'reflection.py'))['run'](N,s,mode,H,DEST,observe));verify()
   elif mode=='SAVE':
    assert s['applied'] and s.get('water') and not s.get('saved') and not s.get('capture_actor');assert json.loads((H/'visual-review.json').read_text())['decision']=='retain_working_revision';assert json.loads((H/'color-fidelity.json').read_text())['result']=='BEACH_FOOT2_RENDER_COLORS_PASS';assert json.loads((H/'collision-proof.json').read_text())['result']=='BEACH_FOOT2_STATIC_CONTACTS_EXACT';r.update(runpy.run_path(str(H/'scope-proof.py'))['verify'](N,s,H))
    mapfile=content/'SeaplaneVR/Maps/L_IslandJourney_V1.umap';backup=H/'JourneyBeforeBeachFoot.umap.rollback';assert not backup.exists();backup.write_bytes(mapfile.read_bytes());assert N.sha(backup)==record['map_sha256'];a=U.find_object(None,s['actor']);c=U.find_object(None,s['component']);a.modify();c.modify();water=U.find_object(None,s['water']['component']);water.get_owner().modify();water.modify()
    assert {p.get_path_name() for p in U.EditorLoadingAndSavingUtils.get_dirty_map_packages()}=={N.MAP};assert level.save_current_level();N.clean_world();source=json.loads((H/'source-manifest.json').read_text())
    proof=dict(result='BEACH_FOOT2_SAVED_REOPEN_REQUIRED',pid=os.getpid(),map=N.MAP,map_sha256=N.sha(mapfile),prior_map_sha256=record['map_sha256'],built_data_sha256=record['built_data_sha256'],source_sha256=source['sha256'],source_file=source['source'],tree_source_sha256=record['tree_source_sha256'],actors=584,plants=1162,pebbles=1855,new_packages={p.relative_to(content).as_posix():N.sha(p) for p in (content/'SeaplaneVR/Islands/Island02/BeachFoot_V1Trial').glob('*.uasset')})
    s.update(saved=True,saved_map_sha=proof['map_sha256']);verify();N.write(H/'saved-candidate.json',proof);(H/'world-candidate.json.gz').write_bytes(gzip.compress(json.dumps(observe()).encode(),mtime=0));r.update(proof)
   elif mode=='COLOR_API':
    r.update(result='BEACH_FOOT2_COLOR_API',docs={name:getattr(getattr(U,cls),name).__doc__ for cls,name in [('GeometryScript_AssetUtils','copy_mesh_from_static_mesh_v2'),('GeometryScript_VertexColors','get_mesh_per_vertex_colors'),('GeometryScript_MeshQueries','get_all_vertex_positions'),('GeometryScript_List','convert_color_list_to_array'),('GeometryScript_List','convert_vector_list_to_array')]})
   elif mode=='DUMP_COLORS':
    export=json.loads((H/'export-manifest.json').read_text());mesh=U.load_asset(DEST+'/'+export['mesh']);dynamic=U.DynamicMesh();lod=U.GeometryScriptMeshReadLOD(lod_type=U.GeometryScriptLODType.RENDER_DATA,lod_index=0)
    result=U.GeometryScript_AssetUtils.copy_mesh_from_static_mesh_v2(mesh,dynamic,U.GeometryScriptCopyMeshFromAssetOptions(),lod);assert result[1]==U.GeometryScriptOutcomePins.SUCCESS
    values=U.GeometryScript_VertexColors.get_mesh_per_vertex_colors(dynamic,False);assert values[2] and not values[3];positions=U.GeometryScript_MeshQueries.get_all_vertex_positions(dynamic,False);assert not positions[2]
    colors=U.GeometryScript_List.convert_color_list_to_array(values[1]);verts=U.GeometryScript_List.convert_vector_list_to_array(positions[1]);assert len(colors)==len(verts);files={}
    for label,numbers in [('positions',(x for p in verts for x in (p.x,p.y,p.z))),('colors',(x for p in colors for x in (p.r,p.g,p.b,p.a)))]:
     path=out/(label+'.bin');payload=array.array('f',numbers)
     with path.open('wb') as stream:payload.tofile(stream)
     files[label]=dict(path=str(path),sha256=N.sha(path),bytes=path.stat().st_size);del payload
    r.update(result='BEACH_FOOT2_RENDER_COLORS_DUMPED',vertices=len(verts),files=files,scope='Read-only RenderData LOD0 copied to transient DynamicMesh. No asset modification.');verify()
   elif mode=='APPLY_MESH':
    assert not s['applied'];proof=json.loads((H/'native-fidelity-review.json').read_text());assert proof['result']=='BEACH_FOOT2_NATIVE_FIDELITY_PASS';export=json.loads((H/'export-manifest.json').read_text());assert proof['source_sha256']==export['source_sha256'];c=U.find_object(None,s['component']);mesh=U.load_asset(DEST+'/'+export['mesh']);c.get_owner().modify();c.modify();assert c.set_static_mesh(mesh);c.set_material(4,U.load_asset(DEST+'/MI_BeachContactBlend01'))
    expected=copy.deepcopy(s['after']);target=expected['actors'][s['actor']]['components'][s['component']];target['mesh']=mesh.get_path_name()
    target['materials']=s['materials']+[c.get_material(4).get_path_name()];target['override_materials']=target['override_materials']+[c.get_material(4).get_path_name()]
    s.update(after=expected,applied=True);verify();(H/'world-candidate.json.gz').write_bytes(gzip.compress(json.dumps(observe()).encode(),mtime=0));r.update(result='BEACH_FOOT2_MESH_SELECTED',contact_faces=json.loads((H/'contact-proposal.json').read_text())['total_faces'],geometry_changed=False)
   elif mode=='RESTORE':
    assert not s.get('saved');c=U.find_object(None,s['component']);c.get_owner().modify();c.modify();target=s['before']['actors'][s['actor']]['components'][s['component']];assert c.set_static_mesh(U.load_asset(target['mesh']));c.set_editor_property('override_materials',[U.load_asset(x) if x else None for x in target['override_materials']]);s.update(after=copy.deepcopy(s['before']),applied=False);verify();r.update(result='BEACH_FOOT2_RESTORED')
   elif mode=='CLOSE':
    assert not s['applied'] or s.get('saved');verify();assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);N.clean_world();V.C.equal(observe(),s['after'],'Saved world after restoration');ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);r['result']='BEACH_FOOT2_CLOSED';N.write(out/'result.json',r);U.SystemLibrary.execute_console_command(ed.get_editor_world(),'QUIT_EDITOR');return json.dumps(r)
   else:raise ValueError(mode)
  N.write(out/'result.json',r);return json.dumps(r)
 except Exception:r['error']=traceback.format_exc();N.write(out/'result.json',r);raise
