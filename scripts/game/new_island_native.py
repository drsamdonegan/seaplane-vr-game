"""Serial MCP operations for island_02; never rebuilds or replaces the home world."""
from pathlib import Path
import gzip
import hashlib
import importlib.util
import itertools
import json
import os
import re
import traceback
import math

import unreal as U

ROOT = Path(__file__).resolve().parents[2]
MAP = "/Game/SeaplaneVR/Maps/L_IslandJourney_V1"
OUT = Path("D:/SeaplaneVR-Authoring/new-island/native")


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8")


def sha(path):
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def module(name):
    spec = importlib.util.spec_from_file_location("_island02_" + name, ROOT / "scripts/game" / (name + ".py"))
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def xyz(v):
    return [v.x, v.y, v.z]


def pose(t):
    return dict(location_cm=xyz(t.translation), quaternion_xyzw=[t.rotation.x, t.rotation.y, t.rotation.z, t.rotation.w], scale=xyz(t.scale3d))


def packages():
    content = ROOT / "unreal/SeaplaneVR/Content"
    return {p.relative_to(content).as_posix(): sha(p) for p in content.rglob("*") if p.is_file() and p.suffix in (".uasset", ".umap")}


def clean_world(require_clean=True):
    if Path(U.Paths.project_dir()).resolve() != (ROOT / "unreal/SeaplaneVR").resolve():
        raise RuntimeError("Wrong project")
    level = U.get_editor_subsystem(U.LevelEditorSubsystem)
    if level.is_in_play_in_editor():
        raise RuntimeError("Stop owned PIE before editing")
    world = U.get_editor_subsystem(U.UnrealEditorSubsystem).get_editor_world()
    if world.get_outermost().get_path_name() != MAP:
        raise RuntimeError("Current production map must already be loaded")
    dirty = list(U.EditorLoadingAndSavingUtils.get_dirty_content_packages()) + list(U.EditorLoadingAndSavingUtils.get_dirty_map_packages())
    if dirty and require_clean:
        raise RuntimeError("Inspect unsaved packages first: " + str([p.get_path_name() for p in dirty]))
    return world


def config():
    return json.loads((ROOT / "scripts/game/new_island.json").read_text())


def source(p):
    directory=ROOT/p['source_directory']
    report=json.loads((directory/'manifest.json').read_text())
    if report['result']!=p.get('source_result','BLOCKOUT_SOURCE_PASS') or sha(Path(report['source']))!=report['source_sha256']:
        raise RuntimeError('Saved Blender source verification failed')
    authored=directory/'authoring-config.json'
    if not authored.exists() or sha(authored)!=report['config_sha256']:raise RuntimeError('Exact source authoring config required')
    old=json.loads(authored.read_text())
    for key in ('feature_id','seed','source_directory','native_directory','coordinates','terrain','materials'):
        if p[key]!=old[key]:raise RuntimeError('Geometry/source setting changed; author a new source revision: '+key)
    for key in ('geometry_module','massing','actor_tag','blend_name','source_result','steep_ground_to_rock_normal_z','geology','lagoon','compact','arch','shore_revision','cliff_revision','cliff_form_revision','coast_revision','extra_meshes','collision_origin_local_m','collision_heights_m'):
        if p.get(key)!=old.get(key):raise RuntimeError('Art source setting changed: '+key)
    names=[f'SM_Island02_Sector_{i:02d}' for i in range(p['terrain']['sectors'])]+['SM_Island02_LagoonFloor']+p.get('extra_meshes',[])
    if [r['name'] for r in report['meshes']]!=names:raise RuntimeError('Exact declared source mesh inventory required')
    for row in report['meshes']:
        if sha(directory/(row['name']+'.fbx'))!=row['fbx_sha256']:raise RuntimeError('FBX source changed')
    return directory,report


