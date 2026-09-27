"""Fresh home-lagoon geometry inspection and reversible serial MCP preview."""
from pathlib import Path
import json,gzip,os,math,runpy,copy
H=Path(__file__).parent;KEY='_aaa201_lagoon';OWNER=None
DEST='/Game/SeaplaneVR/Islands/HomeLagoonGeology_V1Trial'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def stable(w):return runpy.run_path(str(H.with_name('two-island-art-v001')/'native.py'))['stable_world'](w)

def validate(s,w):
    a=copy.deepcopy(w);assert set(a['actors'])==set(s['before']['actors'])
    for row in read(H/'matching-component-inspection.json'):
        path=row['component'];ap=path.rsplit('.',1)[0];old=s['before']['actors'][ap];now=a['actors'][ap];c=now['components'][path]
        assert now['transform'][:7]==old['transform'][:7] and now['transform'][7:]==[1.,1.,1.]
        now['transform']=old['transform'];assert c['mesh']==s['mesh'];c['mesh']=old['components'][path]['mesh']
        for key in ['relative_transform','world_transform']:
            assert c[key][:7]==old['components'][path][key][:7] and c[key][7:]==[1.,1.,1.]
            c[key]=old['components'][path][key]
        if row['label'].startswith('NavRuntime_COLQ_'):
            assert not c['visible'] and c['hidden_in_game'] and not c['override_materials']
            assert c['materials']==s['target']['materials']
            c['materials']=old['components'][path]['materials']
    if stable(a)!=stable(s['before']):
        (H/'unexpected-world.json.gz').write_bytes(gzip.compress(json.dumps(stable(a)).encode(),mtime=0))
        raise AssertionError('World delta extends beyond two mesh/scale bindings')
    return dict(actors=len(w['actors']),changed_mesh_and_scale_bindings=2,all_other_world_fields_exact=True)
