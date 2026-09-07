"""Bounded shoreline grass groups, authored only through serialized Unreal MCP."""
from pathlib import Path
import copy, gzip, json, math, os, random, re, traceback
import unreal as U

ROOT = Path(__file__).resolve().parents[2]
import importlib.util
_spec = importlib.util.spec_from_file_location('_grass_assets', ROOT/'scripts/game/import_groundcover.py')
A = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(A)
S = A.S


def strip_grass(observation, prefix):
    result = copy.deepcopy(observation)
    result['actors'] = {k:v for k,v in result['actors'].items() if not v['label'].startswith(prefix)}
    return result


def verify_generated_poses(actual, expected):
    S.require(len(actual)==len(expected), 'Grass instance count differs')
    errors={'position_cm':0.,'quaternion_component':0.,'scale':0.}
    for a,b in zip(actual,expected):
        S.require(len(a)==len(b)==10 and all(math.isfinite(v) for v in a+b), 'Invalid grass transform')
        errors['position_cm']=max(errors['position_cm'],max(abs(x-y) for x,y in zip(a[:3],b[:3])))
        errors['quaternion_component']=max(errors['quaternion_component'],min(max(abs(x-y) for x,y in zip(a[3:7],b[3:7])),max(abs(x+y) for x,y in zip(a[3:7],b[3:7]))))
        errors['scale']=max(errors['scale'],max(abs(x-y) for x,y in zip(a[7:],b[7:])))
    # HISM uses float instance matrices; retain the existing 0.2mm position policy.
    S.require(errors['position_cm']<=.02 and errors['quaternion_component']<=2e-5 and errors['scale']<=2e-5, 'Generated/native grass transform mismatch')
    return errors


def plan(p, manifest, actors, world, Q, r):
    """Resolve every root and exclusion before spawning a single component."""
    grounds = [a for a in actors if any('SM_NAV_' in str(c.static_mesh) for c in a.get_components_by_class(U.StaticMeshComponent))]
    S.require(grounds, 'Actual navigation ground required')
    ignored = [a for a in actors if a not in grounds]
    shore = S.read(ROOT/'scripts/game/environment_shore_rocks.json')
    rocks = [a for a in actors if a.get_actor_label().startswith(shore['scene_prefix'])]
    S.require(len(rocks)==len(shore['placements'])==15, 'Saved shoreline context differs')
    exclusions=[]
    for actor in rocks:
        box=actor.static_mesh_component.static_mesh.get_bounding_box()
        exclusions.append((actor.get_actor_transform(), box.min, box.max))
    def inside_rock(x,y):
        for transform, low, high in exclusions:
            local=transform.inverse_transform_location(U.Vector(x,y,0))
            if low.x-18 < local.x < high.x+18 and low.y-18 < local.y < high.y+18:
                return True
        return False
    rng=random.Random(p['instancing_seed'])
    names=[v['lods'][0]['name'] for v in manifest['variants']]
    groups={name:[] for name in names}
    accepted=[]
    r['patches']=[]
    for patch in p['patches']:
        count=0
        rejected={'ellipse':0,'spacing':0,'rock':0,'ground':0,'route':0}
        for attempt in range(patch['count']*50):
            if count==patch['count']: break
            dx,dy=rng.uniform(-1,1),rng.uniform(-1,1)
            # Irregular taper; fewer roots on the outer edge of each ellipse.
            radius2=dx*dx+dy*dy
            if radius2>1 or rng.random() < .35*radius2:
                rejected['ellipse']+=1; continue
            x,y=patch['xy_cm'][0]+dx*patch['radii_cm'][0],patch['xy_cm'][1]+dy*patch['radii_cm'][1]
            if not (9250<x<12000 and -19500<y<-11000):
                rejected['route']+=1; continue
            if any((x-a)**2+(y-b)**2 < p['min_spacing_cm']**2 for a,b in accepted):
                rejected['spacing']+=1; continue
            if inside_rock(x,y):
                rejected['rock']+=1; continue
            hit=Q.hit_record(U,U.SystemLibrary.line_trace_single_by_profile(world,U.Vector(x,y,20000),U.Vector(x,y,-200),U.Name('PhysicsActor'),True,ignored,U.DrawDebugTrace.NONE,False))
            if not hit['blocking_hit'] or hit['impact_normal'][2]<.96 or not 50<hit['impact_point_cm'][2]<200:
                rejected['ground']+=1; continue
            name=rng.choice(names)
            scale=rng.uniform(*p['scale_range'])
            location=[x,y,hit['impact_point_cm'][2]-p['root_burial_cm']]
            yaw=rng.uniform(0,360)
            transform=U.Transform(U.Vector(*location),U.Rotator(pitch=0,yaw=yaw,roll=0),U.Vector(scale,scale,scale))
            groups[name].append(transform)
            accepted.append((x,y));count+=1
        r['patches'].append({'patch':patch,'accepted':count,'rejected':rejected})
        S.require(count>=patch['count']*.65, 'Patch too obstructed; inspect before changing its bounds')
    S.require(all(groups.values()), 'Every inspected source variant must be represented')
    r['planned_count']=len(accepted)
    return groups


