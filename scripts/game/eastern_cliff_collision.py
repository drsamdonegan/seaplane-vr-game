"""Unreal MCP: retain the eastern wall's separate traversal and aircraft roles."""
import math
import unreal as U

def components(B,p):
    actors=B.N.actors(U)[0]
    return [actors[B.S.MAP+'.L_IslandJourney_V1:PersistentLevel.StaticMeshActor_'+str(i)].static_mesh_component for i in p.get('collision_role_ids',[158,192])]

def operation(B,mode,p,r,out):
    S,N,F=B.S,B.N,B.F;sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem)
    actor=B.owned()[0];mesh=U.load_asset(p['collision_asset']) if p.get('collision_asset') else actor.static_mesh_component.static_mesh;roles=components(B,p)
    I=B.module('_eastern_collision_import','import_navigation_runtime.py');body=mesh.get_editor_property('body_setup')
    S.require(p.get('replace_original_sectors') and p.get('existing_collision_roles'),'Complete eastern replacement only')
    for c,profile in zip(roles,['IslandTraversalQuery','IslandAircraftSafety']):
        S.require(str(c.get_collision_profile_name())==profile,'Preserve collision role '+profile)
        a=c.get_owner();S.require(a.get_actor_location()==U.Vector(0,-5700,0) and a.get_actor_scale3d()==U.Vector(.7,.7,1),'Matching compact collider placement')
    if mode=='COLLISION_INSPECT':
        S.require(p['stage']=='PREVIEW' and p.get('visual_selected') and not p.get('collision_ready'),'Reviewed render-only candidate')
        r['roles']=[dict(component=c.get_path_name(),mesh=c.static_mesh.get_path_name(),profile=str(c.get_collision_profile_name()),enabled=str(c.get_collision_enabled()),facts=I.common.collision_facts(c.static_mesh)) for c in roles]
        p['original_collision_meshes']={c.get_path_name():c.static_mesh.get_path_name() for c in roles};p['collision_inspected']=True
    elif mode=='COLLISION_BIND':
        S.require(p.get('collision_inspected') and not p.get('collision_ready'),'Inspect original roles first')
        body.set_editor_property('collision_trace_flag',U.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE);body.set_editor_property('double_sided_geometry',True)
        for section in range(mesh.get_num_sections(0)):sub.enable_section_collision(mesh,True,0,section)
        settings=sub.get_lod_build_settings(mesh,0);sub.set_lod_build_settings(mesh,0,settings)
        S.require(U.EditorAssetLibrary.save_loaded_asset(mesh,False),'Explicit candidate collision save')
        for c in roles:c.modify();c.set_static_mesh(mesh)
        p['collision_ready']=True
    elif mode=='COLLISION_CHECK':
        S.require(p.get('collision_ready'),'Bound exact surface required')
        facts=I.common.collision_facts(mesh)
        S.require('USE_COMPLEX_AS_SIMPLE' in facts['complexity'].upper() and facts['simple_count']==0 and body.get_editor_property('double_sided_geometry'),'Exact double-sided static collision')
        S.require(all(sub.is_section_collision_enabled(mesh,0,s) for s in range(mesh.get_num_sections(0))),'All sections enabled')
        manifest=S.read(B.ROOT/p['collision_rays']);S.require(manifest['fbx_sha256']==S.sha(B.SOURCE/(B.NAME+'.fbx')),'Independent FBX rays match candidate')
        Q=B.module('_eastern_hit','probe_journey_spawn.py');world=N.world(U);keepers={c.get_owner() for c in roles}
        ignored=[a for a in U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors() if a not in keepers];r['rays']=[]
        for profile,c in zip(['Pawn','PhysicsActor'],roles):
            for expected in manifest['rays']:
                hit=Q.hit_record(U,U.SystemLibrary.line_trace_single_by_profile(world,U.Vector(*expected['start']),U.Vector(*expected['end']),U.Name(profile),False,ignored,U.DrawDebugTrace.NONE,False))
                S.require(hit['blocking_hit']==expected['blocking_hit'],'Collision hit/miss agreement')
                error=None
                if expected['blocking_hit']:
                    S.require(hit['component']==c.get_path_name(),'Correct role-specific collider')
                    error=math.dist(hit['impact_point_cm'],expected['point_cm']);S.require(error<.25,'Collision/render agreement within2.5mm')
                r['rays'].append(dict(profile=profile,angle=expected['angle'],height_m=expected['height_m'],error_cm=error,hit=hit))
        r['routes']=[]
        for name,start,end,size,profile in [
            ('beach-pier',[5575.5,-19000,211],[6110.5,-16200,211],[35,35,90],'Pawn'),
            ('wall-approach',[6400,-18400,295],[8400,-17800,295],[35,35,90],'Pawn'),
            ('departure',[0,-13274.336,1000],[0,76725.665,1000],[1750,250,1000],'PhysicsActor'),
            ('taxi',[6275.5,-15570,1000],[0,-14000,1000],[700,650,500],'PhysicsActor')]:
            hit=Q.hit_record(U,U.SystemLibrary.box_trace_single_by_profile(world,U.Vector(*start),U.Vector(*end),U.Vector(*size),U.Rotator(),U.Name(profile),False,ignored,U.DrawDebugTrace.NONE,False))
            S.require(not hit['blocking_hit'],'Eastern replacement obstructs '+name);r['routes'].append(dict(name=name,hit=hit))
        p['collision_verified']=True;r['collision_scope']='Independent FBX ray agreement for both existing collision roles and four isolated route sweeps; not a played journey or stereo measurement.'
