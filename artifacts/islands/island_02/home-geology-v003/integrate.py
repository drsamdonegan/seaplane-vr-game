"""Serial Unreal integration of the reviewed coast and matching static contacts."""
from pathlib import Path
import json,gzip,os,runpy,math,copy
H=Path(__file__).parent;DEST='/Game/SeaplaneVR/Islands/HomeGeology_V3Trial';KEY='_aaa200_integration';OWNER=None
COAST=DEST+'/HomeCoastFaired03.HomeCoastFaired03'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def stable(w):return runpy.run_path(str(H.with_name('two-island-art-v001')/'native.py'))['stable_world'](w)

def validate(N,s,w):
    a=copy.deepcopy(w);before=s['before'];new=set(a['actors'])-set(before['actors']);assert new==set(s['new_actors'].values())
    for kind,path in s['new_actors'].items():
        row=a['actors'].pop(path);assert row['transform']==[0.,-9025.,0.,0.,0.,0.,1.,1.,1.,1.]
        c=next(v for v in row['components'].values() if v['class']=='/Script/Engine.StaticMeshComponent')
        assert c['mesh']==(COAST if kind=='render' else s['collisions'][kind])
        if kind=='render':
            assert c['visible'] and not c['hidden_in_game'] and c['render_in_main_pass'] and 'NO_COLLISION' in c['collision_enabled']
            assert c['materials']==[s['targets'][0]['material']]
        else:
            assert not c['visible'] and c['hidden_in_game'] and not c['render_in_main_pass'] and not c['cast_shadow'] and not c['simulating_physics']
            ref=s['old_colliders'][kind][0]['facts']
            for k in ['collision_enabled','collision_profile','collision_object_type','collision_responses']:assert c[k]==ref[k],(kind,k,c[k],ref[k])
    for t in s['targets']:
        path=t['component'];actor=path.rsplit('.',1)[0];c=a['actors'][actor]['components'][path];old=before['actors'][actor]['components'][path]
        assert c['visible'] is False and c['hidden_in_game'] is True and c['observable_render_eligible'] is False
        for k in ['visible','hidden_in_game','observable_render_eligible']:c[k]=old[k]
    for group in s['old_colliders'].values():
        for t in group:
            path=t['component'];actor=path.rsplit('.',1)[0];c=a['actors'][actor]['components'][path];old=before['actors'][actor]['components'][path]
            assert 'NO_COLLISION' in c['collision_enabled'];c['collision_enabled']=old['collision_enabled']
            # Unreal marks the disabled old profile Custom when changing only
            # CollisionEnabled; every response/object-channel field stays exact.
            assert c['collision_profile']=='Custom';c['collision_profile']=old['collision_profile']
    if stable(a)!=stable(before):
        (H/'integration-normalized-actual.json.gz').write_bytes(gzip.compress(json.dumps(stable(a)).encode(),mtime=0))
        (H/'integration-normalized-before.json.gz').write_bytes(gzip.compress(json.dumps(stable(before)).encode(),mtime=0))
        raise AssertionError('Unexpected world change outside reviewed coast replacement')
    return dict(original_actors=len(before['actors']),current_actors=len(w['actors']),hidden_render_components=9,disabled_old_colliders=4,new_actors=3,all_other_world_fields_exact=True)

