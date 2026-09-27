"""Serial official Unreal MCP integration of the reviewed home shoreline source."""
from pathlib import Path
import os,json,gzip,math,runpy,copy
H=Path(__file__).parent;OWNER=None;KEY='_aaa206_home_foot';DEST='/Game/SeaplaneVR/Islands/HomeShoreFoot_V1'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def stable(w):return runpy.run_path(str(H.with_name('two-island-art-v001')/'native.py'))['stable_world'](w)
def verify(s,w):
    a=copy.deepcopy(w)
    if s.get('capture_actor'):a['actors'].pop(s['capture_actor'].get_path_name())
    if s.get('applied'):
        for t in s['targets']:
            row=a['actors'][t['actor']]['components'][t['component']];old=s['before']['actors'][t['actor']]['components'][t['component']]
            assert row['mesh']==s['mesh'];row['mesh']=old['mesh']
        for row in s['roots']:
            c=a['actors'][row['actor']]['components'][row['component']];t=c['instance_local_transforms'][row['index']]
            assert max(abs(x-y) for x,y in zip(t,row['after']))<.002,(row['label'],row['index'],t,row['after'])
            c['instance_local_transforms'][row['index']]=row['before']
        for row in s['roots']:
            c=a['actors'][row['actor']]['components'][row['component']];old=s['before']['actors'][row['actor']]['components'][row['component']]
            assert c['instance_local_transforms']==old['instance_local_transforms'];c['instance_transforms_sha256']=old['instance_transforms_sha256']
    if s.get('water'):
        row=s['water'];c=a['actors'][row['actor']]['components'][row['component']];old=s['before']['actors'][row['actor']]['components'][row['component']]
        assert c['materials']==[row['new']] and c['override_materials']==[row['new']]
        c['materials']=old['materials'];c['override_materials']=old['override_materials']
    if stable(a)!=stable(s['before']):
        (H/'unexpected-world.json.gz').write_bytes(gzip.compress(json.dumps(a).encode(),mtime=0));raise AssertionError('Unexpected world fields outside shoreline mesh and root heights')
    return dict(actors=len(w['actors']),mesh_bindings=3 if s.get('applied') else 0,root_heights=len(s['roots']) if s.get('applied') else 0,water_bindings=1 if s.get('water') else 0,all_other_fields_exact=True)

