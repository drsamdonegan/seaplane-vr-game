"""Versioned island-only HISM placement from the verified Blender canopy manifest."""
from pathlib import Path
import json
import math
import os
import re
import shutil
import traceback

ROOT=Path(__file__).resolve().parents[2]
CONFIG='new_island_canopy_v12.json'

def recipe():return json.loads((ROOT/'scripts/game'/CONFIG).read_text())

def source(N,p):
    out=ROOT/p['source_directory'];r=json.loads((out/'manifest.json').read_text())
    if r['result']!='CANOPY_SOURCE_PASS' or N.sha(Path(r['source']))!=r['source_sha256']:raise RuntimeError('Saved canopy source required')
    authored=out/'authoring-config.json'
    if N.sha(authored)!=r['config_sha256'] or json.loads(authored.read_text())!=p:raise RuntimeError('Immutable canopy source recipe differs')
    terrain=json.loads((ROOT/'scripts/game'/p['terrain_config']).read_text());_,ground=N.source(terrain)
    if ground['source_sha256']!=p['terrain_sha256'] or r['terrain_sha256']!=p['terrain_sha256']:raise RuntimeError('Canopy terrain revision differs')
    if N.sha(ROOT/p['tree_source'])!=p['tree_source_sha256']:raise RuntimeError('Tree source changed')
    for path,digest in p.get('additional_tree_sources',{}).items():
        if N.sha(ROOT/path)!=digest:raise RuntimeError('Qualified additional tree source changed')
    names={x['name'] for x in p['prototypes']};counts={n:0 for n in names}
    if [x['id'] for x in r['placements']]!=list(range(r['count'])):raise RuntimeError('Placement identity differs')
    for row in r['placements']:
        if row['prototype'] not in counts:raise RuntimeError('Undeclared plant prototype')
        counts[row['prototype']]+=1
        if any(all(row['bounds_m'][0][a]<=q['high'][a] and row['bounds_m'][1][a]>=q['low'][a] for a in range(3)) for q in p['protected_prisms_m']):raise RuntimeError('Canopy intrudes into declared gameplay prism')
    if counts!=r['counts'] or not all(counts.values()) or sum(counts.values())!=r['count']:raise RuntimeError('Canopy inventory differs')
    for row in p['prototypes']:
        path=ROOT/'unreal/SeaplaneVR/Content'/(row['mesh'].split('.')[0][6:]+'.uasset')
        if N.sha(path)!=row['mesh_sha256']:raise RuntimeError('Inspected native tree bytes changed')
    return terrain,r

def actors(N):
    return [a for a in N.U.get_editor_subsystem(N.U.EditorActorSubsystem).get_all_level_actors()
            if any(str(t).startswith('island_02:canopy_') for t in a.tags)]

def materials(N,p,create=False):
    U=N.U;targets={}
    for origin,row in p['materials'].items():
        original=U.load_asset(origin);path=p['native_directory']+'/'+row['name']
        file=ROOT/'unreal/SeaplaneVR/Content'/(origin.split('.')[0][6:]+'.uasset')
        if N.sha(file)!=row['sha256'] or not isinstance(original,U.MaterialInstanceConstant):raise RuntimeError('Inspected source foliage material required')
        mi=U.load_asset(path) if U.EditorAssetLibrary.does_asset_exist(path) else None
        if mi is None and create:
            mi=U.EditorAssetLibrary.duplicate_asset(origin,path)
            if not mi:raise RuntimeError('Canopy material copy failed')
            U.EditorAssetLibrary.set_metadata_tag(mi,'SeaplaneVR.IslandId','island_02')
            U.EditorAssetLibrary.set_metadata_tag(mi,'SeaplaneVR.SourceMaterial',origin)
            if not U.EditorAssetLibrary.save_loaded_asset(mi,False):raise RuntimeError('Canopy material save failed')
        if mi is None:raise RuntimeError('Create inspected island canopy materials first')
        if U.EditorAssetLibrary.get_metadata_tag(mi,'SeaplaneVR.SourceMaterial')!=origin or mi.get_editor_property('parent')!=original.get_editor_property('parent'):raise RuntimeError('Canopy material provenance differs')
        targets[origin]=mi
    for origin,digest in p.get('direct_materials',{}).items():
        material=U.load_asset(origin)
        file=ROOT/'unreal/SeaplaneVR/Content'/(origin.split('.')[0][6:]+'.uasset')
        if N.sha(file)!=digest or not isinstance(material,U.Material):raise RuntimeError('Qualified direct foliage material changed')
        if not material.get_editor_property('dithered_lod_transition') or not material.get_editor_property('used_with_instanced_static_meshes'):raise RuntimeError('Direct foliage material LOD/instancing usage differs')
        targets[origin]=material
    return targets