def instance_bounds(c, count, I):
    # Legacy native audit is frozen to21 forest assets; its counters are protected.
    # Verify public component bounds against every transformed all-LOD mesh corner.
    def corners(low,high): return [U.Vector(x,y,z) for x in [low[0],high[0]] for y in [low[1],high[1]] for z in [low[2],high[2]]]
    def xyz(v): return [v.x,v.y,v.z]
    def bounds(points): return [[min(v[k] for v in points) for k in range(3)],[max(v[k] for v in points) for k in range(3)]]
    mesh=I.common.mesh_bounds(c.static_mesh)
    local=corners(mesh['min_cm'],mesh['max_cm'])
    expected=bounds([xyz(c.get_instance_transform(i,True).transform_location(v)) for i in range(count) for v in local])
    origin,extent,_=U.SystemLibrary.get_component_bounds(c)
    component=[xyz(origin-extent),xyz(origin+extent)]
    for enclosing in [component]:
        S.require(all(math.isfinite(v) for row in enclosing for v in row), 'Non-finite grass bounds')
        S.require(all(enclosing[0][k]<=expected[0][k]+.1 and enclosing[1][k]>=expected[1][k]-.1 for k in range(3)), 'Grass cached bounds miss an instance')
    return {'public_instance_count':count,'component_world_bounds_cm':component,'expected_world_bounds_cm':expected,
            'scope':'Public instance transforms and component bounds; private cluster counts/readiness are unverified',
            'legacy_native_audit_unavailable':'Fixed forest scope rejects grass; NumBuiltInstances is protected from Python'}



def inspect(owned,p,H,I):
    rows={}
    for actor in owned:
        scope=H.actor_primitive_scope(actor)
        c=H.live_hism(actor)
        mesh=c.static_mesh
        S.require(mesh and mesh.get_path_name().split('.')[0].startswith(p['destination']+'/SM_ShoreGrass_'), 'Unexpected grass mesh')
        S.require(c.get_collision_enabled()==U.CollisionEnabled.NO_COLLISION and str(c.get_collision_profile_name())=='NoCollision', 'Grass must not create collision')
        S.require(not c.get_editor_property('generate_overlap_events') and not c.is_simulating_physics(), 'Grass overlap or physics enabled')
        S.require(c.get_editor_property('instance_start_cull_distance')==p['start_cull_distance_cm'] and c.get_editor_property('instance_end_cull_distance')==p['end_cull_distance_cm'], 'Grass culling differs')
        S.require(c.get_editor_property('instancing_random_seed')==p['instancing_seed'], 'Grass seed differs')
        S.require(c.get_material(0).get_path_name().split('.')[0]==p['destination']+'/M_ShoreGrass', 'Grass instance material differs')
        S.require(c.get_editor_property('visible') and not c.get_editor_property('hidden_in_game') and c.get_editor_property('render_in_main_pass'), 'Grass visibility differs')
        S.require(c.get_editor_property('cast_shadow') and c.get_editor_property('cast_dynamic_shadow'), 'Grass shadow policy differs')
        count=c.get_instance_count()
        S.require(count>0, 'Empty grass group')
        bounds=instance_bounds(c,count,I)
        rows[mesh.get_name()]={'actor':actor.get_path_name(),'count':count,'poses':[H.observed_pose(c.get_instance_transform(i,True)) for i in range(count)],'primitive_scope':scope,'instance_bounds':bounds}
    S.require(len(rows)==len(owned)==5, 'Exactly five grass groups required')
    return rows