def preserve_home(p,allow_map_change=False):
    baseline=Path(p['baseline'])
    expected=json.loads((baseline/'packages.json').read_text())
    current=packages()
    for path,digest in expected.items():
        if allow_map_change and path=='SeaplaneVR/Maps/L_IslandJourney_V1.umap':continue
        if current.get(path)!=digest:raise RuntimeError('Protected home package changed: '+path)
    N,O=module('make_navigation_scene'),module('assign_production_cockpit')
    before=json.loads(gzip.decompress((baseline/'world.json.gz').read_bytes()))
    after=O.observe(U,N)
    # A declared local reflection setup can substitute only the shared sea's one
    # material slot. Its original graph/packages and every other property stay checked.
    compared=module('new_island_water_native').normalize_shared_binding(module('new_island_native'),p,before,after)
    for path,row in before['actors'].items():
        N.C.equal(compared['actors'].get(path),row,'Protected home actor '+path)
    N.C.equal(after['world_defaults'],before['world_defaults'],'Home world defaults')
    extras=set(after['actors'])-set(before['actors'])
    for path in extras:
        if 'island_02' not in after['actors'][path]['tags']:raise RuntimeError('Unexpected new actor')
    return dict(home_actors=len(before['actors']),unchanged_home_packages=len(expected)-(1 if allow_map_change else 0),destination_actors=len(extras)),after


def create_materials(p):
    E=U.MaterialEditingLibrary;assets=U.AssetToolsHelpers.get_asset_tools();result={}
    for name,settings in p['materials'].items():
        asset_name='M_Island02_'+name;path=p['native_directory']+'/'+asset_name
        material=U.EditorAssetLibrary.load_asset(path) if U.EditorAssetLibrary.does_asset_exist(path) else None
        if material is None:
            material=assets.create_asset(asset_name,p['native_directory'],U.Material,U.MaterialFactoryNew())
            colour=E.create_material_expression(material,U.MaterialExpressionConstant3Vector,-250,0)
            colour.set_editor_property('constant',U.LinearColor(*settings['base_colour'],1))
            E.connect_material_property(colour,'',U.MaterialProperty.MP_BASE_COLOR)
            rough=E.create_material_expression(material,U.MaterialExpressionConstant,-250,140)
            rough.set_editor_property('r',settings['roughness']);E.connect_material_property(rough,'',U.MaterialProperty.MP_ROUGHNESS)
            E.recompile_material(material)
            if not U.EditorAssetLibrary.save_loaded_asset(material,False):raise RuntimeError('Material save failed')
        result[name]=material
    return result


def verify_mesh(mesh,row,directory):
    expectations=json.loads((directory/'native-expectations.json').read_text())
    expected=expectations[row['name']]['vertices_cm']
    vertices=[];triangles=0;topology=[]
    for section in range(mesh.get_num_sections(0)):
        data=U.ProceduralMeshLibrary.get_section_from_static_mesh(mesh,0,section)
        vertices.extend(xyz(v) for v in data[0]);triangles+=len(data[1])//3
        if row.get('triangle_positions_sha256'):
            points=[tuple(xyz(v)) for v in data[0]]
            topology.extend(tuple(sorted(points[int(i)] for i in data[1][j:j+3])) for j in range(0,len(data[1]),3))
    if triangles!=row['triangles']:raise RuntimeError('Triangle count differs: '+row['name'])
    if row.get('triangle_positions_sha256'):
        import struct
        digest=hashlib.sha256()
        for triangle in sorted(topology):digest.update(struct.pack('<9f',*(x for point in triangle for x in point)))
        if digest.hexdigest()!=row['triangle_positions_sha256']:raise RuntimeError('Triangle connectivity differs: '+row['name'])
    # Dense authored rock normally imports exactly. Set equality is the same
    # bidirectional position condition at zero error and avoids millions of
    # unnecessary neighbourhood lookups on the editor game thread.
    if {tuple(v) for v in vertices}=={tuple(v) for v in expected}:
        return dict(name=row['name'],triangles=triangles,maximum_coordinate_error_cm=0.,mesh_bounds_cm=[xyz(mesh.get_bounding_box().min),xyz(mesh.get_bounding_box().max)])
    # Spatial bins avoid requiring numpy in Unreal's embedded Python. Bidirectional
    # comparison catches missing vertices as well as coordinate-system/scale errors.
    tolerance=.02;max_distance=0.
    neighbours=list(itertools.product((-1,0,1),repeat=3))
    for a,b in ((vertices,expected),(expected,vertices)):
        bins={}
        for v in b:bins.setdefault(tuple(math.floor(x/tolerance) for x in v),[]).append(v)
        for v in a:
            cell=tuple(math.floor(x/tolerance) for x in v);distance=float('inf')
            for shift in neighbours:
                for q in bins.get(tuple(cell[i]+shift[i] for i in range(3)),[]):
                    distance=min(distance,math.dist(v,q))
            max_distance=max(max_distance,distance)
    if max_distance>.02:raise RuntimeError('Source/native coordinate mismatch cm: '+str(max_distance))
    return dict(name=row['name'],triangles=triangles,maximum_coordinate_error_cm=max_distance,mesh_bounds_cm=[xyz(mesh.get_bounding_box().min),xyz(mesh.get_bounding_box().max)])