def transform(N,terrain,row):
    U=N.U;t=U.Transform();t.translation=N.local_world(terrain,row['location_m'])
    t.rotation=U.Rotator(pitch=0,yaw=terrain['world_transform']['yaw_deg']+row['yaw_deg'],roll=0).quaternion()
    t.scale3d=U.Vector(*row['scale']);return t

def preflight(N,p,out):
    U=N.U;N.clean_world();terrain,r=source(N,p);N.verify_destination(terrain);N.preserve_home(terrain,True)
    if actors(N):raise RuntimeError('Canopy already exists; inspect the saved candidate')
    F=N.module('place_foliage_rollout');bindings=F.hism_python_bindings()
    if not all(bindings.values()):raise RuntimeError('Required HISM public methods unavailable')
    scope=F.blueprint_primitive_scope()
    existing=[c for a in U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors()
              for c in a.get_components_by_class(U.HierarchicalInstancedStaticMeshComponent) if c.static_mesh]
    sample=existing[0]
    centre,extent,_=U.SystemLibrary.get_component_bounds(sample)
    found=list(sample.get_instances_overlapping_sphere(centre,math.sqrt(sum(v*v for v in N.xyz(extent)))+1,True))
    if set(found)!=set(range(sample.get_instance_count())):raise RuntimeError('Native spatial query misses existing instances')
    facts=dict(component=sample.get_path_name(),instances=sample.get_instance_count(),spatial_query_instances=len(found),
               scope='Supported native bounds/spatial query. Internal tree build counters are not exposed to Python.')
    N.write(out/'hism-preflight.json',dict(methods=bindings,blueprint=scope,actual_property_readback=facts))
    return dict(result='CANOPY_PREFLIGHT_PASS',plants=r['count'],groups=len(r['counts']),hism_readback=facts)

