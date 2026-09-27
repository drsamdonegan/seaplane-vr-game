"""Serial fresh inspection for the remaining home lagoon walls."""
from pathlib import Path
import os,json,gzip,math,runpy,copy
H=Path(__file__).parent;KEY='_aaa202_lagoon';OWNER=None
DEST='/Game/SeaplaneVR/Islands/HomeLagoonGeology_V2'
DELIVERY=['Rear03','East01','West04']
NAMES=['SM_CliffStructure_02A','SM_CliffMass_Rear03','SM_CliffMass_01','SM_CliffMass_04']
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def stable(w):return runpy.run_path(str(H.with_name('two-island-art-v001')/'native.py'))['stable_world'](w)

def validate(s,w):
    a=copy.deepcopy(w);assert set(a['actors'])==set(s['before']['actors']);count=0
    for t in s['targets']:
        if t['key'] not in DELIVERY:continue
        for row in t['matches']:
            ap=row['actor'];cp=row['component'];old=s['before']['actors'][ap];now=a['actors'][ap];c=now['components'][cp];count+=1
            assert now['transform'][:7]==old['transform'][:7] and now['transform'][7:]==[1.,1.,1.];now['transform']=old['transform']
            assert c['mesh']==s['meshes'][t['key']];c['mesh']=old['components'][cp]['mesh']
            for key in ['relative_transform','world_transform']:
                assert c[key][:7]==old['components'][cp][key][:7] and c[key][7:]==[1.,1.,1.];c[key]=old['components'][cp][key]
            if row['label'].startswith('NavRuntime_COL'):
                assert not c['visible'] and c['hidden_in_game'] and not c['override_materials']
                assert all(x==t['materials'][0] for x in c['materials']);c['materials']=old['components'][cp]['materials']
    assert count==9
    if stable(a)!=stable(s['before']):
        (H/'unexpected-world.json.gz').write_bytes(gzip.compress(json.dumps(stable(a)).encode(),mtime=0));raise AssertionError('Unexpected world delta outside nine mesh/scale bindings')
    return dict(actors=len(w['actors']),changed_mesh_and_scale_bindings=count,all_other_world_fields_exact=True,beach02A_unchanged=True)