def main(mode,run_id):
    S.require(mode in ['INSPECT','CURRENT','PREVIEW','SAVE','AUDIT','RESTORE'], 'Unknown fixed grass placement operation')
    S.require(re.fullmatch('[A-Za-z0-9_-]{1,70}',run_id), 'Safe fresh run ID required')
    out=ROOT/'gates/mcp'/run_id
    S.require(not out.exists(), 'Retain previous receipt')
    out.mkdir(parents=True)
    r={'mode':mode,'pid':os.getpid(),'result':'FAIL','AAA_accepted':False,'construction_steps':{}}
    try:
        p=S.read(ROOT/'scripts/game/environment_groundcover.json')
        S.require(mode!='PREVIEW' or (p['visual_status']!='PARKED' and p['visual_cycles_used']<3), 'Grass visual cycle cap closed')
        N=A.module('_grass_scene','scripts/game/make_navigation_scene.py')
        O=A.module('_grass_scene_observer','scripts/game/assign_production_cockpit.py')
        H=A.module('_grass_hism','scripts/game/place_foliage_rollout.py')
        Q=A.module('_grass_ground','scripts/game/probe_journey_spawn.py')
        I=A.module('_grass_asset_read','scripts/game/import_navigation_runtime.py')
        manifest=S.read(ROOT/p['source_directory']/'manifest.json')
        for name,digest in manifest['files'].items():
            S.require(S.sha(ROOT/p['source_directory']/name)==digest, 'Pinned source grass export changed')
        world=N.world(U)
        level=U.get_editor_subsystem(U.LevelEditorSubsystem)
        sub=U.get_editor_subsystem(U.EditorActorSubsystem)
        S.require(world.get_outermost().get_path_name()==S.MAP and not level.is_in_play_in_editor(), 'Production editor required')
        S.require(set(O.dirty_package_names(U)) <= ({S.MAP} if mode in ['CURRENT','SAVE','AUDIT','RESTORE'] else set()), 'Unrelated dirty packages')
        before=O.observe(U,N)
        actors=list(sub.get_all_level_actors())
        owned=[a for a in actors if a.get_actor_label().startswith(p['scene_prefix'])]
        r['selected']=[a.get_path_name() for a in sub.get_selected_level_actors()]
        if mode!='RESTORE':
            r['assets']=A.asset_facts(p,manifest,I)
            r['blueprint_scope']=H.blueprint_primitive_scope()
            S.require(all(H.hism_python_bindings().values()), 'Required HISM methods unavailable')
        baseline=json.loads(gzip.decompress((ROOT/p['baseline_world']).read_bytes()))
        S.compare_world(strip_grass(before,p['scene_prefix']),baseline,N.C)
        if mode=='PREVIEW':
            S.require(not owned, 'Inspect existing grass; first placement requires no owned groups')
            groups=plan(p,manifest,actors,world,Q,r)
            blueprint=U.EditorAssetLibrary.load_blueprint_class(H.c.BP)
            settings={'cast_shadow':True,'instancing_seed':p['instancing_seed'],'start_cull_distance_cm':p['start_cull_distance_cm'],'end_cull_distance_cm':p['end_cull_distance_cm']}
            for name,transforms in groups.items():
                actor=sub.spawn_actor_from_class(blueprint,U.Vector(),U.Rotator())
                S.require(actor and actor.get_class()==blueprint, 'Grass HISM spawn failed')
                H.actor_primitive_scope(actor)
                actor.set_actor_label(p['scene_prefix']+name[-1])
                actor.set_editor_property('tags',[U.Name(p['scene_tag'])])
                actor.set_folder_path(U.Name('SeaplaneVR/Environment/ShoreGrass'))
                owned.append(actor)
                mesh=U.load_asset(p['destination']+'/'+name)
                roles=[str(s.get_editor_property('imported_material_slot_name')) for s in mesh.get_editor_property('static_materials')]
                spec={'derivative_mesh_proposed':mesh.get_path_name(),'material_mapping':{role:p['destination']+'/M_ShoreGrass.M_ShoreGrass' for role in roles}}
                steps=r['construction_steps'][name]=[]
                H.populate_hism(actor,spec,settings,transforms,steps)
                actual=[H.observed_pose(H.live_hism(actor).get_instance_transform(i,True)) for i in range(len(transforms))]
                r.setdefault('generated_pose_errors',{})[name]=verify_generated_poses(actual,[H.observed_pose(t) for t in transforms])
        if mode=='RESTORE':
            for actor in owned: S.require(sub.destroy_actor(actor), 'Grass actor removal failed')
        elif mode in ['CURRENT','PREVIEW','SAVE','AUDIT']:
            r['rows']=inspect(owned,p,H,I)
            if mode=='AUDIT':
                S.require(p.get('saved_world') and p.get('saved_receipt'), 'Pinned saved grass observations required for fresh audit')
                saved=S.read(ROOT/p['saved_receipt'])
                S.require(saved['mode']=='SAVE' and saved['result']=='PASS' and saved['pid']!=os.getpid(), 'Different successful save process required')
                for name,row in r['rows'].items():
                    N.C.equal(row['poses'],saved['rows'][name]['poses'],'Persisted grass poses')
        after=O.observe(U,N)
        S.compare_world(strip_grass(after,p['scene_prefix']),baseline,N.C)
        S.compare_world(strip_grass(after,p['scene_prefix']),strip_grass(before,p['scene_prefix']),N.C)
        if mode in ['INSPECT','CURRENT','SAVE','AUDIT']: S.compare_world(after,before,N.C)
        if mode=='AUDIT': S.compare_world(after,json.loads(gzip.decompress((ROOT/p['saved_world']).read_bytes())),N.C)
        S.require(r['selected']==[a.get_path_name() for a in sub.get_selected_level_actors()], 'Editor selection changed')
        if mode in ['SAVE','RESTORE']: S.require(level.save_current_level(), 'Explicit grass map save failed')
        r['dirty_after']=O.dirty_package_names(U)
        r['actor_count']=len(after['actors'])
        r['owned_count']=sum(a['label'].startswith(p['scene_prefix']) for a in after['actors'].values())
        r['instance_count']=sum(row['count'] for row in r.get('rows',{}).values())
        (out/'world-after.json.gz').write_bytes(gzip.compress(json.dumps(after,sort_keys=True).encode(),mtime=0))
        r['profile_sha256']=S.sha(ROOT/'scripts/game/environment_groundcover.json')
        r['result']='PASS'
    except Exception as error:
        r.update(error=str(error),traceback=traceback.format_exc())
    (out/'result.json').write_text(json.dumps(r,indent=2,default=str)+'\n')
    S.require(r['result']=='PASS',r.get('error','Grass placement failed'))
    return json.dumps({k:r[k] for k in ['result','mode','pid','actor_count','owned_count','instance_count','dirty_after']}|{'receipt':str(out/'result.json')})
