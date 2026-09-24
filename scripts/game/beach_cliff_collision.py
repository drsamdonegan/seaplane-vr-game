"""Serial native integration of exact beach-wall queries and its shared aircraft volume."""
import math
import unreal as U

def operation(B,mode,p,r,out):
    S,N,F=B.S,B.N,B.F;sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem)
    actors=N.actors(U)[0];roles=[actors[S.MAP+'.L_IslandJourney_V1:PersistentLevel.StaticMeshActor_'+str(i)].static_mesh_component for i in [159,193]]
    render=B.owned()[0].static_mesh_component.static_mesh
    dest='/Game/SeaplaneVR/Environment/ContinuousCliff_V'+str(p['revision'])
    volume_path=dest+'/COLV_BeachCliff_02';source=B.ROOT/p['aircraft_collision_source']
    manifest=S.read(source/'manifest.json');I=B.module('_beach_collision_import','import_navigation_runtime.py')
    for c,profile in zip(roles,['IslandTraversalQuery','IslandAircraftSafety']):
        S.require(str(c.get_collision_profile_name())==profile,'Preserve separate cliff collision roles')
        S.require(c.get_owner().get_actor_location()==U.Vector(0,-5700,0) and c.get_owner().get_actor_scale3d()==U.Vector(.7,.7,1),'Matching compact collider transform')
    if mode=='COLLISION_INSPECT':
        S.require(p['stage']=='PREVIEW' and p.get('visual_selected') and not p.get('collision_ready'),'Reviewed render-only beach wall')
        r['roles']=[dict(component=c.get_path_name(),mesh=c.static_mesh.get_path_name(),profile=str(c.get_collision_profile_name()),facts=I.common.collision_facts(c.static_mesh)) for c in roles]
        S.require(roles[0].static_mesh.get_path_name().endswith('COLQ_CliffStructure_02A.COLQ_CliffStructure_02A') and roles[1].static_mesh.get_path_name().endswith('COLV_CliffStructure_02.COLV_CliffStructure_02'),'Inspected original exact query and shared volume')
        S.require(manifest['result']=='SOURCE_PASS' and manifest['metrics']['max_added_error_m']<.15 and manifest['metrics']['max_unchanged_error_m']<.002,'Source preserves neighbouring aircraft coverage')
        p['original_collision_meshes']={c.get_path_name():c.static_mesh.get_path_name() for c in roles};p['collision_inspected']=True
    elif mode=='COLLISION_BIND':
        S.require(p.get('collision_inspected') and not p.get('collision_ready'),'Inspect roles first')
        file=source/'COLV_BeachCliff_02.fbx';S.require(S.sha(file)==manifest['fbx_sha256'] and not U.EditorAssetLibrary.does_asset_exist(volume_path),'Frozen new shared volume')
        I.common.enable_interchange_fbx();options,_=I.pipeline(file)
        task=U.AssetImportTask();task.filename=str(file);task.destination_path=dest;task.destination_name='COLV_BeachCliff_02';task.automated=True;task.save=False;task.replace_existing=False;task.options=options
        U.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task]);U.InterchangeManager.get_interchange_manager_scripted().wait_until_all_tasks_done(False)
        S.require([str(x) for x in task.imported_object_paths]==[volume_path+'.COLV_BeachCliff_02'],'Only the declared physical mesh imported')
        volume=U.load_asset(volume_path);S.require(volume.get_num_triangles(0)==manifest['triangles'],'Shared volume triangle count')
        volume.set_editor_property('static_materials',roles[1].static_mesh.get_editor_property('static_materials'))
        for mesh in [render,volume]:
            body=mesh.get_editor_property('body_setup');body.set_editor_property('collision_trace_flag',U.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE);body.set_editor_property('double_sided_geometry',True)
            for section in range(mesh.get_num_sections(0)):sub.enable_section_collision(mesh,True,0,section)
            settings=sub.get_lod_build_settings(mesh,0);settings.set_editor_property('generate_lightmap_u_vs',False);sub.set_lod_build_settings(mesh,0,settings)
            S.require(U.EditorAssetLibrary.save_loaded_asset(mesh,False),'Explicit collision asset save')
        p['collision_mesh_paths']={c.get_path_name():mesh.get_path_name() for c,mesh in zip(roles,[render,volume])}
        for c,mesh in zip(roles,[render,volume]):c.modify();c.set_static_mesh(mesh)
        p['collision_ready']=True
    elif mode=='COLLISION_READ':
        S.require(p.get('collision_ready'),'Bound current volume')
        B.module('_beach_collision_read','cliff_structure_collision_native.py').geometry(roles[1].static_mesh,out)
        p['aircraft_collision_readback']=str(out.relative_to(B.ROOT));r['triangles']=roles[1].static_mesh.get_num_triangles(0)
    elif mode=='COLLISION_CHECK':
        S.require(p.get('collision_ready') and p.get('aircraft_collision_transport_verified'),'Verified imported volume and query')
        for c in roles:
            mesh=c.static_mesh;facts=I.common.collision_facts(mesh)
            S.require(mesh.get_path_name()==p['collision_mesh_paths'][c.get_path_name()] and 'USE_COMPLEX_AS_SIMPLE' in facts['complexity'].upper() and facts['simple_count']==0,'Declared complex collider')
            S.require(mesh.get_editor_property('body_setup').get_editor_property('double_sided_geometry') and all(sub.is_section_collision_enabled(mesh,0,i) for i in range(mesh.get_num_sections(0))),'Every double-sided collider section enabled')
        Q=B.module('_beach_collision_hit','probe_journey_spawn.py');world=N.world(U);keepers={c.get_owner() for c in roles}
        ignored=[a for a in U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors() if a not in keepers];r['rays']=[]
        for profile,c,file,ray_file in [('Pawn',roles[0],B.SOURCE/(B.NAME+'.fbx'),p['collision_rays']),('PhysicsActor',roles[1],source/'COLV_BeachCliff_02.fbx',p['aircraft_collision_rays'])]:
            rays=S.read(B.ROOT/ray_file);S.require(S.sha(file)==rays['fbx_sha256'],'Independent rays pin current collider source')
            for expected in rays['rays']:
                hit=Q.hit_record(U,U.SystemLibrary.line_trace_single_by_profile(world,U.Vector(*expected['start']),U.Vector(*expected['end']),U.Name(profile),False,ignored,U.DrawDebugTrace.NONE,False));error=None
                S.require(hit['blocking_hit']==expected['blocking_hit'],'Collider hit/miss agreement')
                if hit['blocking_hit']:
                    error=math.dist(hit['impact_point_cm'],expected['point_cm']);S.require(hit['component']==c.get_path_name() and error<.25,'Correct role and sub2.5mm transport agreement')
                r['rays'].append(dict(profile=profile,angle=expected['angle'],height_m=expected['height_m'],error_cm=error,hit=hit))
        r['routes']=[]
        for name,start,end,size,profile in [('beach-pier',[5575.5,-19000,211],[6110.5,-16200,211],[35,35,90],'Pawn'),('beach-wall',[5575.5,-19000,295],[3900,-18200,295],[35,35,90],'Pawn'),('departure',[0,-13274.336,1000],[0,76725.665,1000],[1750,250,1000],'PhysicsActor'),('taxi',[6275.5,-15570,1000],[0,-14000,1000],[700,650,500],'PhysicsActor')]:
            hit=Q.hit_record(U,U.SystemLibrary.box_trace_single_by_profile(world,U.Vector(*start),U.Vector(*end),U.Vector(*size),U.Rotator(),U.Name(profile),False,ignored,U.DrawDebugTrace.NONE,False));S.require(not hit['blocking_hit'],'Preserve '+name);r['routes'].append(dict(name=name,hit=hit))
        p['collision_verified']=True;r['collision_scope']='Exact walking surface and source-verified shared physical volume; independent native FBX rays and isolated routes, not a played journey or stereo test.'
    else:raise ValueError(mode)