def verify(N,p,out):
    U=N.U;terrain,r=source(N,p);owned=actors(N);targets=materials(N,p);F=N.module('place_foliage_rollout')
    names={x['name']:x for x in p['prototypes']};byname={}
    for a in owned:
        tags=[str(t) for t in a.tags]
        if tags!=['island_02',p['actor_tag']] or a.get_class().get_path_name()!=p['actor_class']:raise RuntimeError('Canopy actor scope differs')
        c=F.live_hism(a);name=a.get_actor_label().removeprefix('Island02_Canopy_')
        if name not in names or name in byname or a.get_actor_label()!='Island02_Canopy_'+name:raise RuntimeError('Exact canopy actor inventory required')
        byname[name]=a
    if set(byname)!=set(names):raise RuntimeError('Incomplete canopy groups')
    records=[];max_ground_error=0.;H=N.module('probe_journey_spawn');world=N.clean_world(False)
    for name,proto in names.items():
        a=byname[name];c=F.live_hism(a);F.actor_primitive_scope(a)
        if c.static_mesh.get_path_name()!=proto['mesh'] or N.xyz(a.get_actor_location())!=[0,0,0] or N.xyz(a.get_actor_scale3d())!=[1,1,1]:raise RuntimeError('Canopy prototype/actor transform differs')
        expected=[row for row in r['placements'] if row['prototype']==name]
        if c.get_instance_count()!=len(expected):raise RuntimeError('HISM dropped/added plants')
        poses=[];bound_points=[]
        for i,row in enumerate(expected):
            wanted=transform(N,terrain,row);actual=c.get_instance_transform(i,True)
            if math.dist(N.xyz(wanted.translation),N.xyz(actual.translation))>.05 or math.dist(N.xyz(wanted.scale3d),N.xyz(actual.scale3d))>1e-5:raise RuntimeError('Saved canopy transform differs')
            q1=wanted.rotation;q2=actual.rotation
            if abs(abs(q1.x*q2.x+q1.y*q2.y+q1.z*q2.z+q1.w*q2.w)-1)>1e-5:raise RuntimeError('Canopy rotation differs')
            poses.append(N.pose(actual));b=proto['bounds_cm']
            for x in (b[0][0],b[1][0]):
                for y in (b[0][1],b[1][1]):
                    for z in (b[0][2],b[1][2]):bound_points.append(N.xyz(actual.transform_location(U.Vector(x,y,z))))
            # Positive native ground control for every saved source placement.
            target=[row['location_m'][0],row['location_m'][1],row['ground_z_m']]
            hit=H.hit_record(U,U.SystemLibrary.line_trace_single_by_profile(world,N.local_world(terrain,[target[0],target[1],target[2]+2]),N.local_world(terrain,[target[0],target[1],target[2]-2]),U.Name('PhysicsActor'),True,[],U.DrawDebugTrace.NONE,False))
            error=math.dist(hit['impact_point_cm'],N.xyz(N.local_world(terrain,target))) if hit['blocking_hit'] else float('inf')
            if error>2:
                N.write(out/'canopy-ground-failure.json',dict(prototype=name,instance=i,source_placement=row,
                        expected_cm=N.xyz(N.local_world(terrain,target)),hit=hit,error_cm=error,
                        trace_start_cm=N.xyz(N.local_world(terrain,[target[0],target[1],target[2]+2])),
                        trace_end_cm=N.xyz(N.local_world(terrain,[target[0],target[1],target[2]-2]))))
                raise RuntimeError('Native tree root ground differs; see canopy-ground-failure.json')
            max_ground_error=max(max_ground_error,error)
        settings=p['runtime'];body=c.get_editor_property('body_instance')
        wanted={'instancing_random_seed':settings['instancing_seed'],'instance_start_cull_distance':settings['start_cull_distance_cm'],
                'instance_end_cull_distance':settings['end_cull_distance_cm'],'cast_shadow':settings['cast_shadow'],
                'cast_dynamic_shadow':settings['cast_shadow'],'visible':True,'hidden_in_game':False,'render_in_main_pass':True,'generate_overlap_events':False}
        if any(c.get_editor_property(k)!=v for k,v in wanted.items()):raise RuntimeError('Canopy runtime setting differs')
        if c.get_collision_enabled()!=U.CollisionEnabled.NO_COLLISION or str(c.get_collision_profile_name())!='NoCollision' or c.is_simulating_physics() or body.get_editor_property('auto_weld') or body.get_editor_property('simulate_physics'):raise RuntimeError('Render-only canopy collision changed')
        if c.get_editor_property('mobility')!=U.ComponentMobility.MOVABLE or c.get_editor_property('forced_lod_model')!=0 or c.get_editor_property('bounds_scale')!=1:raise RuntimeError('Canopy LOD/mobility/bounds differs')
        for i,origin in enumerate(proto['materials']):
            if c.get_material(i)!=targets[origin]:raise RuntimeError('Canopy material binding differs')
        count=proto.get('override_material_count',len(proto['materials']))
        if c.get_num_materials()!=len(proto['materials']):raise RuntimeError('Canopy material count differs')
        if len(c.get_editor_property('override_materials'))!=count:raise RuntimeError('Canopy override array count differs')
        if len(c.static_mesh.get_editor_property('static_materials'))!=len(proto['materials']):raise RuntimeError('Canopy native mesh slots differ')
        if any(c.get_material(i) is not None for i in range(len(proto['materials']),count)):raise RuntimeError('Unused canopy override must be empty')
        low=[min(q[i] for q in bound_points) for i in range(3)];high=[max(q[i] for q in bound_points) for i in range(3)]
        centre,extent,_=U.SystemLibrary.get_component_bounds(c);actual_low=N.xyz(centre-extent);actual_high=N.xyz(centre+extent)
        if any(actual_low[i]>low[i]+.1 or actual_high[i]<high[i]-.1 for i in range(3)):
            N.write(out/'canopy-bounds-failure.json',dict(prototype=name,expected=[low,high],actual=[actual_low,actual_high]))
            raise RuntimeError('Component bounds clip authored all-LOD plants')
        found=list(c.get_instances_overlapping_sphere(centre,math.sqrt(sum(v*v for v in N.xyz(extent)))+1,True))
        if set(found)!=set(range(len(expected))):raise RuntimeError('Native spatial query misses or duplicates plants')
        records.append(dict(actor=a.get_path_name(),prototype=name,instances=len(expected),spatial_query_instances=len(found),component_bounds_cm=[actual_low,actual_high],poses=poses))
    N.write(out/'canopy-verification.json',dict(source_sha256=r['source_sha256'],groups=records,maximum_ground_error_cm=max_ground_error))
    return dict(result='CANOPY_VERIFY_PASS',actor_count=len(records),plants=r['count'],native_ground_controls=r['count'],maximum_ground_error_cm=max_ground_error,
                source_sha256=r['source_sha256'],scope='Native instances, spatial query, bounds, ground and saved settings; internal tree build counters, pixels/motion/performance are separate')

