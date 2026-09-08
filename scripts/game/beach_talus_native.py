"""Serial extension of the existing EF11 shore-rock placement campaign."""
from pathlib import Path
import copy,gzip,importlib.util,json,os,re,traceback
import unreal as U
ROOT=Path(__file__).resolve().parents[2]
spec=importlib.util.spec_from_file_location('_talus_shared',ROOT/'scripts/game/water_discontinuity.py');W=importlib.util.module_from_spec(spec);spec.loader.exec_module(W)
A,S,N,O,F=W.A,W.S,W.N,W.O,W.F
PROFILE=ROOT/'scripts/game/beach_talus.json';SHORE=ROOT/'scripts/game/environment_shore_rocks.json'
def main(mode,run_id):
    if mode=='COST_STATUS':
        cost=W.module('_talus_cost','understory_cost.py');cost.KEY='_seaplane_talus_visibility_cost';return cost.main('STATUS',run_id)
    S.require(not getattr(U,'_seaplane_talus_visibility_cost',{}).get('active'),'Wait for finite timing completion')
    S.require(mode in ['INSPECT','VIEW','PREVIEW','POSE_REPAIR','CLEARANCE','COST','SAVE','FRESH','RESTORE','CLOSE'] and re.fullmatch('[a-z0-9-]{1,70}',run_id),'Scoped mode required')
    out=ROOT/'gates/mcp'/run_id;S.require(not out.exists(),'Preserve evidence');out.mkdir(parents=True);r=dict(result='FAIL',pid=os.getpid(),mode=mode,saved=False)
    try:
        p=S.read(PROFILE);shore=S.read(SHORE);m=S.read(ROOT/p['source_directory']/'manifest.json');level=U.get_editor_subsystem(U.LevelEditorSubsystem);sub=U.get_editor_subsystem(U.EditorActorSubsystem)
        S.require(S.sha(ROOT/p['source_directory']/'BeachTalus.blend')==p['source_sha256'],'Reviewed layout pin differs')
        S.require(N.world(U).get_outermost().get_path_name()==S.MAP and not level.is_in_play_in_editor(),'Production NoPIE required')
        base=json.loads(gzip.decompress((ROOT/p['baseline_world']).read_bytes()));pins=S.read(ROOT/p.get('saved_receipt',p['baseline_receipt']))['packages']
        def observe():
            value=O.observe(U,N);normal=copy.deepcopy(value)
            for path in p.get('actors',[]):del normal['actors'][path]
            S.compare_world(normal,base,N.C);S.require(A.packages()==pins,'Saved packages changed')
            S.require(set(O.dirty_package_names(U))<=({S.MAP} if p['stage']=='PREVIEW' else set()),'Unexpected dirty assets');return value
        before=observe();F.world_file(out/'world-before.json.gz',before)
        if mode=='INSPECT':
            S.require(p['stage']=='SOURCE_REVIEWED' and shore['visual_cycles_used']==1,'Existing shore campaign must have one used native cycle')
            r['selection']=[a.get_path_name() for a in sub.get_selected_level_actors()]
            r['assets']={}
            for name in sorted({v['mesh'] for v in m['placements']}):
                mesh=U.load_asset(shore['destination']+'/'+name);S.require(isinstance(mesh,U.StaticMesh),'Existing approved rock required')
                r['assets'][name]=dict(path=mesh.get_path_name(),lod_triangles=[mesh.get_num_triangles(i) for i in range(mesh.get_num_lods())],bounds=A.I.common.mesh_bounds(mesh),collision=A.I.common.collision_facts(mesh),material=mesh.get_material(0).get_path_name())
            p.update(stage='INSPECTED',inspect_pid=os.getpid());F.write(PROFILE,p)
        elif mode=='VIEW':level.editor_set_game_view(True)
        elif mode=='PREVIEW':
            S.require(p['stage']=='INSPECTED' and p['inspect_pid']==os.getpid() and shore['visual_cycles_used']<3,'Inspected bounded EF11 preview required')
            paths=[];bounds=[]
            for row in m['placements']:
                x,y,z=row['location_blender_m'];actor=sub.spawn_actor_from_class(U.StaticMeshActor,U.Vector(x*100,-y*100,z*100),U.Rotator(pitch=0,yaw=-row['yaw_blender_degrees'],roll=0),False);S.require(actor,'Spawn failed')
                actor.set_actor_label('EF11_'+row['name']);actor.set_editor_property('tags',[U.Name('ef11-landward-talus')]);actor.set_actor_scale3d(U.Vector(*([row['scale']]*3)))
                c=actor.static_mesh_component;c.set_static_mesh(U.load_asset(shore['destination']+'/'+row['mesh']));c.set_collision_profile_name(U.Name('BlockAll'),True)
                S.require(not c.is_simulating_physics(),'Static rock required');centre,extent=actor.get_actor_bounds(False)
                S.require(centre.x-extent.x>1800 and centre.x+extent.x<7400,'Keep departure and dock strips clear')
                bounds.append(dict(actor=actor.get_path_name(),centre=[centre.x,centre.y,centre.z],extent=[extent.x,extent.y,extent.z]));paths.append(actor.get_path_name())
            p.update(stage='PREVIEW',actors=paths,existing_EF11_native_cycles_used=shore['visual_cycles_used']+1);shore['visual_cycles_used']+=1;F.write(SHORE,shore);F.write(PROFILE,p);r['bounds']=bounds;level.editor_set_game_view(True)
        elif mode=='POSE_REPAIR':
            S.require(p['stage']=='PREVIEW' and not p.get('pose_repair'),'One observed positional-argument correction required')
            failed=json.loads(gzip.decompress((ROOT/'gates/mcp/beach-talus-preview-2/world-after.json.gz').read_bytes()));S.compare_world(before,failed,N.C)
            poses=[]
            for path,row in zip(p['actors'],m['placements']):
                actor=U.find_object(None,path);S.require(actor.get_actor_label()=='EF11_'+row['name'],'Exact source binding required')
                actor.set_actor_rotation(U.Rotator(pitch=0,yaw=-row['yaw_blender_degrees'],roll=0),False)
                rot=actor.get_actor_rotation();S.require(abs(rot.pitch)<1e-6 and abs(rot.roll)<1e-6 and abs((rot.yaw+row['yaw_blender_degrees']+180)%360-180)<1e-6,'Native yaw differs from reviewed source')
                centre,extent=actor.get_actor_bounds(False);S.require(centre.x-extent.x>1800 and centre.x+extent.x<7400,'Corrected bounds exceed protected strips')
                poses.append(dict(actor=path,pitch=rot.pitch,yaw=rot.yaw,roll=rot.roll))
            p['pose_repair']=(out/'result.json').relative_to(ROOT).as_posix();F.write(PROFILE,p);r['poses']=poses
        elif mode=='CLEARANCE':
            S.require(p['stage']=='PREVIEW' and p.get('pose_repair'),'Corrected reviewed placement required')
            actors=[U.find_object(None,path) for path in p['actors']];ignore=[a for a in sub.get_all_level_actors() if a not in actors]
            Q=W.module('_talus_query','probe_journey_spawn.py');geometry=S.read(ROOT/'artifacts/environment/shore-rocks-v1/placement-geometry.json');r['positive_controls']=[];world=N.world(U)
            for actor in actors:
                c=actor.static_mesh_component;c.set_editor_property('can_ever_affect_navigation',False);S.require(not c.get_editor_property('can_ever_affect_navigation'),'Keep existing navigation mesh unchanged')
                row=geometry[c.static_mesh.get_name()];t=actor.get_actor_transform();point=t.transform_location(U.Vector(*row['positive_surface_cm']));normal=t.transform_direction(U.Vector(*row['positive_normal']))
                hit=U.SystemLibrary.line_trace_single_by_profile(world,point+normal*80,point-normal*40,U.Name('PhysicsActor'),False,ignore,U.DrawDebugTrace.NONE,False)
                record=Q.hit_record(U,hit);S.require(record['blocking_hit'],'Placed rock collision control missed');r['positive_controls'].append(record)
            r['routes']=[]
            for name,start,end,size in [('departure',[0,-13274.336,1000],[0,76725.665,1000],[1750,250,1000]),('dock',[7965,-19000,210],[8500,-16200,210],[35,35,90])]:
                hit=U.SystemLibrary.box_trace_single_by_profile(world,U.Vector(*start),U.Vector(*end),U.Vector(*size),U.Rotator(),U.Name('PhysicsActor'),False,ignore,U.DrawDebugTrace.NONE,False);record=Q.hit_record(U,hit);S.require(not record['blocking_hit'],'New rocks obstruct '+name);r['routes'].append(dict(name=name,hit=record))
            p['clearance_receipt']=(out/'result.json').relative_to(ROOT).as_posix();F.write(PROFILE,p)
        elif mode=='COST':
            S.require(p['stage']=='PREVIEW' and p.get('clearance_receipt'),'Clearance required before timing')
            cost=W.module('_talus_cost','understory_cost.py');cost.KEY='_seaplane_talus_visibility_cost';p['cost_view']='toe-near'
            return cost.start(run_id,out,r,p,N.world(U),level,[U.find_object(None,path).static_mesh_component for path in p['actors']],before,pins,view_manifest='gates/beach-composition/views.json',scope='24 cliff-foot shore-rock visibility A/B, mono RTX3070 D3D11 SM5; no stereo/native90 acceptance.',result_name='BEACH_TALUS_COST_PASS')
        elif mode=='SAVE':
            S.require(p['stage']=='PREVIEW' and p.get('pose_repair') and p.get('clearance_receipt'),'Reviewed corrected layout required')
            S.require(S.read(ROOT/'gates/mcp/beach-talus-cost-1/result.json')['result']=='BEACH_TALUS_COST_PASS','Completed restored timing required')
            S.require((ROOT/'gates/beach-composition/beach-talus-cost-1-performance.json').exists(),'Reviewed performance summary required')
            for path,row in zip(p['actors'],m['placements']):
                actor=U.find_object(None,path);actor.modify();c=actor.static_mesh_component;c.modify();c.set_editor_property('use_default_collision',False)
                S.require(c.static_mesh.get_path_name().split('.')[0]==shore['destination']+'/'+row['mesh'] and str(c.get_collision_profile_name())=='BlockAll' and not c.get_editor_property('can_ever_affect_navigation'),'Expected static rock collision policy required')
                rot=actor.get_actor_rotation();pos=actor.get_actor_location();scale=actor.get_actor_scale3d();x,y,z=row['location_blender_m']
                S.require(max(abs(a-b) for a,b in zip([pos.x,pos.y,pos.z],[100*x,-100*y,100*z]))<.001 and max(abs(v-row['scale']) for v in [scale.x,scale.y,scale.z])<1e-6,'Source placement differs')
                S.require(abs(rot.pitch)<1e-6 and abs(rot.roll)<1e-6 and abs((rot.yaw+row['yaw_blender_degrees']+180)%360-180)<1e-6,'Source yaw differs')
            S.require(level.save_current_level(),'Explicit map save failed')
            current=A.packages();mapfile='SeaplaneVR/Maps/L_IslandJourney_V1.umap';S.require(set(current)==set(pins) and all(current[k]==v for k,v in pins.items() if k!=mapfile),'Only production map may change')
            pins=current;p.update(stage='SAVED',save_pid=os.getpid(),saved_receipt=(out/'result.json').relative_to(ROOT).as_posix(),visual_verdict='Incremental improvement: grounded cliff-foot forms in three matched views; repeated dark rock texture and regular cliffs still below AAA.',native_accepted=True);F.write(PROFILE,p)
        elif mode=='FRESH':
            S.require(p['stage']=='SAVED' and p['save_pid']!=os.getpid(),'Fresh editor required')
            expected=json.loads(gzip.decompress(((ROOT/p['saved_receipt']).parent/'world-after.json.gz').read_bytes()));S.compare_world(before,expected,N.C)
            for path in p['actors']:
                c=U.find_object(None,path).static_mesh_component
                S.require(not c.get_editor_property('use_default_collision') and str(c.get_collision_profile_name())=='BlockAll' and c.get_collision_enabled()==U.CollisionEnabled.QUERY_AND_PHYSICS and not c.get_editor_property('can_ever_affect_navigation'),'Fresh explicit collision policy differs')
            p['fresh_receipt']=(out/'result.json').relative_to(ROOT).as_posix();F.write(PROFILE,p)
        elif mode=='RESTORE':
            S.require(p['stage']=='PREVIEW','Existing preview required');S.require(U.EditorLoadingAndSavingUtils.load_map(S.MAP),'Restore saved map failed');p.update(stage='RESTORED',actors=[]);F.write(PROFILE,p);level.editor_set_game_view(False)
        elif mode=='CLOSE':S.require(p['stage']!='PREVIEW','Resolve unsaved preview before close');level.editor_set_game_view(False)
        after=observe();F.world_file(out/'world-after.json.gz',after);r.update(result='BEACH_TALUS_'+mode+'_PASS',packages=pins,actors=len(after['actors']),dirty=O.dirty_package_names(U))
    except Exception as e:r.update(error=str(e),traceback=traceback.format_exc())
    F.write(out/'result.json',r);S.require(r['result']!='FAIL',r.get('error','Native operation failed'))
    if mode=='CLOSE':U.SystemLibrary.execute_console_command(N.world(U),'QUIT_EDITOR')
    return json.dumps(dict(result=r['result'],receipt=str(out/'result.json'),pid=os.getpid()))
