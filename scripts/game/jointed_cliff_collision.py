"""Unreal MCP: verify the added face's collision against independent source rays."""
import math
import unreal as U


def operation(B,mode,p,r,out):
    S,N,F=B.S,B.N,B.F
    sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem)
    actor=B.owned()[0];c=actor.static_mesh_component;mesh=c.static_mesh
    I=B.module('_jointed_import','import_navigation_runtime.py')
    body=mesh.get_editor_property('body_setup')
    if mode=='COLLISION_READ' and p.get('backing_repair_source'):
        B.module('_full_pier_backing','full_pier_backing_native.py').operation(B,mode,p,r,out)
        return
    if mode=='COLLISION_INSPECT':
        S.require(p['stage']=='PREVIEW' and p.get('visual_selected') and not p.get('collision_ready'),'Reviewed render-only face')
        r['collision_before']=dict(facts=I.common.collision_facts(mesh),profile=str(c.get_collision_profile_name()),double_sided=body.get_editor_property('double_sided_geometry'))
        p['collision_inspected']=True
        if p.get('backing_repair_source'):B.module('_full_pier_backing','full_pier_backing_native.py').operation(B,mode,p,r,out)
    elif mode=='COLLISION_BIND':
        S.require(p.get('collision_inspected') and not p.get('collision_ready'),'Inspect collision first')
        body.set_editor_property('collision_trace_flag',U.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
        body.set_editor_property('double_sided_geometry',True)
        for section in range(mesh.get_num_sections(0)):sub.enable_section_collision(mesh,True,0,section)
        settings=sub.get_lod_build_settings(mesh,0);sub.set_lod_build_settings(mesh,0,settings)
        S.require(U.EditorAssetLibrary.save_loaded_asset(mesh,False),'Save candidate collision explicitly')
        c.modify();c.set_static_mesh(None);c.set_static_mesh(mesh)
        c.set_editor_property('use_default_collision',False);c.set_collision_profile_name(U.Name('BlockAll'),True)
        p['collision_ready']=True
        if p.get('backing_repair_source'):B.module('_full_pier_backing','full_pier_backing_native.py').operation(B,mode,p,r,out)
    elif mode=='COLLISION_CHECK':
        S.require(p.get('collision_ready'),'Bound collision required')
        if p.get('backing_repair_source'):B.module('_full_pier_backing','full_pier_backing_native.py').operation(B,mode,p,r,out)
        facts=I.common.collision_facts(mesh)
        S.require('USE_COMPLEX_AS_SIMPLE' in facts['complexity'].upper() and facts['simple_count']==0,'Exact complex static surface')
        S.require(all(sub.is_section_collision_enabled(mesh,0,s) for s in range(mesh.get_num_sections(0))),'All collision sections enabled')
        S.require(body.get_editor_property('double_sided_geometry'),'Double-sided open cliff surface')
        manifest=S.read(B.ROOT/p.get('collision_rays','gates/cliff-continuous/collision-rays7.json'))
        S.require(manifest['fbx_sha256']==S.sha(B.SOURCE/(B.NAME+'.fbx')),'Independent rays match verified source')
        Q=B.module('_jointed_hit','probe_journey_spawn.py');world=N.world(U)
        ignored=[a for a in U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors() if a!=actor]
        r['rays']=[]
        for profile in ['Pawn','PhysicsActor']:
            for expected in manifest['rays']:
                observed=Q.hit_record(U,U.SystemLibrary.line_trace_single_by_profile(world,U.Vector(*expected['start']),U.Vector(*expected['end']),U.Name(profile),False,ignored,U.DrawDebugTrace.NONE,False))
                S.require(observed['blocking_hit']==expected['blocking_hit'],'Native/source collision hit agreement')
                error=None
                if expected['blocking_hit']:
                    S.require(observed['component']==c.get_path_name(),'Owned face hit')
                    error=math.dist(observed['impact_point_cm'],expected['point_cm']);S.require(error<.25,'Collision/render surface agreement within 2.5 mm')
                r['rays'].append(dict(profile=profile,angle=expected['angle'],height_m=expected['height_m'],error_cm=error,hit=observed))
        r['routes']=[]
        for name,start,end,size,profile in [
            ('beach-pier',[5575.5,-19000,211],[6110.5,-16200,211],[35,35,90],'Pawn'),
            ('wall-approach',[6400,-18400,295],[8400,-17800,295],[35,35,90],'Pawn'),
            ('departure',[0,-13274.336,1000],[0,76725.665,1000],[1750,250,1000],'PhysicsActor'),
            ('taxi',[6275.5,-15570,1000],[0,-14000,1000],[700,650,500],'PhysicsActor')]:
            observed=Q.hit_record(U,U.SystemLibrary.box_trace_single_by_profile(world,U.Vector(*start),U.Vector(*end),U.Vector(*size),U.Rotator(),U.Name(profile),False,ignored,U.DrawDebugTrace.NONE,False))
            S.require(not observed['blocking_hit'],'Added face obstructs '+name);r['routes'].append(dict(name=name,hit=observed))
        if p.get('collision_context_ids'):
            context=[U.load_object(None,S.MAP+'.L_IslandJourney_V1:PersistentLevel.StaticMeshActor_'+str(i)) for i in p['collision_context_ids']]
            S.require(all(context),'Known backing collision owners')
            ignored_context=[a for a in U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors() if a not in [actor]+context]
            r['backing_context']=[];failures=[];known=None
            if p.get('backing_contact_evidence'):
                record=p['backing_contact_evidence'];file=B.ROOT/record['path']
                S.require(S.sha(file)==record['sha256'],'Pinned native visible-slope contact evidence')
                known=S.read(file);S.require(known['result']=='PIER_CLIFF_CONTACT_INSPECTION_PASS','Native render-buffer contact inspection')
            for profile in ['Pawn','PhysicsActor']:
                for expected in manifest['rays']:
                    if not expected['blocking_hit']:continue
                    hit=Q.hit_record(U,U.SystemLibrary.line_trace_single_by_profile(world,U.Vector(*expected['start']),U.Vector(*expected['end']),U.Name(profile),False,ignored_context,U.DrawDebugTrace.NONE,False))
                    error=math.dist(hit['impact_point_cm'],expected['point_cm']) if hit['blocking_hit'] else None
                    valid=hit['blocking_hit'] and error<.25
                    row=dict(profile=profile,angle=expected['angle'],height_m=expected['height_m'],error_cm=error,hit=hit,agrees=valid,acceptance='candidate_surface')
                    if not valid and profile=='PhysicsActor' and p.get('unchanged_backing_contacts') and hit['blocking_hit']:
                        record=p['unchanged_backing_contacts'];file=B.ROOT/record['path'];S.require(S.sha(file)==record['sha256'],'Pinned unchanged source/contact evidence')
                        contacts=S.read(file)['contacts'];preserved=[v for v in contacts if v['angle']==expected['angle'] and v['height_m']==expected['height_m']]
                        if len(preserved)==1 and hit['actor'].endswith('StaticMeshActor_193'):
                            v=preserved[0]
                            valid=v['visible_change_m']<.002 and v['backing_change_m']<.002 and math.dist(hit['impact_point_cm'],v['point_cm'])<.25
                            row.update(agrees=valid,acceptance='unchanged_boundary_or_submerged_approximation',original_approximation_m=v['existing_approximation_m'])
                    if not valid and known and hit['blocking_hit']:
                        visible=[v for v in known['render_contacts'] if v['angle']==expected['angle'] and v['height_m']==expected['height_m'] and v['point_cm'] and v['actor_id']!=354]
                        prior=[v for v in known['collision_contacts'] if v['profile']==profile and v['height_m']==expected['height_m'] and v['actor']==hit['actor']]
                        if visible and len(prior)==1:
                            surface=min(visible,key=lambda v:v['t'])
                            # The untouched slope is visibly ahead of the new face.
                            # Preserve its measured baseline query/vehicle surface;
                            # do not call its existing vehicle approximation exact.
                            valid=math.dist(hit['impact_point_cm'],prior[0]['point_cm'])<.002 and math.dist(expected['start'],surface['point_cm'])<math.dist(expected['start'],expected['point_cm'])
                            row.update(agrees=valid,acceptance='unchanged_visible_backing',visible_actor=surface['actor_id'],visible_error_cm=math.dist(hit['impact_point_cm'],surface['point_cm']))
                    r['backing_context'].append(row)
                    if not valid:failures.append(row)
            S.require(not failures,'Backing collision precedes the visible replacement at '+str(len(failures))+' sampled rays')
        p['collision_verified']=True
        r['collision_scope']=str(len(r['rays']))+' native ray comparisons, including misses, and four isolated candidate-collider route sweeps. Other world/collision independently preserved; not a played or stereo journey.'