def main(N,mode,run_id):
    U=N.U;assert os.getpid()==OWNER;N.clean_world(mode=='OPEN')
    actors=U.get_editor_subsystem(U.EditorActorSubsystem);ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem)
    O=N.module('assign_production_cockpit');V=N.module('make_navigation_scene');s=getattr(U,KEY,None);r=dict(mode=mode,pid=os.getpid())
    if mode=='OPEN':
        assert s is None
        before=O.observe(U,V);expected=json.loads(gzip.decompress((H.with_name('home-geology-v003')/'world-after.json.gz').read_bytes()))
        assert stable(before)==stable(expected)
        (H/'world-before.json.gz').write_bytes(gzip.compress(json.dumps(before).encode(),mtime=0))
        rows=[]
        for a in actors.get_all_level_actors():
            if a.get_actor_label() not in ['SM_CliffStructure_02A','SM_ContinuousCliff_02B','SM_CliffMass_01','SM_CliffMass_04','SM_CliffMass_Rear03']:continue
            c=a.get_component_by_class(U.StaticMeshComponent);m=c.get_editor_property('static_mesh');bounds=a.get_actor_bounds(False)
            rows.append(dict(label=a.get_actor_label(),actor=a.get_path_name(),component=c.get_path_name(),mesh=m.get_path_name(),position=N.xyz(a.get_actor_location()),scale=N.xyz(a.get_actor_scale3d()),bounds_center=N.xyz(bounds[0]),bounds_extent=N.xyz(bounds[1]),lods=[m.get_num_triangles(i) for i in range(m.get_num_lods())],sections=m.get_num_sections(0),materials=[c.get_material(i).get_path_name() for i in range(c.get_num_materials())],collision=str(c.get_collision_enabled())))
        assert len(rows)==5
        s=dict(before=before,targets=rows,camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view());setattr(U,KEY,s)
        N.write(H/'native-inspection.json',dict(actors=len(before['actors']),targets=rows,selected=[a.get_path_name() for a in actors.get_selected_level_actors()]));r['result']='CURRENT_WORLD_INSPECTED_EXACT'
    elif mode=='GEOMETRY':
        assert s;rows=[]
        for row in s['targets']:
            m=U.load_asset(row['mesh']);sections=[]
            for i in range(m.get_num_sections(0)):
                d=U.ProceduralMeshLibrary.get_section_from_static_mesh(m,0,i)
                sections.append(dict(vertices=[N.xyz(v) for v in d[0]],triangles=list(d[1])))
            f=H/(row['label']+'-mesh.json.gz');f.write_bytes(gzip.compress(json.dumps(dict(metadata=row,sections=sections)).encode(),mtime=0));rows.append(dict(file=f.name,sha256=N.sha(f)))
        N.write(H/'geometry-manifest.json',rows);r.update(result='NATIVE_GEOMETRY_INSPECTED',meshes=len(rows))
    elif mode=='IMPORT':
        assert s and not s.get('mesh') and not U.EditorAssetLibrary.list_assets(DEST,True,False)
        proof=read(H/'export.json');file=Path(proof['file']);assert N.sha(file)==proof['sha256']
        I=N.module('import_navigation_runtime');I.common.enable_interchange_fbx();override,settings=I.pipeline(file)
        task=U.AssetImportTask();task.filename=str(file);task.destination_path=DEST;task.automated=True;task.save=False;task.replace_existing=False;task.options=override
        U.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task]);U.InterchangeManager.get_interchange_manager_scripted().wait_until_all_tasks_done(False)
        assert len(task.imported_object_paths)==1,task.imported_object_paths
        mesh=U.load_asset(task.imported_object_paths[0]);s['mesh']=mesh.get_path_name();b=mesh.get_bounding_box();q=proof['bounds_cm'];expected=[q[0][0],-q[1][1],q[0][2],q[1][0],-q[0][1],q[1][2]]
        assert max(abs(a-b) for a,b in zip(N.xyz(b.min)+N.xyz(b.max),expected))<.1,(b,expected)
        assert mesh.get_num_triangles(0)==proof['triangles']
        t=next(t for t in s['targets'] if t['label']=='SM_ContinuousCliff_02B');s['target']=t
        for i in range(len(t['materials'])):mesh.set_material(i,U.load_asset(t['materials'][i]))
        r.update(result='NATIVE_CENTIMETRE_BOUNDS_VERIFIED',mesh=s['mesh'],triangles=mesh.get_num_triangles(0),bounds_min=N.xyz(b.min),bounds_max=N.xyz(b.max),production_ready=False)
    elif mode=='SHOW':
        assert s and s.get('mesh') and not s.get('actor');t=s['target'];c=U.find_object(None,t['component'])
        s['target_flags']=dict(visible=c.is_visible(),hidden=c.get_editor_property('hidden_in_game'));c.set_visibility(False);c.set_hidden_in_game(True)
        a=actors.spawn_actor_from_class(U.StaticMeshActor,U.Vector(0,-9025,0));a.set_actor_label('HomeLagoonLimestone01_Preview');c=a.get_component_by_class(U.StaticMeshComponent);c.set_static_mesh(U.load_asset(s['mesh']));c.set_collision_profile_name('NoCollision');c.set_collision_enabled(U.CollisionEnabled.NO_COLLISION)
        for i,path in enumerate(t['materials']):c.set_material(i,U.load_asset(path))
        a.set_actor_scale3d(U.Vector(1,1,1));s['actor']=a;r.update(result='UNSAVED_HOME_LAGOON_PREVIEW',collision_ready=False)
    elif mode=='LOD_BUILD':
        assert s and s.get('mesh');mesh=U.load_asset(s['mesh']);sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem)
        assert mesh.get_num_lods()==1
        settings=U.Array(U.StaticMeshReductionSettings)
        for fraction in [1,.40,.15,.05,.015]:
            item=U.StaticMeshReductionSettings();item.percent_triangles=fraction;settings.append(item)
        options=U.StaticMeshReductionOptions();options.reduction_settings=settings;options.auto_compute_lod_screen_size=False
        assert sub.set_lods(mesh,options)==5;assert sub.set_lod_screen_sizes(mesh,[1,.60,.30,.15,.06])
        counts=[mesh.get_num_triangles(i) for i in range(5)];assert counts[0]==read(H/'export.json')['triangles'] and all(a>b>0 for a,b in zip(counts,counts[1:]))
        r.update(result='DISTANCE_LODS_GENERATED',triangles=counts,screens=list(sub.get_lod_screen_sizes(mesh)))
    elif mode=='INSPECT_COLLISION':
        assert s;I=N.module('import_navigation_runtime');mesh=U.load_asset(s['mesh']);old=U.load_asset(s['target']['mesh'])
        r.update(result='COLLISION_INSPECTED',original=I.common.collision_facts(old),candidate=I.common.collision_facts(mesh))
    elif mode=='APPLY':
        assert s and not s.get('actor') and stable(O.observe(U,V))==stable(s['before'])
        mesh=U.load_asset(s['mesh']);assert mesh.get_num_lods()==5;sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem)
        mesh.get_editor_property('body_setup').set_editor_property('collision_trace_flag',U.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
        for section in range(mesh.get_num_sections(0)):sub.enable_section_collision(mesh,True,0,section)
        for row in read(H/'matching-component-inspection.json'):
            c=U.find_object(None,row['component']);a=c.get_owner();assert c.get_editor_property('static_mesh').get_path_name()==row['mesh']
            a.modify();c.modify();c.set_static_mesh(mesh);a.set_actor_scale3d(U.Vector(1,1,1))
        s['applied']=True;r.update(result='REVIEWED_SURFACE_AND_MATCHING_CONTACTS_APPLIED',world_delta=validate(s,O.observe(U,V)))
    elif mode=='CONTACT':
        assert s and s.get('applied');Q=N.module('probe_journey_spawn');hits=[];world=ed.get_editor_world()
        for row in read(H/'matching-component-inspection.json'):
            target=row['component'].rsplit('.',1)[0];ignored=[a for a in actors.get_all_level_actors() if a.get_path_name()!=target]
            for ray in read(H/'contact-rays.json'):
                hit=Q.hit_record(U,U.SystemLibrary.line_trace_single_by_profile(world,U.Vector(*ray['start_cm']),U.Vector(*ray['end_cm']),U.Name('BlockAll'),True,ignored,U.DrawDebugTrace.NONE,False))
                assert hit['blocking_hit'] and hit['actor']==target,(target,ray,hit)
                error=math.dist(hit['impact_point_cm'],ray['expected_cm']);assert error<.2,(target,error)
                hits.append(dict(actor=target,error_cm=error,impact_point_cm=hit['impact_point_cm']))
        s['contacts_verified']=True;r.update(result='STATIC_SURFACE_CONTACTS_PASS',rays=len(hits),maximum_error_cm=max(h['error_cm'] for h in hits),hits=hits,flight_testing=False)
    elif mode=='VALIDATE':
        assert s and s.get('applied');r.update(result='TWO_BINDING_SCOPE_PASS',world_delta=validate(s,O.observe(U,V)))
    elif mode=='SAVE':
        assert s and s.get('contacts_verified');after=O.observe(U,V);delta=validate(s,after)
        assert U.EditorAssetLibrary.save_loaded_asset(U.load_asset(s['mesh']),False)
        assert U.EditorLoadingAndSavingUtils.save_map(ed.get_editor_world(),N.MAP);assert U.EditorLoadingAndSavingUtils.load_map(N.MAP)
        persisted=O.observe(U,V);assert stable(persisted)==stable(after);N.clean_world();s['saved']=True;s['after']=persisted
        (H/'world-after.json.gz').write_bytes(gzip.compress(json.dumps(persisted).encode(),mtime=0))
        r.update(result='LAGOON_GEOMETRY_SAVED_AND_REOPENED_EXACT',world_delta=delta,map_sha256=N.sha(N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap'))
    elif mode=='CLOSE_SAVED':
        assert s and s.get('saved') and stable(O.observe(U,V))==stable(s['after']);N.clean_world()
        ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);actors.clear_actor_selection_set()
        r['result']='SAVED_LAGOON_INTEGRATION_CLOSED';N.write(H/(run_id+'.json'),r);U.SystemLibrary.execute_console_command(ed.get_editor_world(),'QUIT_EDITOR');return json.dumps(r)
    elif mode=='REVERT':
        assert s and s.get('actor');actors.destroy_actor(s.pop('actor'));c=U.find_object(None,s['target']['component']);flags=s['target_flags'];c.set_visibility(flags['visible']);c.set_hidden_in_game(flags['hidden'])
        assert stable(O.observe(U,V))==stable(s['before']);r['result']='ORIGINAL_SCENERY_RESTORED_EXACT'
    elif mode.startswith('POSE_'):
        assert s;v=read(H/'views.json')[mode[5:].lower()];p=U.Vector(*v['position_cm']);d=U.Vector(*v['target_cm'])-p
        rot=U.Rotator(pitch=math.degrees(math.atan2(d.z,math.hypot(d.x,d.y))),yaw=math.degrees(math.atan2(d.y,d.x)),roll=0)
        actors.clear_actor_selection_set();level.editor_set_game_view(True);ed.set_level_viewport_camera_info(p,rot);level.editor_invalidate_viewports();r['result']='SCENERY_CAMERA_SET'
    elif mode=='CLOSE':
        assert s and not s.get('actor') and stable(O.observe(U,V))==stable(s['before'])
        if s.get('mesh'):
            assert not U.EditorAssetLibrary.find_package_referencers_for_asset(s['mesh'],True);assert U.EditorAssetLibrary.delete_asset(s.pop('mesh'))
            assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);assert stable(O.observe(U,V))==stable(s['before'])
        ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);actors.clear_actor_selection_set();N.clean_world()
        r['result']='READ_ONLY_INSPECTION_CLOSED';N.write(H/(run_id+'.json'),r)
        U.SystemLibrary.execute_console_command(ed.get_editor_world(),'QUIT_EDITOR');return json.dumps(r)
    else:raise ValueError(mode)
    N.write(H/(run_id+'.json'),r);return json.dumps(r)
