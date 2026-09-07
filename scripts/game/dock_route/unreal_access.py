"""Serial Unreal MCP: save dock-relative floor anchors and query actual live exits."""
from pathlib import Path
import copy, hashlib, importlib.util, json, os, re, shutil, traceback
import unreal as U

ROOT=Path(__file__).absolute().parents[3]
PROFILE=Path(__file__).with_name('profile.json')
SCOPE=ROOT/'gates/p3-dock-route'
APPLY=ROOT/'gates/mcp/p3-dock-route-apply-1'
PREFLIGHT=ROOT/'gates/mcp/p3-dock-route-preflight-2'

def read(path):return json.loads(Path(path).read_text(encoding='utf-8-sig'))
def write(path,value):Path(path).write_text(json.dumps(value,indent=2)+'\n',encoding='utf-8')
def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def module(name,path):
    spec=importlib.util.spec_from_file_location(name,ROOT/path)
    value=importlib.util.module_from_spec(spec);spec.loader.exec_module(value);return value
def xyz(v):return [float(v.x),float(v.y),float(v.z)]
def pose(t):return dict(position_cm=xyz(t.translation),rotation_xyzw=[float(getattr(t.rotation,k)) for k in ('x','y','z','w')],scale=xyz(t.scale3d))
def one(actors,cls):
    found=[a for a in actors if isinstance(a,cls)];assert len(found)==1,('Expected one',str(cls),len(found));return found[0]
def binding(actors,p):
    plane=one(actors,U.SeaplaneJourneyAircraft);gangway=one(actors,U.SeaplaneGangway)
    assert plane.get_editor_property('gangway')==gangway and gangway.get_editor_property('aircraft')==plane
    hinge=gangway.get_editor_property('hinge_root').get_world_transform()
    assert max(abs(a-b) for a,b in zip(xyz(hinge.translation),p['hinge_world_cm']))<.001
    assert max(abs(hinge.rotation.x),abs(hinge.rotation.y),abs(hinge.rotation.z),abs(hinge.rotation.w-1))<1e-6
    assert xyz(hinge.scale3d)==[1,1,1]
    support=gangway.get_editor_property('crossarm_query')
    mesh=support.get_editor_property('static_mesh');assert mesh.get_path_name()==p['support_mesh']
    assert abs(mesh.get_bounding_box().max.z)<.001
    assert str(support.get_collision_profile_name())=='IslandTraversalQuery' and not support.is_simulating_physics()
    return plane,gangway,support
def anchors(g,p):
    return {**{key:pose(g.get_editor_property(key)) for key in p['floor_world_xy_cm']},
            'reviewed_dock_access':bool(g.get_editor_property('reviewed_dock_access'))}
def snapshot(O,N,p):
    value=O.observe(U,N);actors=list(U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors())
    plane,g,support=binding(actors,p)
    value['dock_access']={'actor':g.get_path_name(),'aircraft':plane.get_path_name(),'support':support.get_path_name(),
        'anchors':anchors(g,p),'aircraft_markers':{key:pose(plane.get_editor_property(key)) for key in
          ('approach_in_physics','exit_left_in_physics','exit_right_in_physics','seat_base_in_physics','seat_eye_in_physics')}}
    return value,g
def protected(value):
    result=copy.deepcopy(value);result['dock_access']['anchors']='four intended anchor fields';return result
def wanted(p):
    return {key:U.Transform(location=U.Vector(xy[0]-p['hinge_world_cm'][0],xy[1]-p['hinge_world_cm'][1],0),
             rotation=U.Rotator(pitch=0,yaw=p['floor_yaw_deg'],roll=0)) for key,xy in p['floor_world_xy_cm'].items()}
def check_authored(g,p):
    assert g.get_editor_property('reviewed_dock_access')
    for key,t in wanted(p).items():assert pose(g.get_editor_property(key))==pose(t),key
def live(run,p,r):
    world=U.get_editor_subsystem(U.UnrealEditorSubsystem).get_game_world()
    assert world and 'UEDPIE_' in world.get_path_name() and 'L_IslandJourney_V1' in world.get_path_name()
    actors=list(U.GameplayStatics.get_all_actors_of_class(world,U.Actor))
    plane,g,support=binding(actors,p);check_authored(g,p)
    player=one(actors,U.VRExplorerCharacter);cap=player.get_editor_property('capsule_component')
    assert cap.get_scaled_capsule_radius()==p['capsule_radius_cm'] and cap.get_scaled_capsule_half_height()==p['capsule_half_height_cm']
    before={'player':pose(player.get_actor_transform()),'body':pose(plane.get_editor_property('physics_body').get_world_transform()),'anchors':anchors(g,p)}
    access=g.get_dock_access();assert access.get_editor_property('valid'),access.get_editor_property('reason')
    rows=[]
    # Queries run synchronously on the game thread. Neither the player nor body is moved.
    for right in (False,True):
        for head_z in (170,200):
            result=U.SeaplaneAuditLibrary.resolve_dock_landing(player,g,right,
                U.Transform(location=U.Vector(40,-35,head_z)),U.Rotator(yaw=25).quaternion(),15)
            row={key:pose(result.get_editor_property(key)) for key in ('floor_world','capsule_world','origin_relative')}
            row.update(right=right,head_tracking_z_cm=head_z,valid=bool(result.get_editor_property('valid')),
                reason=str(result.get_editor_property('reason')),support=result.get_editor_property('support').get_path_name() if result.get_editor_property('support') else None)
            rows.append(row);write(run/'native-queries.json',rows)
            assert row['valid'],row['reason'];assert result.get_editor_property('support')==support
            z=row['capsule_world']['position_cm'][2];assert abs(z-(p['hinge_world_cm'][2]+90))<.01
    after={'player':pose(player.get_actor_transform()),'body':pose(plane.get_editor_property('physics_body').get_world_transform()),'anchors':anchors(g,p)}
    assert before==after,'Read-only query moved an actor'
    r.update(result='VERIFIED',world=world.get_path_name(),observed=before,native_queries=rows,
        gangway_state=str(g.get_gangway_state()),player_state=str(player.get_journey_state()),pose_writes=False)