def import_meshes(p,out,pilot):
    directory,report=source(p);preserve_home(p,True)
    materials=create_materials(p);I=module('import_s21');records=[]
    sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem)
    targets=report['meshes'][:1] if pilot else report['meshes']
    for row in targets:
        path=p['native_directory']+'/'+row['name']
        mesh=U.EditorAssetLibrary.load_asset(path) if U.EditorAssetLibrary.does_asset_exist(path) else None
        if mesh is None:
            I.FBX=str(directory/(row['name']+'.fbx'));I.DEST=p['native_directory']
            override,settings=I.get_fbx_pipeline()
            # The established project importer creates only embedded source colour materials here.
            I.import_fbx(override)
            mesh=U.EditorAssetLibrary.load_asset(path)
            if not isinstance(mesh,U.StaticMesh):raise RuntimeError('Expected imported mesh absent: '+path)
            body=mesh.get_editor_property('body_setup')
            body.set_editor_property('collision_trace_flag',U.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
            body.set_editor_property('double_sided_geometry',True)
            build=sub.get_lod_build_settings(mesh,0)
            for key,value in dict(generate_lightmap_u_vs=False,recompute_normals=False,recompute_tangents=False,use_full_precision_u_vs=True).items():build.set_editor_property(key,value)
            sub.set_lod_build_settings(mesh,0,build)
            for i,slot in enumerate(mesh.get_editor_property('static_materials')):
                name=str(slot.get_editor_property('material_slot_name')).lower()
                matches=[key for key in materials if name.endswith(key)]
                if len(matches)!=1:raise RuntimeError('Unrecognized source material role: '+name)
                mesh.set_material(i,materials[matches[0]])
            U.EditorAssetLibrary.set_metadata_tag(mesh,'SeaplaneVR.IslandId','island_02')
            U.EditorAssetLibrary.set_metadata_tag(mesh,'SeaplaneVR.SourceFbxSha256',row['fbx_sha256'])
            if not U.EditorAssetLibrary.save_loaded_asset(mesh,False):raise RuntimeError('Mesh save failed')
        if U.EditorAssetLibrary.get_metadata_tag(mesh,'SeaplaneVR.SourceFbxSha256')!=row['fbx_sha256']:raise RuntimeError('Existing asset provenance mismatch')
        records.append(verify_mesh(mesh,row,directory))
    preserved,_=preserve_home(p,True)
    write(out/'geometry.json',records)
    return dict(result='IMPORT_PILOT_PASS' if pilot else 'IMPORT_PASS',mesh_count=len(records),geometry=records,preservation=preserved)


def local_world(p,v):
    a=math.radians(p['world_transform']['yaw_deg']);c,s=math.cos(a),math.sin(a);o=p['world_transform']['location_cm']
    return U.Vector(o[0]+100*(c*v[0]-s*v[1]),o[1]+100*(s*v[0]+c*v[1]),o[2]+100*v[2])


def route_queries(world,p):
    result=[]
    def sweep(name,start,end,width,height,length=None):
        half_length=length*50 if length is not None else (500 if 'compact' in p else 400)
        hit=U.SystemLibrary.box_trace_single_by_profile(world,local_world(p,start),local_world(p,end),U.Vector(width*50,half_length,height*50),U.Rotator(pitch=0,yaw=p['world_transform']['yaw_deg'],roll=0),U.Name('PhysicsActor'),True,[],U.DrawDebugTrace.NONE,False)
        record=module('probe_journey_spawn').hit_record(U,hit)
        result.append(dict(name=name,start_local_m=start,end_local_m=end,hit=record))
    route=p['route_local_m']
    sweep('landing_100m_envelope',[*route['landing_lane_start'][:2],3],[*route['landing_lane_end'][:2],3],route['landing_lane_width'],6)
    points=route['taxi_waypoints']
    for i in range(len(points)-1):sweep('taxi_envelope_'+str(i),[*points[i][:2],2],[*points[i+1][:2],2],16,4)
    if 'arch' in p:
        sweep('arch_16m_wide_8m_high_envelope',[0,-90,4],[0,135,4],16,8)
        sweep('arch_return_envelope',[0,135,4],[0,-90,4],16,8)
        sweep('lagoon_60m_turning_space',[0,161,4],[0,161.01,4],60,8,60)
    return result


def check_collision(world,p,out):
    H=module('probe_journey_spawn');t=p['terrain'];controls=[];depths=[];samples=[]
    start=math.radians(-90+t['entrance_half_angle_deg']);span=math.radians(360-2*t['entrance_half_angle_deg'])
    if 'geology' in p:
        directory,_=source(p);expected=json.loads((directory/'native-expectations.json').read_text())
        trace_expected=None
        if 'cliff_revision' in p:
            trace_file=directory/'native-trace-expectations.json'
            if sha(trace_file)!=p['native_trace_expectations_sha256']:raise RuntimeError('Source trace expectations changed')
            trace_expected=json.loads(trace_file.read_text())
            if trace_expected['result']!='SOURCE_FIRST_CONTACTS_PASS' or trace_expected['source_sha256']!=source(p)[1]['source_sha256']:
                raise RuntimeError('Verified first source contacts required')
        for name,row in expected.items():
            if 'Sector' not in name:continue
            if len(row.get('collision_controls',[]))!=6:raise RuntimeError('Six exported geometry contacts required per sector')
            if trace_expected:
                traced=trace_expected['meshes'][name]
                if traced['source_array_sha256']!=row['source_array_sha256'] or len(traced['controls'])!=6:
                    raise RuntimeError('Source trace array/count differs')
            for i,c in enumerate(row['collision_controls']):
                if trace_expected:
                    q=traced['controls'][i]
                    before=[c['point_cm'][j]+20*c['normal'][j] for j in range(3)]
                    after=[c['point_cm'][j]-20*c['normal'][j] for j in range(3)]
                    if math.dist(before,q['start_cm'])>1e-7 or math.dist(after,q['end_cm'])>1e-7:
                        raise RuntimeError('Original source contact segment moved')
                    if not 0<=q['time']<=1 or math.dist(q['point_cm'],[before[j]+q['time']*(after[j]-before[j]) for j in range(3)])>1e-6:
                        raise RuntimeError('Expected contact must lie on original segment')
                    samples.append((name,[v/100 for v in q['point_cm']],c['normal'],.2,[v/100 for v in before],[v/100 for v in after]))
                else:samples.append((name,[v/100 for v in c['point_cm']],c['normal'],.2))
        if 'arch' in p:
            measured=json.loads((directory/'compact-audit.json').read_text())
            audit_result=('CLIFF_SOURCE_AUDIT_PASS' if 'cliff_revision' in p else
                          'SHORE_SOURCE_AUDIT_PASS' if 'shore_revision' in p else 'COMPACT_SOURCE_AUDIT_PASS')
            if measured['result']!=audit_result or measured['source_sha256']!=source(p)[1]['source_sha256'] or len(measured['arch_contacts'])!=9:
                raise RuntimeError('Verified source arch controls required')
            for c in measured['arch_contacts']:
                if c['mesh']!=p['arch']['name']:raise RuntimeError('Actual arch source contact required')
                samples.append((c['mesh']+':'+c['label'],c['point'],c['normal'],.2))
    else:
        G=module(p.get('geometry_module','new_island_geometry'))
        for i in range(t['sectors']):
            angle=start+span*(i+.5)/t['sectors'];a,b=G.profile(p,angle)[3:5]
            samples.append((i,[(a[j]+b[j])/2 for j in range(3)],[-math.cos(angle),-math.sin(angle),0],20))
    for sample in samples:
        name,target,direction,length=sample[:4]
        before=[target[j]+length*direction[j] for j in range(3)];after=[target[j]-length*direction[j] for j in range(3)]
        if len(sample)==6:before,after=sample[4:]
        hit=U.SystemLibrary.line_trace_single_by_profile(world,local_world(p,before),local_world(p,after),U.Name('PhysicsActor'),True,[],U.DrawDebugTrace.NONE,False)
        record=H.hit_record(U,hit);distance=math.dist(record['impact_point_cm'],xyz(local_world(p,target))) if record['blocking_hit'] else None
        controls.append(dict(sector=name,hit=record,source_contact_error_cm=distance))
    for x,y in p.get('depth_control_points_local_m',[[0,y] for y in range(-400,151,25)]):
        hit=U.SystemLibrary.line_trace_single_by_profile(world,local_world(p,[x,y,1]),local_world(p,[x,y,-60]),U.Name('PhysicsActor'),True,[],U.DrawDebugTrace.NONE,False)
        record=H.hit_record(U,hit)
        depths.append(dict(local_xy_m=[x,y],depth_m=-record['impact_point_cm'][2]/100 if record['blocking_hit'] else None,clear_to_m=60 if not record['blocking_hit'] else None))
    routes=route_queries(world,p)
    result=dict(positive_controls=controls,depth_samples=depths,route_sweeps=routes)
    write(out/'collision.json',result)
    if any(not row['hit']['blocking_hit'] or row['source_contact_error_cm']>2 for row in controls):raise RuntimeError('Source/native cliff contact control failed')
    if any(row['depth_m'] is not None and row['depth_m']<p['route_local_m']['depth_required'] for row in depths):raise RuntimeError('Insufficient taxi depth')
    if any(row['hit']['blocking_hit'] for row in routes):raise RuntimeError('Blocked approach or taxi envelope')
    return dict(result='COLLISION_CHECK_PASS',cliff_contacts=len(controls),maximum_contact_error_cm=max(r['source_contact_error_cm'] for r in controls),depth_samples=len(depths),clear_route_sweeps=len(routes),scope='Native static geometry/contact evidence; not played taxi/flight')


def capture_view(p,out,name):
    view=p['review_cameras_local_m'][name]
    position=local_world(p,view['position']);target=local_world(p,view['target']);delta=target-position
    rotation=U.Rotator(pitch=math.degrees(math.atan2(delta.z,math.hypot(delta.x,delta.y))),yaw=math.degrees(math.atan2(delta.y,delta.x)),roll=0)
    U.get_editor_subsystem(U.UnrealEditorSubsystem).set_level_viewport_camera_info(position,rotation)
    U.get_editor_subsystem(U.LevelEditorSubsystem).editor_set_game_view(True)
    path=out/(name+'.png');task=U.AutomationLibrary.take_high_res_screenshot(1280,900,str(path))
    return dict(result='CAPTURE_REQUESTED',image=str(path),camera_cm=xyz(position),rotation_deg=[rotation.pitch,rotation.yaw,rotation.roll],capture_task=str(task),scope='Actual Unreal viewport; wait for file and inspect pixels')


def place(p,out):
    directory,report=source(p);preserve_home(p)
    actors=U.get_editor_subsystem(U.EditorActorSubsystem)
    existing=[a for a in actors.get_all_level_actors() if 'island_02' in [str(t) for t in a.tags]]
    if existing:raise RuntimeError('Destination already placed; inspect saved candidate before changing')
    for row in report['meshes']:
        path=p['native_directory']+'/'+row['name'];mesh=U.EditorAssetLibrary.load_asset(path)
        if not mesh:raise RuntimeError('Import every mesh before placement')
        verify_mesh(mesh,row,directory)
    added=[]
    for row in report['meshes']:
        mesh=U.EditorAssetLibrary.load_asset(p['native_directory']+'/'+row['name'])
        actor=actors.spawn_actor_from_class(U.StaticMeshActor,local_world(p,[0,0,0]),U.Rotator(pitch=0,yaw=p['world_transform']['yaw_deg'],roll=0))
        actor.set_actor_label('Island02_'+row['name']);actor.set_folder_path('Islands/Island02')
        actor.set_editor_property('tags',[U.Name('island_02'),U.Name('island_02:blockout_v1')])
        c=actor.static_mesh_component;c.set_static_mesh(mesh);c.set_collision_profile_name('BlockAll')
        c.set_editor_property('mobility',U.ComponentMobility.STATIC)
        added.append(actor.get_path_name())
    preserved,observed=preserve_home(p)
    (out/'world-after.json.gz').write_bytes(gzip.compress(json.dumps(observed).encode()))
    queries=route_queries(clean_world(False),p);write(out/'route-queries.json',queries)
    return dict(result='PLACED_UNSAVED',added=added,preservation=preserved,route_queries=queries,scope='Blockout placement; inspect actual views and collision before SAVE')


def verify_destination(p):
    directory,report=source(p);expected={r['name']:r for r in report['meshes']};seen=set();records=[]
    for actor in U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors():
        if p.get('actor_tag','island_02:blockout_v1') not in [str(t) for t in actor.tags]:continue
        c=actor.static_mesh_component;mesh=c.static_mesh;name=mesh.get_name()
        if name not in expected or name in seen:raise RuntimeError('Unexpected/duplicate destination mesh')
        if mesh.get_path_name()!=p['native_directory']+'/'+name+'.'+name:raise RuntimeError('Wrong destination source revision')
        seen.add(name)
        if math.dist(xyz(actor.get_actor_location()),p['world_transform']['location_cm'])>.001:raise RuntimeError('Destination location differs')
        rotation=actor.get_actor_rotation()
        if abs(rotation.yaw-p['world_transform']['yaw_deg'])>.0001 or abs(rotation.pitch)+abs(rotation.roll)>.0001:raise RuntimeError('Destination rotation differs')
        if xyz(actor.get_actor_scale3d())!=[1,1,1]:raise RuntimeError('Destination scale differs')
        if str(c.get_collision_profile_name())!='BlockAll' or mesh.get_editor_property('body_setup').get_editor_property('collision_trace_flag')!=U.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE:raise RuntimeError('Destination collision differs')
        records.append(verify_mesh(mesh,expected[name],directory))
    if seen!=set(expected):raise RuntimeError('Incomplete destination')
    return records


def mesh_record(c):
    mesh = c.get_editor_property("static_mesh")
    if mesh is None:
        return None
    centre, extent, radius = U.SystemLibrary.get_component_bounds(c)
    box = mesh.get_bounding_box()
    return dict(path=c.get_path_name(), mesh=mesh.get_path_name(), transform=pose(c.get_world_transform()),
                centre_cm=xyz(centre), extent_cm=xyz(extent), mesh_bounds_cm=[xyz(box.min), xyz(box.max)],
                collision=str(c.get_collision_enabled()), profile=str(c.get_collision_profile_name()),
                materials=[m.get_path_name() if m else None for m in c.get_materials()])


def survey(world, out):
    actors = list(U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors())
    N, O = module("make_navigation_scene"), module("assign_production_cockpit")
    observation = O.observe(U, N)
    (out / "world.json.gz").write_bytes(gzip.compress(json.dumps(observation).encode("utf-8")))
    inventory = packages()
    write(out / "packages.json", inventory)
    records = []
    for actor in actors:
        meshes = [r for c in actor.get_components_by_class(U.StaticMeshComponent) if (r := mesh_record(c))]
        records.append(dict(path=actor.get_path_name(), label=actor.get_actor_label(), cls=actor.get_class().get_path_name(),
                            tags=[str(t) for t in actor.tags], transform=pose(actor.get_actor_transform()), meshes=meshes))
    write(out / "actors.json", records)
    aircraft = [a for a in actors if isinstance(a, U.SeaplaneJourneyAircraft)]
    if len(aircraft) != 1:
        raise RuntimeError("Exactly one existing aircraft required")
    plane = aircraft[0]
    body = plane.get_editor_property("physics_body")
    corners = []
    parts = []
    for component in plane.get_components_by_class(U.StaticMeshComponent):
        record = mesh_record(component)
        if not record:
            continue
        parts.append(record)
        box = component.static_mesh.get_bounding_box()
        for v in itertools.product(*zip(xyz(box.min), xyz(box.max))):
            corners.append(xyz(body.get_world_transform().inverse_transform_location(component.get_world_transform().transform_location(U.Vector(*v)))))
    low = [min(p[i] for p in corners) for i in range(3)]
    high = [max(p[i] for p in corners) for i in range(3)]
    air = dict(actor=plane.get_path_name(), transform=pose(plane.get_actor_transform()), body_transform=pose(body.get_world_transform()),
               all_static_components_bounds_body_cm=[low, high], all_static_components_dimensions_m=[(b-a)/100 for a,b in zip(low,high)],
               data=plane.get_editor_property("data").get_path_name(), components=parts,
               note="All static mesh components, including traversal; exact float draft/flight rollout remain to measure")
    write(out / "aircraft.json", air)
    water = [r for r in records if any(x in r["label"].lower() for x in ("sea", "ocean", "water", "lagoonfloor", "outershelf"))]
    write(out / "water-actors.json", water)
    if packages() != inventory:
        raise RuntimeError("Saved packages changed during read-only survey")
    return dict(result="SURVEY_PASS", actor_count=len(actors), package_count=len(inventory), map=MAP,
                map_sha256=inventory["SeaplaneVR/Maps/L_IslandJourney_V1.umap"], aircraft_dimensions_m=air["all_static_components_dimensions_m"],
                water_labels=[r["label"] for r in water], scope="Read-only geometry/world inventory; no flight or gameplay acceptance")


def main(mode, run_id):
    if mode.startswith('CLOUD_'):
        return module('flythrough_clouds').main(mode[6:], run_id)
    if mode.startswith('ART_'):
        return module('new_island_art_native').main(mode[4:],run_id)
    if mode.startswith('JETTY_'):
        return module('new_island_jetty_native').main(mode[6:],run_id)
    if mode.startswith('FLIGHT_'):
        return module('new_island_flight_review').main(mode[7:],run_id)
    # Gameplay dispatch uses reviewed ordinary movement/input producers in the
    # existing PIE world. It never passes through editor scene mutation helpers.
    if mode.startswith('PLAY_') or mode.startswith('INPUT_'):
        if not re.fullmatch(r'[a-z0-9-]{1,70}',run_id):raise ValueError('Fresh run ID required')
        if getattr(U,'_island02_pilot_active',False) and mode not in ('PLAY_INSPECT','PLAY_INPUT_INFO','INPUT_READ','INPUT_CLEARANCE'):
            raise RuntimeError('Do not overlap ordinary input operations with the active island flight review')
        return module('cosy_journey_play' if mode.startswith('PLAY_') else 'lagoon_flight_review').main(mode.split('_',1)[1],run_id)
    if mode not in ("SURVEY", "IMPORT_PILOT", "IMPORT", "PLACE", "MOVE", "CHECK", "VIEW_AERIAL", "VIEW_ENTRANCE", "VIEW_LAGOON", "SAVE", "AUDIT", "CLOSE") or not re.fullmatch(r"[a-z0-9-]{1,70}", run_id):
        raise ValueError("Declared bounded new-island operation required")
    out = OUT / run_id
    out.mkdir(parents=True, exist_ok=False)
    record = dict(mode=mode, pid=os.getpid(), result="FAIL", script_sha256=sha(Path(__file__)))
    try:
        world = clean_world(mode not in ('SAVE','CHECK','VIEW_AERIAL','VIEW_ENTRANCE','VIEW_LAGOON'))
        if mode == "SURVEY":
            record.update(survey(world, out))
        elif mode == "CLOSE":
            record.update(result="CLEAN_EDITOR_CLOSE_REQUESTED", map=MAP)
        elif mode in ('IMPORT_PILOT','IMPORT'):
            record.update(import_meshes(config(),out,mode=='IMPORT_PILOT'))
        elif mode == 'PLACE':record.update(place(config(),out))
        elif mode == 'MOVE':
            if module('new_island_jetty_native').owned_actors():raise RuntimeError('Moving terrain with a placed jetty needs a new coordinated placement revision')
            p=config();prior=dict(p,world_transform=p['move_from_world_transform'])
            preserve_home(prior,True);verify_destination(prior)
            moved=[]
            for actor in U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors():
                if 'island_02' not in [str(t) for t in actor.tags]:continue
                actor.set_actor_location(U.Vector(*p['world_transform']['location_cm']),False,False)
                actor.set_actor_rotation(U.Rotator(pitch=0,yaw=p['world_transform']['yaw_deg'],roll=0),False)
                moved.append(actor.get_path_name())
            write(out/'geometry.json',verify_destination(p));check_collision(world,p,out)
            preserved,_=preserve_home(p,True)
            record.update(result='MOVED_UNSAVED',moved=moved,preservation=preserved,world_transform=p['world_transform'])
        elif mode == 'CHECK':record.update(check_collision(world,config(),out))
        elif mode.startswith('VIEW_'):record.update(capture_view(config(),out,mode[5:].lower()))
        elif mode in ('SAVE','AUDIT'):
            p=config();preserved,observed=preserve_home(p,True)
            J=module('new_island_jetty_native');jetty=J.verify_optional(world,out)
            if preserved['destination_actors']!=len(source(p)[1]['meshes'])+jetty['actor_count']:raise RuntimeError('Complete declared destination actor set required')
            write(out/'geometry.json',verify_destination(p))
            check_collision(world,p,out)
            if mode=='SAVE' and not U.get_editor_subsystem(U.LevelEditorSubsystem).save_current_level():raise RuntimeError('Map save failed')
            clean_world();write(out/'packages.json',packages())
            (out/'world-after.json.gz').write_bytes(gzip.compress(json.dumps(observed).encode()))
            record.update(result=mode+'_PASS',preservation=preserved,jetty=jetty,map_sha256=sha(ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap'),scope='Saved destination geometry; played flight and source/native fresh audit remain distinct')
        write(out / "result.json", record)
        if mode == "CLOSE":
            U.SystemLibrary.execute_console_command(world, "QUIT_EDITOR")
        return json.dumps(dict(**record, receipt=str(out / "result.json")))
    except Exception:
        record["error"] = traceback.format_exc()
        write(out / "result.json", record)
        raise