def main(N,mode,run_id):
    U=N.U;assert os.getpid()==OWNER;world=N.clean_world(mode=='OPEN');actors=U.get_editor_subsystem(U.EditorActorSubsystem);ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem)
    O=N.module('assign_production_cockpit');V=N.module('make_navigation_scene');s=getattr(U,KEY,None);r=dict(mode=mode,pid=os.getpid())
    if mode=='OPEN':
        assert s is None;before=O.observe(U,V);expected=json.loads(gzip.decompress((H.with_name('home-lagoon-geology-v001')/'world-after.json.gz').read_bytes()));assert stable(before)==stable(expected)
        targets=[]
        for ap,a in before['actors'].items():
            if a['label'] not in NAMES:continue
            cp,c=next((cp,c) for cp,c in a['components'].items() if c.get('mesh'));m=U.load_asset(c['mesh'])
            matches=[]
            for bp,b in before['actors'].items():
                for dp,d in b['components'].items():
                    if d.get('mesh')==c['mesh']:matches.append(dict(actor=bp,label=b['label'],component=dp,facts=d,transform=b['transform']))
            targets.append(dict(label=a['label'],actor=ap,component=cp,mesh=c['mesh'],materials=c['materials'],transform=a['transform'],sections=m.get_num_sections(0),triangles=m.get_num_triangles(0),matches=matches))
        assert len(targets)==4
        for t in targets:t['key']=next(w['key'] for w in read(H/'config.json')['walls'] if w['label']==t['label'])
        s=dict(before=before,targets=targets,meshes={},camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view());setattr(U,KEY,s)
        (H/'world-before.json.gz').write_bytes(gzip.compress(json.dumps(before).encode(),mtime=0));N.write(H/'inspection.json',dict(targets=targets,backing=[a for a in before['actors'].values() if a['label']=='NavRuntime_COLV_SM_NAV_InteriorCliff_02']))
        r.update(result='CURRENT_677ACTOR_WORLD_AND_FOUR_WALLS_INSPECTED',targets=[dict(label=t['label'],triangles=t['triangles'],matching_components=len(t['matches'])) for t in targets])
    elif mode=='GEOMETRY':
        assert s;rows=[]
        for t in s['targets']:
            m=U.load_asset(t['mesh']);sections=[]
            for i in range(m.get_num_sections(0)):
                d=U.ProceduralMeshLibrary.get_section_from_static_mesh(m,0,i);sections.append(dict(vertices=[N.xyz(v) for v in d[0]],triangles=list(d[1])))
            p=H/(t['label']+'-mesh.json.gz');p.write_bytes(gzip.compress(json.dumps(dict(metadata=t,sections=sections)).encode(),mtime=0));rows.append(dict(file=p.name,sha256=N.sha(p)))
        N.write(H/'geometry-manifest.json',rows);r.update(result='FOUR_NATIVE_WALL_GEOMETRIES_CAPTURED')
    elif mode.startswith('IMPORT_'):
        assert s and not s.get('preview');key=mode[7:];t=next(t for t in s['targets'] if t['key'].upper()==key);key=t['key'];assert key not in s['meshes']
        proof=read(H/key/'export.json');file=Path(proof['file']);assert N.sha(file)==proof['sha256']
        assert not U.EditorAssetLibrary.does_asset_exist(DEST+'/'+file.stem)
        I=N.module('import_navigation_runtime');I.common.enable_interchange_fbx();override,settings=I.pipeline(file)
        task=U.AssetImportTask();task.filename=str(file);task.destination_path=DEST;task.automated=True;task.save=False;task.replace_existing=False;task.options=override
        U.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task]);U.InterchangeManager.get_interchange_manager_scripted().wait_until_all_tasks_done(False)
        assert len(task.imported_object_paths)==1,task.imported_object_paths
        mesh=U.load_asset(task.imported_object_paths[0]);s['meshes'][key]=mesh.get_path_name();b=mesh.get_bounding_box();q=proof['bounds_cm'];expected=[q[0][0],-q[1][1],q[0][2],q[1][0],-q[0][1],q[1][2]]
        assert max(abs(a-b) for a,b in zip(N.xyz(b.min)+N.xyz(b.max),expected))<.1,(b,expected)
        assert mesh.get_num_triangles(0)==proof['triangles']
        for i in range(len(mesh.get_editor_property('static_materials'))):mesh.set_material(i,U.load_asset(t['materials'][min(i,len(t['materials'])-1)]))
        r.update(result='NATIVE_CENTIMETRE_BOUNDS_VERIFIED',mesh=mesh.get_path_name(),triangles=mesh.get_num_triangles(0),bounds_min=N.xyz(b.min),bounds_max=N.xyz(b.max),production_ready=False)
    elif mode=='INSPECT_IMPORTS':
        r['imports']=[]
        for key,path in s['meshes'].items():
            m=U.load_asset(path);b=m.get_bounding_box();r['imports'].append(dict(key=key,path=path,triangles=m.get_num_triangles(0),bounds=N.xyz(b.min)+N.xyz(b.max),sections=m.get_num_sections(0)))
    elif mode=='PREVIEW_MATERIALS':
        assert s and len(s['meshes'])==4 and not s.get('preview')
        for t in s['targets']:
            m=U.load_asset(s['meshes'][t['key']])
            for i in range(len(m.get_editor_property('static_materials'))):m.set_material(i,U.load_asset(t['materials'][min(i,len(t['materials'])-1)]))
        r.update(result='MATERIALS_FOR_VISUAL_REVIEW_ONLY',production_ready=False,export_repair_pending=True)
    elif mode=='SHOW':
        assert s and set(s['meshes'])==set(DELIVERY) and not s.get('preview') and stable(O.observe(U,V))==stable(s['before']);s['preview']=[]
        for t in s['targets']:
            if t['key'] not in DELIVERY:continue
            c=U.find_object(None,t['component']);flags=dict(visible=c.is_visible(),hidden=c.get_editor_property('hidden_in_game'));c.set_visibility(False);c.set_hidden_in_game(True)
            a=actors.spawn_actor_from_class(U.StaticMeshActor,U.Vector(0,-9025,0));a.set_actor_label('HomeLagoon_'+t['key']+'_Preview');c=a.get_component_by_class(U.StaticMeshComponent);c.set_static_mesh(U.load_asset(s['meshes'][t['key']]));c.set_collision_profile_name('NoCollision');c.set_collision_enabled(U.CollisionEnabled.NO_COLLISION)
            for i,path in enumerate(t['materials']):c.set_material(i,U.load_asset(path))
            s['preview'].append(dict(actor=a,target=t['component'],flags=flags))
        r.update(result='UNSAVED_THREE_WALL_SCENERY_PREVIEW',collision_ready=False)
    elif mode.startswith('LOD_'):
        assert s;key=next(k for k in DELIVERY if k.upper()==mode[4:]);mesh=U.load_asset(s['meshes'][key]);sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem);assert mesh.get_num_lods()==1
        settings=U.Array(U.StaticMeshReductionSettings)
        for fraction in [1,.40,.15,.05,.015]:
            item=U.StaticMeshReductionSettings();item.percent_triangles=fraction;settings.append(item)
        options=U.StaticMeshReductionOptions();options.reduction_settings=settings;options.auto_compute_lod_screen_size=False
        assert sub.set_lods(mesh,options)==5 and sub.set_lod_screen_sizes(mesh,[1,.60,.30,.15,.06])
        counts=[mesh.get_num_triangles(i) for i in range(5)];assert counts[0]==read(H/key/'export.json')['triangles'] and all(a>b>0 for a,b in zip(counts,counts[1:]))
        r.update(result='DISTANCE_LODS_GENERATED',key=key,triangles=counts,screens=list(sub.get_lod_screen_sizes(mesh)))
    elif mode=='APPLY':
        assert s and set(s['meshes'])==set(DELIVERY) and not s.get('preview') and stable(O.observe(U,V))==stable(s['before']);sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem)
        for t in s['targets']:
            if t['key'] not in DELIVERY:continue
            mesh=U.load_asset(s['meshes'][t['key']]);assert mesh.get_num_lods()==5
            mesh.get_editor_property('body_setup').set_editor_property('collision_trace_flag',U.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
            for section in range(mesh.get_num_sections(0)):sub.enable_section_collision(mesh,True,0,section)
            for row in t['matches']:
                c=U.find_object(None,row['component']);a=c.get_owner();assert c.get_editor_property('static_mesh').get_path_name()==t['mesh'];a.modify();c.modify();c.set_static_mesh(mesh);a.set_actor_scale3d(U.Vector(1,1,1))
        s['applied']=True;r.update(result='THREE_REVIEWED_WALLS_AND_CONTACTS_APPLIED',world_delta=validate(s,O.observe(U,V)))
    elif mode=='CONTACT':
        assert s and s.get('applied');Q=N.module('probe_journey_spawn');hits=[]
        for t in s['targets']:
            if t['key'] not in DELIVERY:continue
            for row in t['matches']:
                if row['label']==t['label']:continue
                target=row['actor'];ignored=[a for a in actors.get_all_level_actors() if a.get_path_name()!=target]
                for ray in read(H/t['key']/'contact-rays.json'):
                    hit=Q.hit_record(U,U.SystemLibrary.line_trace_single_by_profile(ed.get_editor_world(),U.Vector(*ray['start_cm']),U.Vector(*ray['end_cm']),U.Name('BlockAll'),True,ignored,U.DrawDebugTrace.NONE,False))
                    assert hit['blocking_hit'] and hit['actor']==target,(target,ray,hit)
                    error=math.dist(hit['impact_point_cm'],ray['expected_cm']);assert error<.2,(target,error);hits.append(dict(actor=target,error_cm=error))
        s['contacts_verified']=True;r.update(result='STATIC_SURFACE_CONTACTS_PASS',rays=len(hits),maximum_error_cm=max(h['error_cm'] for h in hits),hits=hits,flight_testing=False)
    elif mode=='SAVE':
        assert s and s.get('contacts_verified');after=O.observe(U,V);delta=validate(s,after)
        for path in s['meshes'].values():assert U.EditorAssetLibrary.save_loaded_asset(U.load_asset(path),False)
        assert U.EditorLoadingAndSavingUtils.save_map(ed.get_editor_world(),N.MAP) and U.EditorLoadingAndSavingUtils.load_map(N.MAP)
        persisted=O.observe(U,V);assert stable(persisted)==stable(after);N.clean_world();s['saved']=True;s['after']=persisted
        (H/'world-after.json.gz').write_bytes(gzip.compress(json.dumps(persisted).encode(),mtime=0))
        packages={str((N.ROOT/'unreal/SeaplaneVR/Content'/Path(path[6:].split('.')[0]+'.uasset')).relative_to(N.ROOT)).replace('\\','/'):N.sha(N.ROOT/'unreal/SeaplaneVR/Content'/Path(path[6:].split('.')[0]+'.uasset')) for path in s['meshes'].values()}
        r.update(result='THREE_LAGOON_WALLS_SAVED_AND_REOPENED_EXACT',world_delta=delta,map_sha256=N.sha(N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap'),packages=packages,source_blends={'HomeLagoonFourWalls.blend':N.sha(H/'HomeLagoonFourWalls.blend')});N.write(H/'saved-manifest.json',r)
    elif mode=='CLOSE_SAVED':
        assert s and s.get('saved') and stable(O.observe(U,V))==stable(s['after']);N.clean_world();ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);actors.clear_actor_selection_set()
        r['result']='SAVED_LAGOON_INTEGRATION_CLOSED';N.write(H/(run_id+'.json'),r);U.SystemLibrary.execute_console_command(ed.get_editor_world(),'QUIT_EDITOR');return json.dumps(r)
    elif mode=='REVERT':
        assert s and s.get('preview')
        for row in s.pop('preview'):
            actors.destroy_actor(row['actor']);c=U.find_object(None,row['target']);c.set_visibility(row['flags']['visible']);c.set_hidden_in_game(row['flags']['hidden'])
        assert stable(O.observe(U,V))==stable(s['before']);r['result']='ORIGINAL_SCENERY_RESTORED_EXACT'
    elif mode=='BACKING_GEOMETRY':
        assert s;row=read(H/'inspection.json')['backing'][0];cp,c=next(iter(row['components'].items()));m=U.load_asset(c['mesh']);sections=[]
        for i in range(m.get_num_sections(0)):
            d=U.ProceduralMeshLibrary.get_section_from_static_mesh(m,0,i);sections.append(dict(vertices=[N.xyz(v) for v in d[0]],triangles=list(d[1])))
        (H/'backing-mesh.json.gz').write_bytes(gzip.compress(json.dumps(dict(metadata=row,sections=sections)).encode(),mtime=0));r.update(result='SHARED_BACKING_GEOMETRY_CAPTURED',triangles=m.get_num_triangles(0))
    elif mode.startswith('POSE_'):
        assert s;v=read(H/'views.json')[mode[5:].lower()];p=U.Vector(*v['position_cm']);d=U.Vector(*v['target_cm'])-p
        rot=U.Rotator(pitch=math.degrees(math.atan2(d.z,math.hypot(d.x,d.y))),yaw=math.degrees(math.atan2(d.y,d.x)),roll=0)
        actors.clear_actor_selection_set();level.editor_set_game_view(True);ed.set_level_viewport_camera_info(p,rot);level.editor_invalidate_viewports();r['result']='SCENERY_CAMERA_SET'
    elif mode=='CLOSE':
        assert s and not s.get('preview') and stable(O.observe(U,V))==stable(s['before'])
        for path in s['meshes'].values():
            assert not U.EditorAssetLibrary.find_package_referencers_for_asset(path,True);assert U.EditorAssetLibrary.delete_asset(path)
        assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);assert stable(O.observe(U,V))==stable(s['before'])
        N.clean_world();ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);actors.clear_actor_selection_set()
        r['result']='READ_ONLY_INSPECTION_CLOSED';N.write(H/(run_id+'.json'),r);U.SystemLibrary.execute_console_command(ed.get_editor_world(),'QUIT_EDITOR');return json.dumps(r)
    elif mode=='CLOSE_RELOADED':
        assert s and not s.get('preview') and stable(O.observe(U,V))==stable(s['before'])
        assert all(not U.EditorAssetLibrary.does_asset_exist(p) for p in s['meshes'].values());N.clean_world()
        r['result']='REVERTED_WORLD_AND_REMOVED_PREVIEW_ASSETS_CLOSED';N.write(H/(run_id+'.json'),r);U.SystemLibrary.execute_console_command(ed.get_editor_world(),'QUIT_EDITOR');return json.dumps(r)
    else:raise ValueError(mode)
    N.write(H/(run_id+'.json'),r);return json.dumps(r)