def main(mode,run_id):
    assert mode in ('PREFLIGHT','APPLY','AUDIT','LIVE')
    assert re.fullmatch('p3-dock-route-'+mode.lower()+'-[1-3]',run_id)
    run=ROOT/'gates/mcp'/run_id;run.mkdir(parents=True,exist_ok=False);p=read(PROFILE)
    r=dict(schema=p['schema'],mode=mode,run_id=run_id,pid=os.getpid(),result='FAIL',mutation_started=False,
           profile_sha256=sha(PROFILE),script_sha256=sha(__file__),whole_game_acceptance=False,maps={},limits=p['limits'])
    try:
        C=module('_dock_files','scripts/game/audit_gangway_pose_fixture.py')
        N=module('_dock_world','scripts/game/make_navigation_scene.py')
        O=module('_dock_observe','scripts/game/assign_production_cockpit.py')
        H=module('_dock_hit','scripts/game/probe_journey_spawn.py')
        assert os.path.normcase(os.path.abspath(U.Paths.project_dir()))==os.path.normcase(os.path.abspath(ROOT/'unreal/SeaplaneVR'))
        baseline=read(ROOT/p['baseline'])['content_after']
        if mode in ('AUDIT','LIVE'):
            predecessor=read(APPLY/'result.json');assert predecessor['result']=='SAVED_VERIFIED'
            assert predecessor['profile_sha256']==r['profile_sha256']
            baseline=read(APPLY/'baseline.json')['content_after']
            if mode=='AUDIT':assert predecessor['pid']!=r['pid'],'Restart the editor for persistence audit'
        before=C.files();assert before==baseline,'Saved Content baseline differs';write(run/'content-before.json',before)
        if mode=='LIVE':live(run,p,r)
        else:
            N.clean(U);assert N.world(U).get_outermost().get_path_name()==p['maps'][0]
            if mode=='APPLY':
                pre=read(PREFLIGHT/'result.json');assert pre['result']=='VERIFIED' and pre['profile_sha256']==r['profile_sha256']
                assert read(SCOPE/'focused-3/verification.json')['result']=='PASS'
            for path in p['maps']:
                N.clean(U)
                if N.world(U).get_outermost().get_path_name()!=path:assert U.EditorLoadingAndSavingUtils.load_map(path)
                name=path.rsplit('/',1)[-1];old,g=snapshot(O,N,p);write(run/(name+'.before.json'),old)
                if mode=='PREFLIGHT':
                    floors=[]
                    for key,xy in p['floor_world_xy_cm'].items():
                        above=U.Vector(*xy,p['hinge_world_cm'][2]+100)
                        hit=U.SystemLibrary.capsule_trace_single_by_profile(N.world(U),above,above-U.Vector(0,0,25),
                            p['capsule_radius_cm'],p['capsule_half_height_cm'],U.Name('Pawn'),False,[],U.DrawDebugTrace.NONE,False)
                        floors.append({'anchor':key,'native_floor':H.hit_record(U,hit)})
                    write(run/(name+'.floors.json'),floors)
                if mode=='AUDIT':
                    N.C.equal(old,read(APPLY/(name+'.after.json')),'Fresh saved world');check_authored(g,p)
                else:
                    assert not g.get_editor_property('reviewed_dock_access')
                    if mode=='APPLY':
                        N.C.equal(old,read(PREFLIGHT/(name+'.before.json')),'Preflight world')
                        shutil.copy2(C.CONTENT/(path[6:]+'.umap'),run/(name+'.before.umap'))
                        r['mutation_started']=True;g.modify()
                        for key,t in wanted(p).items():g.set_editor_property(key,t)
                        g.set_editor_property('reviewed_dock_access',True);check_authored(g,p)
                new,_=snapshot(O,N,p);assert protected(new)==protected(old),'Protected observed world changed'
                write(run/(name+'.after.json'),new)
                if mode=='APPLY':assert U.EditorLoadingAndSavingUtils.save_map(N.world(U),path),'Explicit map save failed'
                N.clean(U);r['maps'][path]={'anchors':anchors(g,p),'actor_count':len(new['actors']),'observed_world_preserved':True}
                del g
            assert U.EditorLoadingAndSavingUtils.load_map(p['maps'][0]);N.clean(U)
            restored,_=snapshot(O,N,p);write(run/'restored-world.json',restored)
            N.C.equal(restored,read(run/(p['maps'][0].rsplit('/',1)[-1]+'.after.json')),'Restored world')
            r['result']='SAVED_VERIFIED' if mode=='APPLY' else 'VERIFIED'
        after=C.files();changed={k for k in before.keys()|after.keys() if before.get(k)!=after.get(k)}
        assert changed==({path[6:]+'.umap' for path in p['maps']} if mode=='APPLY' else set()),'Unexpected saved Content change'
        write(run/'baseline.json',{'content_after':after});r.update(content_count=len(after),changed=sorted(changed))
    except Exception as e:r.update(result='FAIL',error=str(e),traceback=traceback.format_exc())
    write(run/'result.json',r)
    assert r['result']!='FAIL',r.get('error','Dock access failed')+'; '+str(run/'result.json')
    return json.dumps({'result':r['result'],'receipt':str(run/'result.json')})