def main(N,mode,run_id):
    U=N.U;assert os.getpid()==OWNER;world=N.clean_world(mode=='OPEN');actors=U.get_editor_subsystem(U.EditorActorSubsystem);ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem)
    O=N.module('assign_production_cockpit');V=N.module('make_navigation_scene');s=getattr(U,KEY,None);r=dict(mode=mode,pid=os.getpid())
    if mode=='OPEN':
        assert s is None;before=O.observe(U,V);expected=json.loads(gzip.decompress((H.with_name('home-shore-planting-v001')/'world-after.json.gz').read_bytes()));assert stable(before)==stable(expected)
        proof=read(H.with_name('home-shore-planting-v001')/'rear-foot-source.json');old=U.load_asset(proof['mesh']);body=old.get_editor_property('body_setup');targets=[]
        assert body.get_editor_property('double_sided_geometry') and [old.get_num_triangles(i) for i in range(old.get_num_lods())]==proof['triangles']
        for a in actors.get_all_level_actors():
            for c in a.get_components_by_class(U.StaticMeshComponent):
                if c.static_mesh==old:targets.append(dict(label=a.get_actor_label(),actor=a.get_path_name(),component=c.get_path_name()))
        assert len(targets)==3;roots=read(H/'root-adjustments.json');assert not roots['grass_below_water']
        for row in roots['changes']:assert before['actors'][row['actor']]['components'][row['component']]['instance_local_transforms'][row['index']]==row['before']
        s=dict(before=before,old=proof['mesh'],targets=targets,roots=roots['changes'],camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view());setattr(U,KEY,s)
        (H/'world-before.json.gz').write_bytes(gzip.compress(json.dumps(before).encode(),mtime=0));N.write(H/'inspection.json',dict(targets=targets,old=proof,roots=len(s['roots'])));r.update(result='CURRENT_SAVED_SHORE_AND_276_ROOTS_INSPECTED',actors=len(before['actors']),targets=targets)
    elif mode=='IMPORT':
        assert s and not s.get('mesh');proof=read(H/'export.json');file=Path(proof['file']);assert N.sha(file)==proof['sha256'] and not U.EditorAssetLibrary.does_asset_exist(DEST+'/'+file.stem)
        I=N.module('import_navigation_runtime');I.common.enable_interchange_fbx();override,settings=I.pipeline(file);task=U.AssetImportTask();task.filename=str(file);task.destination_path=DEST;task.automated=True;task.save=False;task.replace_existing=False;task.options=override
        U.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task]);U.InterchangeManager.get_interchange_manager_scripted().wait_until_all_tasks_done(False);assert len(task.imported_object_paths)==1;mesh=U.load_asset(task.imported_object_paths[0]);s['mesh']=mesh.get_path_name();b=mesh.get_bounding_box();q=proof['bounds_cm'];expected=[q[0][0],-q[1][1],q[0][2],q[1][0],-q[0][1],q[1][2]]
        assert max(abs(a-b) for a,b in zip(N.xyz(b.min)+N.xyz(b.max),expected))<.1 and mesh.get_num_triangles(0)==proof['triangles'];old=U.load_asset(s['old'])
        assert len(mesh.get_editor_property('static_materials'))==len(old.get_editor_property('static_materials'))
        for i,m in enumerate(old.get_editor_property('static_materials')):mesh.set_material(i,m.material_interface)
        r.update(result='NATIVE_CM_IMPORT_VERIFIED',mesh=s['mesh'],triangles=mesh.get_num_triangles(0))
    elif mode=='LOD':
        mesh=U.load_asset(s['mesh']);assert mesh.get_num_lods()==1;settings=U.Array(U.StaticMeshReductionSettings)
        for fraction in [1,.4,.15,.05,.015]:
            item=U.StaticMeshReductionSettings();item.percent_triangles=fraction;settings.append(item)
        options=U.StaticMeshReductionOptions();options.reduction_settings=settings;options.auto_compute_lod_screen_size=False;assert sub.set_lods(mesh,options)==5 and sub.set_lod_screen_sizes(mesh,[1,.6,.3,.15,.06]);r.update(result='FIVE_DISTANCE_LEVELS_GENERATED',triangles=[mesh.get_num_triangles(i) for i in range(5)])
    elif mode=='APPLY':
        assert s and not s.get('applied');verify(s,O.observe(U,V));mesh=U.load_asset(s['mesh']);assert mesh.get_num_lods()==5;body=mesh.get_editor_property('body_setup');oldbody=U.load_asset(s['old']).get_editor_property('body_setup')
        body.set_editor_property('collision_trace_flag',oldbody.get_editor_property('collision_trace_flag'));body.set_editor_property('double_sided_geometry',oldbody.get_editor_property('double_sided_geometry'))
        for i in range(mesh.get_num_sections(0)):sub.enable_section_collision(mesh,True,0,i)
        for row in s['targets']:
            c=U.find_object(None,row['component']);c.get_owner().modify();c.modify();c.set_static_mesh(mesh)
        for row in s['roots']:
            c=U.find_object(None,row['component']);c.get_owner().modify();c.modify();t=c.get_instance_transform(row['index'],False);p=t.translation;t.translation=U.Vector(p.x,p.y,row['after'][2]);assert c.update_instance_transform(row['index'],t,False,True,True)
        s['applied']=True;r.update(result='SHORE_GEOMETRY_AND_SEATED_DRESSING_APPLIED',world_delta=verify(s,O.observe(U,V)))
    elif mode=='CONTACT':
        assert s and s.get('applied');Q=N.module('probe_journey_spawn');hits=[]
        for row in s['targets']:
            if not row['label'].startswith('NavRuntime_COL'):continue
            target=row['actor'];ignored=[a for a in actors.get_all_level_actors() if a.get_path_name()!=target]
            for ray in read(H/'contact-rays.json'):
                hit=Q.hit_record(U,U.SystemLibrary.line_trace_single_by_profile(world,U.Vector(*ray['start_cm']),U.Vector(*ray['end_cm']),U.Name('BlockAll'),True,ignored,U.DrawDebugTrace.NONE,False))
                assert hit['blocking_hit'] and hit['actor']==target,(target,ray,hit);error=math.dist(hit['impact_point_cm'],ray['expected_cm']);assert error<.2,(target,error,ray,hit);hits.append(dict(actor=target,error_cm=error))
        s['contacts_verified']=True;r.update(result='STATIC_SHORE_CONTACTS_PASS',rays=len(hits),maximum_error_cm=max(h['error_cm'] for h in hits),flight_testing=False)
    elif mode=='REFLECTION_INSPECT':
        assert s and s.get('applied');E=U.MaterialEditingLibrary;a=next(a for a in actors.get_all_level_actors() if a.get_actor_label()=='GEN_Sea');c=a.get_component_by_class(U.StaticMeshComponent);mi=c.get_material(0);mat=mi.get_editor_property('parent');nodes=[]
        for n in E.get_material_expressions(mat):
            if isinstance(n,U.MaterialExpressionTextureObject):nodes.append(dict(node=n.get_path_name(),texture=n.get_editor_property('texture').get_path_name()))
        rt=U.load_asset('/Game/SeaplaneVR/Islands/HomeCanopy_V1/RT_HomeLagoon03');r.update(result='CURRENT_HOME_WATER_REFLECTION_INSPECTED',actor=a.get_path_name(),component=c.get_path_name(),material=mi.get_path_name(),parent=mat.get_path_name(),textures=nodes,rt=rt.get_path_name(),rt_size=rt.get_editor_property('size_x'))
        assert mi.get_name()=='MI_HomeWater03' and any(n['texture'].split('.')[-1]=='T_HomeLagoon03' for n in nodes);s['water_inspection']=r.copy();N.write(H/'water-inspection.json',r)
    elif mode=='REFLECTION_PREPARE':
        assert s.get('water_inspection') and not s.get('capture_actor');rt=U.EditorAssetLibrary.duplicate_asset(s['water_inspection']['rt'],DEST+'/RT_HomeLagoon04');assert rt;assert U.EditorAssetLibrary.save_loaded_asset(rt,False)
        a=actors.spawn_actor_from_class(U.SceneCaptureCube,U.Vector(0,-12000,100),U.Rotator(pitch=0,yaw=0,roll=0));a.set_actor_label('HomeArt_OfflineCapture206');c=a.get_component_by_class(U.SceneCaptureComponentCube)
        for key,value in dict(capture_every_frame=False,capture_on_movement=False,capture_rotation=False,max_view_distance_override=90000.0,lod_distance_factor=1.0,texture_target=rt).items():c.set_editor_property(key,value)
        hidden=[]
        for actor in actors.get_all_level_actors():
            label=actor.get_actor_label()
            if label=='GEN_Sea' or any(t in label.lower() for t in ('aircraft','seaplane','floatplane','cockpit')):
                for comp in actor.get_components_by_class(U.PrimitiveComponent):c.hide_component(comp);hidden.append(comp.get_path_name())
        s.update(capture_actor=a,capture_component=c,rt=rt,water_assets=[rt.get_path_name()]);N.write(H/'reflection-recipe.json',dict(position_cm=[0,-12000,100],hidden=hidden,target=rt.get_path_name()));r['result']='CURRENT_HOME_SCENERY_CAPTURE_PREPARED'
    elif mode=='REFLECTION_CAPTURE':
        assert s.get('capture_actor');s['capture_component'].capture_scene();r['result']='CURRENT_HOME_SCENERY_CAPTURED'
    elif mode=='REFLECTION_SAVE':
        E=U.MaterialEditingLibrary;assert s.get('capture_actor') and not s.get('water');cube=U.RenderingLibrary.render_target_create_static_texture_cube_editor_only(s['rt'],DEST+'/T_HomeLagoon04',U.TextureCompressionSettings.TC_HDR_COMPRESSED,U.TextureMipGenSettings.TMGS_SIMPLE_AVERAGE);assert cube;assert U.EditorAssetLibrary.save_loaded_asset(cube,False)
        assert actors.destroy_actor(s.pop('capture_actor'));s.pop('capture_component');inspection=s['water_inspection'];c=U.find_object(None,inspection['component']);old=c.get_material(0);assert old.get_path_name()==inspection['material'];mat=U.EditorAssetLibrary.duplicate_asset(inspection['parent'],DEST+'/M_HomeWater04');assert mat
        nodes=[n for n in E.get_material_expressions(mat) if isinstance(n,U.MaterialExpressionTextureObject) and n.get_editor_property('texture') and n.get_editor_property('texture').get_name()=='T_HomeLagoon03'];assert len(nodes)==1;nodes[0].set_editor_property('texture',cube)
        errors=list(E.recompile_material(mat));assert not errors,errors;assert U.EditorAssetLibrary.save_loaded_asset(mat,False);mi=U.EditorAssetLibrary.duplicate_asset(old.get_path_name(),DEST+'/MI_HomeWater04');assert mi;E.set_material_instance_parent(mi,mat);E.update_material_instance(mi);assert U.EditorAssetLibrary.save_loaded_asset(mi,False)
        s['water']=dict(actor=c.get_owner().get_path_name(),component=c.get_path_name(),old=old.get_path_name(),new=mi.get_path_name());c.get_owner().modify();c.modify();c.set_material(0,mi);s['water_assets'] += [x.get_path_name() for x in [cube,mat,mi]];N.write(H/'water-binding.json',s['water']);r.update(result='CURRENT_HOME_GEOLOGY_AND_PLANT_REFLECTION_SAVED',compile_errors=errors)
    elif mode=='SAVE':
        assert s and s.get('contacts_verified');after=O.observe(U,V);delta=verify(s,after);mesh=U.load_asset(s['mesh']);assert mesh.get_editor_property('body_setup').get_editor_property('double_sided_geometry');assert U.EditorAssetLibrary.save_loaded_asset(mesh,False)
        assert U.EditorLoadingAndSavingUtils.save_map(world,N.MAP) and U.EditorLoadingAndSavingUtils.load_map(N.MAP);persisted=O.observe(U,V);assert stable(persisted)==stable(after);N.clean_world();s['saved']=True;s['after']=persisted;(H/'world-after.json.gz').write_bytes(gzip.compress(json.dumps(persisted).encode(),mtime=0))
        paths=['unreal/SeaplaneVR/Content/'+p[6:].split('.')[0]+'.uasset' for p in [s['mesh']]+s.get('water_assets',[])];r.update(result='SHORE_FOOT_SAVED_AND_REOPENED_EXACT',world_delta=delta,map_sha256=N.sha(N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap'),packages={p:N.sha(N.ROOT/p) for p in paths},source_blends={'HomeShoreFoot.blend':N.sha(H/'HomeShoreFoot.blend')});N.write(H/'saved-manifest.json',r)
    elif mode=='CLOSE_SAVED':
        assert s and s.get('saved') and stable(O.observe(U,V))==stable(s['after']);N.clean_world();ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);actors.clear_actor_selection_set();r['result']='SAVED_SHORE_INTEGRATION_CLOSED';N.write(H/(run_id+'.json'),r);U.SystemLibrary.execute_console_command(world,'QUIT_EDITOR');return json.dumps(r)
    elif mode.startswith('POSE_'):
        v=read(H/'views.json')[mode[5:].lower()];p=v['position_cm'];d=[b-a for a,b in zip(p,v['target_cm'])];rot=U.Rotator(math.degrees(math.atan2(d[2],math.hypot(d[0],d[1]))),math.degrees(math.atan2(d[1],d[0])),0);ed.set_level_viewport_camera_info(U.Vector(*p),rot);level.editor_set_game_view(True);actors.clear_actor_selection_set();r['result']='SCENERY_CAMERA_SET'
    else:raise ValueError(mode)
    verify(s,O.observe(U,V));N.write(H/(run_id+'.json'),r);return json.dumps(r)