def main(N,mode,run_id):
    U=N.U;assert os.getpid()==OWNER;world=N.clean_world(mode=='OPEN');actors=U.get_editor_subsystem(U.EditorActorSubsystem);ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem)
    O=N.module('assign_production_cockpit');V=N.module('make_navigation_scene');s=getattr(U,KEY,None);r=dict(mode=mode,pid=os.getpid())
    if mode=='OPEN':
        assert s is None;before=O.observe(U,V);expected=json.loads(gzip.decompress((H/'world-before.json.gz').read_bytes()));assert stable(before)==stable(expected)
        coast=U.load_asset(COAST);assert [coast.get_num_triangles(i) for i in range(coast.get_num_lods())]==read(H/'aaa200-lod-build.json')['triangles']
        targets=read(H/'native-inspection.json')['targets'];old_colliders={}
        for kind in ['COLQ','COLV']:
            old_colliders[kind]=[]
            for path,a in before['actors'].items():
                if a['label'] not in ['NavRuntime_'+kind+'_SM_NAV_'+name for name in ['OuterCliff_R','OuterCliff_Rear_R']]:continue
                component,facts=next((k,v) for k,v in a['components'].items() if v['class']=='/Script/Engine.StaticMeshComponent');old_colliders[kind].append(dict(component=component,facts=facts))
            assert len(old_colliders[kind])==2
        for row in read(H/'collision-export.json')['rows']:assert not U.EditorAssetLibrary.does_asset_exist(DEST+'/'+row['name'])
        s=dict(before=before,targets=targets,old_colliders=old_colliders,camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view(),collisions={},new_actors={});setattr(U,KEY,s)
        r.update(result='FRESH_RENDER_ASSET_AND_BASELINE_VERIFIED',actors=len(before['actors']),render_lods=coast.get_num_lods())
    elif mode.startswith('IMPORT_'):
        assert s;kind=mode.removeprefix('IMPORT_');assert kind in ['COLQ','COLV'] and kind not in s['collisions']
        row=next(x for x in read(H/'collision-export.json')['rows'] if x['name'].startswith(kind));file=Path(row['file']);assert N.sha(file)==row['sha256']
        I=N.module('import_navigation_runtime');I.common.enable_interchange_fbx();override,settings=I.pipeline(file)
        task=U.AssetImportTask();task.filename=str(file);task.destination_path=DEST;task.automated=True;task.save=False;task.replace_existing=False;task.options=override
        U.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task]);U.InterchangeManager.get_interchange_manager_scripted().wait_until_all_tasks_done(False)
        assert len(task.imported_object_paths)==1;mesh=U.load_asset(task.imported_object_paths[0]);s['collisions'][kind]=mesh.get_path_name()
        assert mesh.get_num_triangles(0)==row['triangles'];b=mesh.get_bounding_box();q=row['bounds_cm'];expected=[q[0][0],-q[1][1],q[0][2],q[1][0],-q[0][1],q[1][2]];assert max(abs(a-b) for a,b in zip(N.xyz(b.min)+N.xyz(b.max),expected))<.1
        mesh.get_editor_property('body_setup').set_editor_property('collision_trace_flag',U.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
        for section in range(mesh.get_num_sections(0)):sub.enable_section_collision(mesh,True,0,section)
        facts=I.common.collision_facts(mesh);assert facts['simple_count']==0 and 'USE_COMPLEX_AS_SIMPLE' in facts['complexity'].upper()
        r.update(result='MATCHING_COLLIDER_IMPORTED',mesh=mesh.get_path_name(),triangles=mesh.get_num_triangles(0),collision=facts)
    elif mode=='APPLY':
        assert s and len(s['collisions'])==2 and not s['new_actors']
        for t in s['targets']:
            c=U.find_object(None,t['component']);c.set_visibility(False);c.set_hidden_in_game(True)
        for rows in s['old_colliders'].values():
            for t in rows:U.find_object(None,t['component']).set_collision_enabled(U.CollisionEnabled.NO_COLLISION)
        for kind in ['render','COLQ','COLV']:
            a=actors.spawn_actor_from_class(U.StaticMeshActor,U.Vector(0,-9025,0));a.set_actor_label('HomeEastGeology03_'+kind);a.set_actor_scale3d(U.Vector(1,1,1));c=a.get_component_by_class(U.StaticMeshComponent);c.set_static_mesh(U.load_asset(COAST if kind=='render' else s['collisions'][kind]))
            if kind=='render':c.set_material(0,U.load_asset(s['targets'][0]['material']));c.set_collision_profile_name(U.Name('NoCollision'));c.set_collision_enabled(U.CollisionEnabled.NO_COLLISION)
            else:
                c.set_collision_profile_name(U.Name(s['old_colliders'][kind][0]['facts']['collision_profile']));c.set_collision_enabled(U.CollisionEnabled.QUERY_ONLY if kind=='COLQ' else U.CollisionEnabled.QUERY_AND_PHYSICS)
                c.set_visibility(False);c.set_hidden_in_game(True);c.set_editor_property('render_in_main_pass',False);c.set_cast_shadow(False)
            s['new_actors'][kind]=a.get_path_name()
        r.update(result='COAST_AND_CONTACTS_APPLIED_UNSAVED',world_delta=validate(N,s,O.observe(U,V)))
    elif mode=='CONTACT':
        assert s and len(s['new_actors'])==3;Q=N.module('probe_journey_spawn');rays=read(H/'contact-rays.json');hits=[]
        for kind in ['COLQ','COLV']:
            target=s['new_actors'][kind];ignored=[a for a in actors.get_all_level_actors() if a.get_path_name()!=target]
            for ray in rays:
                hit=Q.hit_record(U,U.SystemLibrary.line_trace_single_by_profile(world,U.Vector(*ray['start_cm']),U.Vector(*ray['end_cm']),U.Name('BlockAll'),True,ignored,U.DrawDebugTrace.NONE,False))
                assert hit['blocking_hit'] and hit['actor']==target,(kind,ray,hit)
                error=math.dist(hit['impact_point_cm'],ray['expected_cm']);assert error<.2,(kind,error)
                hits.append(dict(kind=kind,impact_point_cm=hit['impact_point_cm'],error_cm=error))
        s['contacts_verified']=True;r.update(result='STATIC_RENDER_CONTACT_CORRESPONDENCE_PASS',rays=len(hits),maximum_error_cm=max(h['error_cm'] for h in hits),hits=hits,flight_testing=False)
    elif mode=='VALIDATE':
        assert s;r.update(result='INTEGRATION_SCOPE_VALIDATED',world_delta=validate(N,s,O.observe(U,V)))
    elif mode=='INSPECT_PERSISTENCE':
        assert s;observed=O.observe(U,V)
        r.update(result='PERSISTENCE_INSPECTED',new_actors={kind:observed['actors'][path] for kind,path in s['new_actors'].items()})
        (H/'persistence-observed.json.gz').write_bytes(gzip.compress(json.dumps(observed).encode(),mtime=0))
    elif mode=='FIX_RENDER_PROFILE':
        assert s;actor=U.find_object(None,s['new_actors']['render']);c=actor.get_component_by_class(U.StaticMeshComponent);assert c.get_editor_property('static_mesh').get_path_name()==COAST
        actor.modify();c.modify();c.set_collision_profile_name(U.Name('NoCollision'));c.set_collision_enabled(U.CollisionEnabled.NO_COLLISION)
        r.update(result='EXPLICIT_RENDER_ONLY_PROFILE_SET',world_delta=validate(N,s,O.observe(U,V)))
    elif mode=='SAVE':
        assert s and s.get('contacts_verified');after=O.observe(U,V);delta=validate(N,s,after)
        (H/'world-before-save.json.gz').write_bytes(gzip.compress(json.dumps(after).encode(),mtime=0))
        for path in s['collisions'].values():assert U.EditorAssetLibrary.save_loaded_asset(U.load_asset(path),False)
        assert U.EditorLoadingAndSavingUtils.save_map(world,N.MAP);assert U.EditorLoadingAndSavingUtils.load_map(N.MAP)
        persisted=O.observe(U,V);assert stable(persisted)==stable(after);N.clean_world();s['saved']=True;s['after']=persisted
        (H/'world-after.json.gz').write_bytes(gzip.compress(json.dumps(persisted).encode(),mtime=0));N.write(H/'integration-bindings.json',dict(render=COAST,collisions=s['collisions'],actors=s['new_actors']))
        r.update(result='COAST_SAVED_AND_REOPENED_EXACT',world_delta=delta,map_sha256=N.sha(N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap'))
    elif mode.startswith('POSE_'):
        assert s;v=read(H/'views.json')[mode[5:].lower()];p=U.Vector(*v['position_cm']);d=U.Vector(*v['target_cm'])-p;rot=U.Rotator(pitch=math.degrees(math.atan2(d.z,math.hypot(d.x,d.y))),yaw=math.degrees(math.atan2(d.y,d.x)),roll=0)
        actors.clear_actor_selection_set();level.editor_set_game_view(True);ed.set_level_viewport_camera_info(p,rot);level.editor_invalidate_viewports();r['result']='SCENERY_VIEW_SET'
    elif mode=='CLOSE':
        assert s and s.get('saved');assert stable(O.observe(U,V))==stable(s['after']);N.clean_world();ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);actors.clear_actor_selection_set()
        r['result']='SAVED_INTEGRATION_CLOSED';N.write(H/(run_id+'.json'),r);U.SystemLibrary.execute_console_command(world,'QUIT_EDITOR');return json.dumps(r)
    else:raise ValueError(mode)
    N.write(H/(run_id+'.json'),r);return json.dumps(r)