def verify_optional(N,terrain,out):
    owned=actors(N)
    if not owned:return dict(actor_count=0)
    p=recipe();candidate=json.loads((ROOT/'scripts/game'/p['terrain_config']).read_text())
    if candidate['source_directory']!=terrain['source_directory']:raise RuntimeError('Canopy must be reprojected for changed terrain')
    return verify(N,p,out)

def place(N,p,out):
    U=N.U;preflight(N,p,out);terrain,r=source(N,p);targets=materials(N,p,True);F=N.module('place_foliage_rollout')
    shutil.copy2(ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap',out/'L_IslandJourney_V1-before.umap')
    steps=[];added=[]
    try:
        with U.ScopedEditorTransaction('Island02 compact wooded rim'):
            cls=U.load_class(None,p['actor_class'])
            if not cls:raise RuntimeError('Inspected HISM actor class unavailable')
            for proto in p['prototypes']:
                mesh=U.load_asset(proto['mesh']);slots=mesh.get_editor_property('static_materials')
                if len(slots)!=len(proto['materials']):raise RuntimeError('Inspected prototype material inventory changed')
                spec=dict(derivative_mesh_proposed=proto['mesh'],material_mapping={str(slot.get_editor_property('imported_material_slot_name')):targets[proto['materials'][i]].get_path_name() for i,slot in enumerate(slots)})
                a=U.get_editor_subsystem(U.EditorActorSubsystem).spawn_actor_from_class(cls,U.Vector(0,0,0),U.Rotator(0,0,0))
                a.set_actor_label('Island02_Canopy_'+proto['name']);a.set_folder_path('Islands/Island02/Canopy')
                a.set_editor_property('tags',[U.Name('island_02'),U.Name(p['actor_tag'])]);added.append(a.get_path_name())
                poses=[transform(N,terrain,row) for row in r['placements'] if row['prototype']==proto['name']]
                F.populate_hism(a,spec,p['runtime'],poses,steps)
                for i in range(len(proto['materials']),proto.get('override_material_count',len(proto['materials']))):
                    F.live_hism(a).set_material(i,None)
        result=verify(N,p,out);preserved,_=N.preserve_home(terrain,True)
        return dict(result='CANOPY_PLACED_UNSAVED',verification=result,preservation=preserved,added=added,scope='Inspect actual native views and saved readback before SAVE')
    finally:N.write(out/'placement-steps.json',dict(added=added,steps=steps))

def main(N,mode,run_id):
    if mode not in ('PREFLIGHT','PLACE','CHECK','SAVE','AUDIT') or not re.fullmatch(r'[a-z0-9-]{1,70}',run_id):raise ValueError('Declared canopy placement operation required')
    out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(parents=True,exist_ok=False)
    record=dict(mode='CANOPY_'+mode,pid=os.getpid(),result='FAIL',script_sha256=N.sha(Path(__file__)))
    try:
        p=recipe();N.clean_world(mode in ('PREFLIGHT','PLACE','AUDIT'))
        if mode=='PREFLIGHT':record.update(preflight(N,p,out))
        elif mode=='PLACE':record.update(place(N,p,out))
        else:
            record.update(verify(N,p,out))
            if mode in ('SAVE','AUDIT'):
                checks=N.module('new_island_lagoon_native').surfaces(N,mode,out)
                record.update(result='CANOPY_'+mode+'_PASS',checks=checks,map_sha256=checks['map_sha256'])
        N.write(out/'result.json',record);return json.dumps(record)
    except Exception:
        record['error']=traceback.format_exc();N.write(out/'result.json',record);raise
