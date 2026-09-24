"""Local beach contact diagnosis, via serial Unreal MCP."""
from pathlib import Path
import json,gzip,copy,os,runpy,traceback,array,gc
H=Path(__file__).parent;P=H.with_name('beach-scatter-v001');KEY='_island02_beach_foot1';DEST='/Game/SeaplaneVR/Islands/Island02/BeachFoot_V1Trial'
def main(N,mode,run_id):
 U=N.U;V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit');W=N.module('new_island_water_native');E=U.MaterialEditingLibrary;R=N.module('probe_production_water')
 ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);actors=U.get_editor_subsystem(U.EditorActorSubsystem);observe=lambda:O.observe(U,V)
 record=json.loads((P/'saved-manifest.json').read_text());content=N.ROOT/'unreal/SeaplaneVR/Content';s=getattr(U,KEY,None)
 out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False);(out/'executed-helper.py').write_bytes(Path(__file__).read_bytes());r=dict(result='FAIL',mode=mode,pid=os.getpid(),whole_goal_accepted=False)
 def verify():
  assert s and s['pid']==os.getpid();N.clean_world(False);V.C.equal(observe(),s['after'],'Scoped beach contact world')
  assert N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1.umap')==s.get('saved_map_sha',record['map_sha256'])
  assert N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1_BuiltData.uasset')==record['built_data_sha256']
 try:
  if mode=='INSPECT':
   N.clean_world();assert not s;world=observe();V.C.equal(world,json.loads(gzip.decompress((P/'world-candidate.json.gz').read_bytes())),'Current verified BeachScatter world')
   a=next(a for a in actors.get_all_level_actors() if a.get_actor_label()=='Island02_Continuous69_Diagnostic');c=a.static_mesh_component
   s=dict(pid=os.getpid(),before=world,after=world,camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view(),actor=a.get_path_name(),component=c.get_path_name(),materials=[m.get_path_name() for m in c.get_materials()],applied=False);setattr(U,KEY,s);verify()
   facts=dict(pid=os.getpid(),actor=s['actor'],component=s['component'],mesh=c.static_mesh.get_path_name(),materials=s['materials'],selected_actors=[a.get_path_name() for a in actors.get_selected_level_actors()],material_data={})
   for slot in [0,1]:
    mi=c.get_material(slot);mat=mi.get_editor_property('parent');sig,graph=W.graph_proof(N,mat)
    facts['material_data'][str(slot)]=dict(material=mi.get_path_name(),parent=mat.get_path_name(),signature=sig,graph=graph,scalar={str(n):E.get_material_instance_scalar_parameter_value(mi,n) for n in E.get_scalar_parameter_names(mi)},vector={str(n):R.encode(E.get_material_instance_vector_parameter_value(mi,n)) for n in E.get_vector_parameter_names(mi)},texture={str(n):R.encode(E.get_material_instance_texture_parameter_value(mi,n)) for n in E.get_texture_parameter_names(mi)})
   N.write(H/'inspection.json',facts);(H/'world-before.json.gz').write_bytes(gzip.compress(json.dumps(world).encode(),mtime=0));r.update(result='BEACH_FOOT1_CURRENT_WORLD_INSPECTED',actors=len(world['actors']),mesh=facts['mesh'],materials=s['materials'])
  else:
   verify()
   if mode.startswith('VIEW_'):
    p=json.loads((H.with_name('massing-v035')/'runtime-config.json').read_text());views=dict(beach_detail=dict(position=[7,225,3.4],target=[-23,234,2]),pebble_close=dict(position=[-22,228,3],target=[-25,232,1.5]),contact_close=dict(position=[-25,232,2.7],target=[-25,235,2.0]),beach_broad=dict(position=[0,207,6],target=[0,237,2]))
    name={'VIEW_SAND':'beach_detail','VIEW_CLOSE':'pebble_close','VIEW_CONTACT':'contact_close','VIEW_BROAD':'beach_broad'}[mode];p['review_cameras_local_m']=views;r.update(N.capture_view(p,out,name));r['view_definition']=views[name]
   elif mode=='DIAGNOSE':r.update(runpy.run_path(str(H/'diagnose.py'))['run'](N,s,H,out))
   elif mode=='BLEND_INSPECT':
    mat=U.load_asset(DEST+'/M_BeachContactBlend01');nodes=list(E.get_material_expressions(mat));sig,graph=W.graph_proof(N,mat);N.write(H/'blend-recovery-inspection.json',dict(signature=sig,graph=graph,nodes=[n.get_path_name() if n else None for n in nodes]));r.update(result='BEACH_FOOT1_PARTIAL_BLEND_INSPECTED',nodes=len(nodes),unique_nodes=len(set(n.get_path_name() for n in nodes if n)),null_nodes=sum(n is None for n in nodes),original_signatures={k:W.graph_proof(N,U.load_asset(v['parent']))[0] for k,v in json.loads((H/'inspection.json').read_text())['material_data'].items()})
   elif mode=='IMPORT':
    assert (H/'protected-before.json').exists() and not s['applied'];export=json.loads((H/'export-manifest.json').read_text());asset=DEST+'/'+export['mesh'];assert not U.EditorAssetLibrary.does_asset_exist(asset);assert N.sha(Path(export['fbx']))==export['fbx_sha256']
    c=U.find_object(None,s['component']);old=c.static_mesh;sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem);I=N.module('import_s21');I.FBX=export['fbx'];I.DEST=DEST;override,pipeline=I.get_fbx_pipeline();N.write(out/'pipeline.json',pipeline);I.import_fbx(override)
    mesh=U.load_asset(asset);assert isinstance(mesh,U.StaticMesh);assert [str(x.material_slot_name) for x in mesh.get_editor_property('static_materials')]==export['material_slots'];sub.set_lod_build_settings(mesh,0,sub.get_lod_build_settings(old,0));body=mesh.get_editor_property('body_setup');oldbody=old.get_editor_property('body_setup')
    for key in ['collision_trace_flag','double_sided_geometry']:body.set_editor_property(key,oldbody.get_editor_property(key))
    for i,material in enumerate(s['materials']):mesh.set_material(i,U.load_asset(material))
    U.EditorAssetLibrary.set_metadata_tag(mesh,'SeaplaneVR.SourceFbxSha256',export['fbx_sha256']);assert U.EditorAssetLibrary.save_loaded_asset(mesh,False);verify();r.update(result='BEACH_FOOT1_MESH_IMPORTED_UNASSIGNED',mesh=mesh.get_path_name(),build_settings=R.encode(sub.get_lod_build_settings(mesh,0)),body={k:R.encode(body.get_editor_property(k)) for k in ['collision_trace_flag','double_sided_geometry']});N.write(H/'native-import.json',r)
   elif mode=='DUMP_CANDIDATE':
    export=json.loads((H/'export-manifest.json').read_text());mesh=U.load_asset(DEST+'/'+export['mesh']);sections=[]
    for section in range(mesh.get_num_sections(0)):
     values=U.ProceduralMeshLibrary.get_section_from_static_mesh(mesh,0,section);files={}
     for label,typ,items in [('positions','f',(v for p in values[0] for v in (p.x,p.y,p.z))),('normals','f',(v for p in values[2] for v in (p.x,p.y,p.z))),('uv','f',(v for p in values[3] for v in (p.x,p.y))),('indices','I',values[1])]:
      path=out/f'section{section}-{label}.bin';payload=array.array(typ,items)
      with path.open('wb') as stream:payload.tofile(stream)
      files[label]=dict(path=str(path),sha256=N.sha(path),bytes=path.stat().st_size);del payload
     sections.append(dict(section=section,role=str(mesh.get_editor_property('static_materials')[section].material_slot_name),vertices=len(values[0]),triangles=len(values[1])//3,files=files));del values;gc.collect()
    r.update(result='BEACH_FOOT1_NATIVE_ARRAYS_DUMPED',sections=sections)
   elif mode=='APPLY_MESH':
    assert not s['applied'];proof=json.loads((H/'native-fidelity-review.json').read_text());assert proof['result']=='BEACH_FOOT1_NATIVE_FIDELITY_PASS';export=json.loads((H/'export-manifest.json').read_text());assert proof['source_sha256']==export['source_sha256'];c=U.find_object(None,s['component']);mesh=U.load_asset(DEST+'/'+export['mesh']);c.get_owner().modify();c.modify();assert c.set_static_mesh(mesh)
    expected=copy.deepcopy(s['after']);expected['actors'][s['actor']]['components'][s['component']]['mesh']=mesh.get_path_name();s.update(after=expected,applied=True);verify();(H/'world-candidate.json.gz').write_bytes(gzip.compress(json.dumps(observe()).encode(),mtime=0));r.update(result='BEACH_FOOT1_MESH_SELECTED',material_assignments_changed=json.loads((H/'contact-proposal.json').read_text())['chosen_faces'],geometry_changed=False)
   elif mode=='PREPARE_BLEND':r.update(runpy.run_path(str(H/'blend-material.py'))['prepare'](N,H,DEST));verify()
   elif mode.startswith('PREPARE_'):r.update(runpy.run_path(str(H/'material.py'))['prepare'](N,H,DEST,mode.removeprefix('PREPARE_')));verify()
   elif mode.startswith('SELECT_') or mode=='RESTORE':
    c=U.find_object(None,s['component']);a=c.get_owner();a.modify();c.modify();expected=copy.deepcopy(s['before']);target=expected['actors'][s['actor']]['components'][s['component']]
    path=None if mode=='RESTORE' else json.loads((H/('material-'+mode.removeprefix('SELECT_').lower()+'.json')).read_text())['material']
    if mode=='RESTORE':c.set_static_mesh(U.load_asset(target['mesh']))
    for i in [1,3]:
     value=path or s['materials'][i];c.set_material(i,U.load_asset(value))
     for field in ['materials','override_materials']:target[field][i]=value
    s.update(after=expected,applied=mode!='RESTORE');verify();r.update(result='BEACH_FOOT1_MATERIAL_SELECTED',material=path,production_map_saved=False)
   elif mode=='CLOSE':
    assert not s['applied'] or s.get('saved');verify();assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);N.clean_world();V.C.equal(observe(),s['after'],'Saved baseline after diagnostic restoration');ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);r['result']='BEACH_FOOT1_CLOSED';N.write(out/'result.json',r);U.SystemLibrary.execute_console_command(ed.get_editor_world(),'QUIT_EDITOR');return json.dumps(r)
   else:raise ValueError(mode)
  N.write(out/'result.json',r);return json.dumps(r)
 except Exception:r['error']=traceback.format_exc();N.write(out/'result.json',r);raise
