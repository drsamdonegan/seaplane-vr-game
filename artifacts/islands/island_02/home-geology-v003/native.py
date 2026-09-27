"""Serial Unreal scenery study; no saved-map replacement without integration."""
from pathlib import Path
import json,gzip,os,math,runpy
H=Path(__file__).parent;DEST='/Game/SeaplaneVR/Islands/HomeGeology_V3Trial';KEY='_aaa200_coast';OWNER=None # Fresh H200 editor owner; serial MCP only.
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def stable(w):return runpy.run_path(str(H.with_name('two-island-art-v001')/'native.py'))['stable_world'](w)
def main(N,mode,run_id):
    if mode.startswith('INTEGRATE_'):
        try:return runpy.run_path(str(H/'integrate.py'))['main'](N,mode.removeprefix('INTEGRATE_'),run_id)
        except Exception:
            import traceback
            N.write(H/(run_id+'-failure.json'),dict(error=traceback.format_exc()));raise
    U=N.U;assert os.getpid()==OWNER;world=N.clean_world(mode=='OPEN')
    actors=U.get_editor_subsystem(U.EditorActorSubsystem);ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem)
    O=N.module('assign_production_cockpit');V=N.module('make_navigation_scene');s=getattr(U,KEY,None);r=dict(mode=mode,pid=os.getpid())
    if mode=='OPEN':
        assert s is None
        before=O.observe(U,V);expected=json.loads(gzip.decompress((H.with_name('home-geology-v001')/'world-after.json.gz').read_bytes()));assert stable(before)==stable(expected)
        (H/'world-before.json.gz').write_bytes(gzip.compress(json.dumps(before).encode(),mtime=0))
        names=read(H/'source-candidate.json')['original_sectors'];targets=[]
        for a in actors.get_all_level_actors():
            for c in a.get_components_by_class(U.StaticMeshComponent):
                m=c.get_editor_property('static_mesh')
                if m and m.get_name() in names:
                    targets.append(dict(component=c.get_path_name(),mesh=m.get_path_name(),material=c.get_material(0).get_path_name(),visible=c.is_visible(),hidden=c.get_editor_property('hidden_in_game')))
        assert len(targets)==9 and all(t['visible'] and not t['hidden'] for t in targets)
        assert not U.EditorAssetLibrary.list_assets(DEST,True,False)
        s=dict(before=before,targets=targets,camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view());setattr(U,KEY,s)
        N.write(H/'native-inspection.json',dict(targets=targets,actors=len(before['actors']),destination_empty=True));r['result']='CURRENT_WORLD_INSPECTED_EXACT'
    elif mode=='IMPORT':
        assert s and not s.get('mesh');proof=read(H/'export.json');file=Path(proof['file']);assert N.sha(file)==proof['sha256']
        I=N.module('import_navigation_runtime');I.common.enable_interchange_fbx();override,settings=I.pipeline(file)
        task=U.AssetImportTask();task.filename=str(file);task.destination_path=DEST;task.automated=True;task.save=False;task.replace_existing=False;task.options=override
        U.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task]);U.InterchangeManager.get_interchange_manager_scripted().wait_until_all_tasks_done(False)
        assert len(task.imported_object_paths)==1,task.imported_object_paths
        mesh=U.load_asset(task.imported_object_paths[0]);s['mesh']=mesh.get_path_name();b=mesh.get_bounding_box();q=proof['bounds_cm'];expected=[q[0][0],-q[1][1],q[0][2],q[1][0],-q[0][1],q[1][2]]
        assert max(abs(a-b) for a,b in zip(N.xyz(b.min)+N.xyz(b.max),expected))<.1,(b,expected)
        assert mesh.get_num_triangles(0)==proof['triangles'];mesh.set_material(0,U.load_asset(s['targets'][0]['material']))
        r.update(result='NATIVE_CENTIMETRE_BOUNDS_VERIFIED',mesh=s['mesh'],triangles=mesh.get_num_triangles(0),bounds_min=N.xyz(b.min),bounds_max=N.xyz(b.max),production_ready=False)
    elif mode=='SHOW':
        assert s and s.get('mesh') and not s.get('actor')
        for t in s['targets']:
            c=U.find_object(None,t['component']);c.set_visibility(False);c.set_hidden_in_game(True)
        a=actors.spawn_actor_from_class(U.StaticMeshActor,U.Vector(0,-9025,0));a.set_actor_label('HomeEastGeology03_Preview');c=a.get_component_by_class(U.StaticMeshComponent);c.set_static_mesh(U.load_asset(s['mesh']));c.set_material(0,U.load_asset(s['targets'][0]['material']));c.set_collision_enabled(U.CollisionEnabled.NO_COLLISION)
        a.set_actor_scale3d(U.Vector(1,1,1));s['actor']=a;r.update(result='UNSAVED_SCENERY_PREVIEW',collision_ready=False)
    elif mode=='REVERT':
        assert s
        if s.get('actor'):actors.destroy_actor(s.pop('actor'))
        for t in s['targets']:
            c=U.find_object(None,t['component']);c.set_visibility(t['visible']);c.set_hidden_in_game(t['hidden'])
        assert stable(O.observe(U,V))==stable(s['before']);r['result']='ORIGINAL_SCENERY_RESTORED_EXACT'
    elif mode=='ASSET_INSPECT':
        assert s and s.get('mesh');rows=[];sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem)
        for a in actors.get_all_level_actors():
            if a.get_actor_label() not in ['NavRuntime_'+p+'_SM_NAV_'+n for p in ['COLQ','COLV'] for n in ['OuterCliff_R','OuterCliff_Rear_R']]:continue
            c=a.get_component_by_class(U.StaticMeshComponent);m=c.get_editor_property('static_mesh');body=m.get_editor_property('body_setup')
            data=U.ProceduralMeshLibrary.get_section_from_static_mesh(m,0,0);payload=dict(vertices=[N.xyz(v) for v in data[0]],triangles=list(data[1]))
            (H/(m.get_name()+'.json.gz')).write_bytes(gzip.compress(json.dumps(payload).encode(),mtime=0))
            rows.append(dict(label=a.get_actor_label(),mesh=m.get_path_name(),triangles=m.get_num_triangles(0),lods=m.get_num_lods(),collision=str(c.get_collision_enabled()),complexity=str(body.get_editor_property('collision_trace_flag')),convex_count=body.get_agg_geom_count(U.KAggCollisionShape.CONVEX) if hasattr(body,'get_agg_geom_count') else None))
        mesh=U.load_asset(s['mesh']);r.update(result='INTEGRATION_ASSETS_INSPECTED',colliders=rows,candidate_lod_counts=[mesh.get_num_triangles(i) for i in range(mesh.get_num_lods())],candidate_lod_screens=list(sub.get_lod_screen_sizes(mesh)))
        assert len(rows)==4
    elif mode=='LOD_BUILD':
        assert s and s.get('mesh');mesh=U.load_asset(s['mesh']);sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem)
        assert mesh.get_num_lods()==1 and mesh.get_num_triangles(0)==read(H/'export.json')['triangles']
        settings=U.Array(U.StaticMeshReductionSettings)
        for fraction in [1,.40,.15,.05,.015]:
            item=U.StaticMeshReductionSettings();item.percent_triangles=fraction;settings.append(item)
        options=U.StaticMeshReductionOptions();options.reduction_settings=settings;options.auto_compute_lod_screen_size=False
        assert sub.set_lods(mesh,options)==5;assert sub.set_lod_screen_sizes(mesh,[1,.60,.30,.15,.06])
        counts=[mesh.get_num_triangles(i) for i in range(5)];assert counts[0]==read(H/'export.json')['triangles'] and all(a>b>0 for a,b in zip(counts,counts[1:]))
        r.update(result='DISTANCE_LODS_GENERATED_REVIEW_PENDING',triangles=counts,screens=list(sub.get_lod_screen_sizes(mesh)),saved=False)
    elif mode.startswith('LOD_FORCE_'):
        assert s and s.get('actor');value=int(mode.rsplit('_',1)[-1]);assert 0<=value<=5
        c=s['actor'].get_component_by_class(U.StaticMeshComponent);c.set_forced_lod_model(value);r.update(result='REVIEW_LOD_SET',model=value)
    elif mode=='SAVE_SOURCE_ASSET':
        assert s and s.get('mesh') and not s.get('actor');assert stable(O.observe(U,V))==stable(s['before'])
        mesh=U.load_asset(s['mesh']);assert mesh.get_num_lods()==5
        assert U.EditorAssetLibrary.save_loaded_asset(mesh,False);s['saved_mesh']=s['mesh']
        r.update(result='UNBOUND_REVIEWED_COAST_ASSET_SAVED',mesh=s['mesh'],triangles=[mesh.get_num_triangles(i) for i in range(5)],production_map_changed=False,collision_ready=False)
    elif mode=='FOLIAGE_INSPECT':
        assert s;rows=[]
        for a in actors.get_all_level_actors():
            if not a.get_actor_label().startswith('NAV_Veg_SM_Veg_broadleaf'):continue
            c=a.get_component_by_class(U.HierarchicalInstancedStaticMeshComponent);m=c.get_editor_property('static_mesh')
            rows.append(dict(label=a.get_actor_label(),actor=a.get_path_name(),component=c.get_path_name(),count=c.get_instance_count(),mesh=m.get_path_name(),start=c.get_editor_property('instance_start_cull_distance'),end=c.get_editor_property('instance_end_cull_distance'),min_draw=c.get_editor_property('min_draw_distance'),cached_max=c.get_editor_property('cached_max_draw_distance'),ld_max=c.get_editor_property('ld_max_draw_distance'),never_cull=c.get_editor_property('never_distance_cull'),lod_screens=list(U.get_editor_subsystem(U.StaticMeshEditorSubsystem).get_lod_screen_sizes(m))))
        N.write(H/'foliage-inspection.json',rows);r.update(result='DISTANT_CANOPY_INSPECTED',groups=len(rows))
    elif mode=='CLOSE':
        assert s and not s.get('actor');assert stable(O.observe(U,V))==stable(s['before'])
        if s.get('mesh') and not s.get('saved_mesh'):
            assert not U.EditorAssetLibrary.find_package_referencers_for_asset(s['mesh'],True);assert U.EditorAssetLibrary.delete_asset(s.pop('mesh'))
        assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);assert stable(O.observe(U,V))==stable(s['before'])
        ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);actors.clear_actor_selection_set();N.clean_world()
        r['result']='SCENERY_STUDY_CLOSED_ORIGINAL_MAP_EXACT';N.write(H/(run_id+'.json'),r);U.SystemLibrary.execute_console_command(U.get_editor_subsystem(U.UnrealEditorSubsystem).get_editor_world(),'QUIT_EDITOR');return json.dumps(r)
    elif mode.startswith('POSE_'):
        assert s;v=read(H/'views.json')[mode[5:].lower()];p=U.Vector(*v['position_cm']);d=U.Vector(*v['target_cm'])-p;rot=U.Rotator(pitch=math.degrees(math.atan2(d.z,math.hypot(d.x,d.y))),yaw=math.degrees(math.atan2(d.y,d.x)),roll=0)
        actors.clear_actor_selection_set();level.editor_set_game_view(True);ed.set_level_viewport_camera_info(p,rot);level.editor_invalidate_viewports();r.update(result='SCENERY_VIEW_SET',position_cm=N.xyz(p))
    else:raise ValueError(mode)
    N.write(H/(run_id+'.json'),r);return json.dumps(r)
