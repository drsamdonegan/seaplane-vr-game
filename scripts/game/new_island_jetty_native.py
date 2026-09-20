"""Bounded serial MCP source import and anchored floating-jetty verification."""
from pathlib import Path
import importlib.util
import json
import math
import os
import re
import time
import traceback
import unreal as U

ROOT=Path(__file__).resolve().parents[2]
spec=importlib.util.spec_from_file_location('_jetty_native_helpers',ROOT/'scripts/game/new_island_native.py')
N=importlib.util.module_from_spec(spec);spec.loader.exec_module(N)
OUT=Path('D:/SeaplaneVR-Authoring/new-island/jetty-native')
TAG='island_02:jetty_v1'


def config():return json.loads((ROOT/'scripts/game/new_island_jetty.json').read_text())


def source(p):
    directory=ROOT/p['source_directory'];r=json.loads((directory/'manifest.json').read_text())
    if r['result']!='JETTY_SOURCE_PASS' or N.sha(Path(r['source']))!=r['source_sha256']:raise RuntimeError('Saved jetty source differs')
    authored=directory/'authoring-config.json'
    if N.sha(authored)!=r['config_sha256']:raise RuntimeError('Jetty source configuration differs')
    old=json.loads(authored.read_text())
    if any(p[k]!=old[k] for k in old if k not in ('stage','status_note')):raise RuntimeError('Author a new source revision for changed jetty geometry/settings')
    for row in r['meshes']:
        if N.sha(directory/(row['name']+'.fbx'))!=row['fbx_sha256']:raise RuntimeError('Jetty FBX differs')
    return directory,r


def owned_actors(world=None):
    actors=U.GameplayStatics.get_all_actors_of_class(world,U.SeaplaneFloatingJetty) if world else U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors()
    return [a for a in actors if TAG in [str(t) for t in a.tags]]


def inspect(world,p):
    assets=U.EditorAssetLibrary.list_assets(p['native_directory'],True,False) if U.EditorAssetLibrary.does_directory_exist(p['native_directory']) else []
    parent=U.EditorAssetLibrary.load_asset(p['materials']['wood']['reuse_parent'])
    if parent is None:raise RuntimeError('Reviewed existing dock-wood parent absent')
    return dict(assets=list(assets),actors=[dict(path=a.get_path_name(),cls=a.get_class().get_path_name(),pose=N.pose(a.get_actor_transform()),components=[N.mesh_record(c) for c in a.get_components_by_class(U.StaticMeshComponent)]) for a in owned_actors()],wood_parent=parent.get_path_name(),native_class=U.SeaplaneFloatingJetty.static_class().get_path_name(),dirty_packages=[x.get_path_name() for x in U.EditorLoadingAndSavingUtils.get_dirty_content_packages()])


def materials(p):
    E=U.MaterialEditingLibrary;A=U.AssetToolsHelpers.get_asset_tools();result={}
    for key,s in p['materials'].items():
        name=('MI_' if key=='wood' else 'M_')+'Island02Jetty_'+key;path=p['native_directory']+'/'+name
        if U.EditorAssetLibrary.does_asset_exist(path):
            material=U.EditorAssetLibrary.load_asset(path)
            if key=='wood':
                if material.get_editor_property('parent').get_path_name()!=s['reuse_parent']+'.'+s['reuse_parent'].split('/')[-1] or E.get_material_instance_scalar_parameter_value(material,'DeckGrainAlongX')!=1:raise RuntimeError('Existing wood instance differs')
                if not U.EditorAssetLibrary.save_loaded_asset(material,True):raise RuntimeError('Existing wood instance save failed')
        elif key=='wood':
            parent=U.EditorAssetLibrary.load_asset(s['reuse_parent'])
            if parent is None:raise RuntimeError('Existing wood parent absent')
            material=A.create_asset(name,p['native_directory'],U.MaterialInstanceConstant,U.MaterialInstanceConstantFactoryNew())
            E.set_material_instance_parent(material,parent)
            # UE5.8's setter returns false even after writing; read back the value.
            E.set_material_instance_scalar_parameter_value(material,'DeckGrainAlongX',1)
            if E.get_material_instance_scalar_parameter_value(material,'DeckGrainAlongX')!=1:raise RuntimeError('Wood grain parameter unavailable')
            E.update_material_instance(material)
            if not U.EditorAssetLibrary.save_loaded_asset(material,False):raise RuntimeError('Wood instance save failed')
        else:
            material=A.create_asset(name,p['native_directory'],U.Material,U.MaterialFactoryNew())
            colour=E.create_material_expression(material,U.MaterialExpressionConstant3Vector,-250,0)
            colour.set_editor_property('constant',U.LinearColor(*s['base_colour'],1));E.connect_material_property(colour,'',U.MaterialProperty.MP_BASE_COLOR)
            for y,param,prop in [(140,'roughness',U.MaterialProperty.MP_ROUGHNESS),(240,'metallic',U.MaterialProperty.MP_METALLIC)]:
                expr=E.create_material_expression(material,U.MaterialExpressionConstant,-250,y);expr.set_editor_property('r',s[param]);E.connect_material_property(expr,'',prop)
            E.recompile_material(material)
            if not U.EditorAssetLibrary.save_loaded_asset(material,False):raise RuntimeError('Material save failed')
        result[key]=material
    return result


def import_assets(p,out):
    directory,manifest=source(p);N.preserve_home(N.config(),True);mats=materials(p)
    I=N.module('import_s21');S=U.get_editor_subsystem(U.StaticMeshEditorSubsystem);records=[]
    for row in manifest['meshes']:
        path=p['native_directory']+'/'+row['name']
        mesh=U.EditorAssetLibrary.load_asset(path) if U.EditorAssetLibrary.does_asset_exist(path) else None
        if mesh is None:
            I.FBX=str(directory/(row['name']+'.fbx'));I.DEST=p['native_directory']
            override,_=I.get_fbx_pipeline();I.import_fbx(override)
            mesh=U.EditorAssetLibrary.load_asset(path)
            if not isinstance(mesh,U.StaticMesh):raise RuntimeError('Jetty import absent')
            body=mesh.get_editor_property('body_setup');body.set_editor_property('collision_trace_flag',U.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE);body.set_editor_property('double_sided_geometry',True)
            build=S.get_lod_build_settings(mesh,0)
            for key,value in dict(generate_lightmap_u_vs=False,recompute_normals=False,recompute_tangents=False,use_full_precision_u_vs=True).items():build.set_editor_property(key,value)
            S.set_lod_build_settings(mesh,0,build)
            for i,slot in enumerate(mesh.get_editor_property('static_materials')):
                role=str(slot.get_editor_property('material_slot_name')).removeprefix('Island02Jetty_')
                if role not in mats:raise RuntimeError('Unknown jetty material slot: '+role)
                mesh.set_material(i,mats[role])
            U.EditorAssetLibrary.set_metadata_tag(mesh,'SeaplaneVR.SourceFbxSha256',row['fbx_sha256'])
            U.EditorAssetLibrary.set_metadata_tag(mesh,'SeaplaneVR.IslandId','island_02')
            if not U.EditorAssetLibrary.save_loaded_asset(mesh,False):raise RuntimeError('Jetty mesh save failed')
        if U.EditorAssetLibrary.get_metadata_tag(mesh,'SeaplaneVR.SourceFbxSha256')!=row['fbx_sha256']:raise RuntimeError('Jetty native provenance differs')
        records.append(N.verify_mesh(mesh,row,directory))
    preserved,_=N.preserve_home(N.config(),True);N.write(out/'geometry.json',records)
    return dict(result='JETTY_IMPORT_PASS',geometry=records,preservation=preserved)


def properties(p):
    link=p['shore_link'];m=p['motion']
    return dict(shore_hinge_local_cm=U.Vector(*[100*x for x in link['hinge_relative_m']]),deck_contact_local_cm=U.Vector(*[100*x for x in link['float_contact_relative_m']]),shore_link_length_cm=100*link['length_m'],bob_amplitude_cm=m['bob_amplitude_cm'],bob_period_seconds=m['bob_period_s'],roll_amplitude_degrees=m['roll_amplitude_deg'],roll_period_seconds=m['roll_period_s'],max_surface_tilt_degrees=m['max_surface_tilt_deg'])


def place(p,out):
    if owned_actors():raise RuntimeError('Jetty already exists; inspect before a new placement revision')
    directory,r=source(p);N.verify_destination(N.config());N.preserve_home(N.config(),True)
    for row in r['meshes']:N.verify_mesh(U.EditorAssetLibrary.load_asset(p['native_directory']+'/'+row['name']),row,directory)
    layout=N.config();a=U.get_editor_subsystem(U.EditorActorSubsystem).spawn_actor_from_class(U.SeaplaneFloatingJetty,N.local_world(layout,p['anchor_island_local_m']),U.Rotator(pitch=0,yaw=layout['world_transform']['yaw_deg'],roll=0))
    a.set_actor_label('Island02_BarrelJetty');a.set_folder_path('Islands/Island02/Jetty')
    a.set_editor_property('tags',[U.Name('island_02'),U.Name(TAG)])
    for name,value in properties(p).items():a.set_editor_property(name,value)
    for prop,name in [('floating_deck','SM_Island02_FloatingJetty'),('shore_link','SM_Island02_ShoreLink')]:
        c=a.get_editor_property(prop);c.set_static_mesh(U.EditorAssetLibrary.load_asset(p['native_directory']+'/'+name))
        c.set_collision_profile_name('BlockAll');c.set_editor_property('mobility',U.ComponentMobility.MOVABLE)
    if not a.refresh_editor_pose():raise RuntimeError('Jetty authored pose rejected')
    return dict(result='JETTY_PLACED_UNSAVED',actor=a.get_path_name(),verification=verify(U.get_editor_subsystem(U.UnrealEditorSubsystem).get_editor_world(),p,out))


def top_points(mesh):
    if '/JettyShape_V2Trial/' in mesh.get_path_name():
        # Rickety boards have real tilted top faces; sample their actual surface,
        # retaining the existing 0.25 cm native contact tolerance.
        data=U.ProceduralMeshLibrary.get_section_from_static_mesh(mesh,0,0)
        points=[]
        for i in range(0,len(data[1]),3):
            ids=data[1][i:i+3];abc=[data[0][j] for j in ids]
            if min(data[2][j].z for j in ids)<.95:continue
            z=sum(v.z for v in abc)/3
            if (mesh.get_name().endswith('FloatingJetty') and not 40<z<51) or (mesh.get_name().endswith('ShoreLink') and not -4<z<4):continue
            points.append(U.Vector(*[sum(getattr(v,k) for v in abc)/3 for k in ('x','y','z')]))
        points.sort(key=lambda v:(v.y,v.x))
        if len(points)<32:raise RuntimeError('Rickety board top-face controls absent')
        return [points[i*(len(points)-1)//31] for i in range(32)]
    data=U.ProceduralMeshLibrary.get_section_from_static_mesh(mesh,0,0);vs,indices=data[0],data[1];points=[]
    for i in range(0,len(indices),3):
        abc=[vs[indices[i+j]] for j in range(3)]
        if max(v.z for v in abc)-min(v.z for v in abc)>.01:continue
        z=abc[0].z
        if (mesh.get_name().endswith('FloatingJetty') and not 44<z<46) or (mesh.get_name().endswith('ShoreLink') and abs(z)>.01):continue
        points.append(U.Vector(*[sum(getattr(v,k) for v in abc)/3 for k in ('x','y','z')]))
    if len(points)<8:raise RuntimeError('Deck source top-face controls absent')
    return [points[i*(len(points)-1)//7] for i in range(8)]


def contacts(world,a):
    H=N.module('probe_journey_spawn');records=[]
    for prop in ('floating_deck','shore_link'):
        c=a.get_editor_property(prop);t=c.get_world_transform()
        for v in top_points(c.static_mesh):
            target=t.transform_location(v)
            h=H.hit_record(U,U.SystemLibrary.line_trace_single_by_profile(world,target+U.Vector(0,0,20),target-U.Vector(0,0,20),U.Name('PhysicsActor'),False,[],U.DrawDebugTrace.NONE,False))
            if h.get('component')!=c.get_path_name():raise RuntimeError('Jetty contact hit a different component')
            error=math.dist(h['impact_point_cm'],N.xyz(target)) if h['blocking_hit'] else None
            records.append(dict(component=prop,expected_cm=N.xyz(target),hit=h,error_cm=error))
    if any(r['error_cm'] is None or r['error_cm']>.25 for r in records):raise RuntimeError('Visible jetty deck / collision contact differs: '+json.dumps(records))
    return records


def pose_record(a,p):
    d=a.get_editor_property('floating_deck').get_world_transform();s=a.get_editor_property('shore_link').get_world_transform();anchor=a.get_actor_transform()
    hinge=anchor.transform_location(U.Vector(*[x*100 for x in p['shore_link']['hinge_relative_m']]))
    end=s.transform_location(U.Vector(0,-p['shore_link']['length_m']*100,0));contact=d.transform_location(U.Vector(*[x*100 for x in p['shore_link']['float_contact_relative_m']]))
    if math.dist(N.xyz(hinge),N.xyz(s.translation))>.05 or math.dist(N.xyz(end),N.xyz(contact))>.05:raise RuntimeError('Shore link endpoints separated')
    if math.dist(N.xyz(anchor.translation)[:2],N.xyz(d.translation)[:2])>.001:raise RuntimeError('Floating anchor drifted')
    return dict(anchor=N.pose(anchor),deck=N.pose(d),shore_link=N.pose(s),contact_cm=N.xyz(contact),hinge_cm=N.xyz(hinge),endpoint_error_cm=math.dist(N.xyz(end),N.xyz(contact)),water_valid=a.get_editor_property('water_sample_valid'),water_height_cm=a.get_editor_property('last_water_height_cm'))


def verify(world,p,out):
    actors=owned_actors()
    if len(actors)!=1 or not isinstance(actors[0],U.SeaplaneFloatingJetty):raise RuntimeError('One declared native jetty actor required')
    a=actors[0];directory,r=source(p);geometry=[]
    if math.dist(N.xyz(a.get_actor_location()),N.xyz(N.local_world(N.config(),p['anchor_island_local_m'])))>.001:raise RuntimeError('Jetty anchor placement differs')
    rot=a.get_actor_rotation()
    if abs(rot.yaw-N.config()['world_transform']['yaw_deg'])>.001 or abs(rot.pitch)+abs(rot.roll)>.001 or N.xyz(a.get_actor_scale3d())!=[1,1,1]:raise RuntimeError('Jetty rotation/scale differs')
    for key,expected in properties(p).items():
        actual=a.get_editor_property(key)
        if isinstance(expected,U.Vector):
            if math.dist(N.xyz(actual),N.xyz(expected))>.001:raise RuntimeError('Jetty property differs: '+key)
        elif abs(actual-expected)>.00001:raise RuntimeError('Jetty property differs: '+key)
    for prop,row in zip(('floating_deck','shore_link'),r['meshes']):
        c=a.get_editor_property(prop);mesh=c.static_mesh
        if mesh is None or mesh.get_name()!=row['name']:raise RuntimeError('Jetty component mesh differs')
        if c.get_editor_property('mobility')!=U.ComponentMobility.MOVABLE or c.is_simulating_physics() or str(c.get_collision_profile_name())!='BlockAll':raise RuntimeError('Jetty motion/collision mode differs')
        if mesh.get_editor_property('body_setup').get_editor_property('collision_trace_flag')!=U.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE:raise RuntimeError('Jetty collision source differs')
        geometry.append(N.verify_mesh(mesh,row,directory))
    position=pose_record(a,p);control=contacts(world,a)
    H=N.module('probe_journey_spawn');ground=[]
    anchor=a.get_actor_transform()
    for label,v in [('shore_hinge',p['shore_link']['hinge_relative_m']),('north_barrel',[p['barrels']['pair_x_m'],p['deck']['length_m']/2-p['barrels']['row_end_margin_m'],0])]:
        q=anchor.transform_location(U.Vector(*[x*100 for x in v]));h=H.hit_record(U,U.SystemLibrary.line_trace_single_by_profile(world,q+U.Vector(0,0,300),q-U.Vector(0,0,3000),U.Name('PhysicsActor'),True,[a],U.DrawDebugTrace.NONE,False))
        if not h['blocking_hit']:raise RuntimeError('Jetty shore/depth ground control absent')
        ground.append(dict(label=label,location_cm=N.xyz(q),ground=h))
    hinge_gap=position['hinge_cm'][2]-ground[0]['ground']['impact_point_cm'][2]
    drum_bottom=anchor.translation.z+100*(p['barrels']['centre_z_m']-p['barrels']['band_radius_m'])
    bottom_clearance=drum_bottom-ground[1]['ground']['impact_point_cm'][2]
    if not 0<=hinge_gap<=20 or bottom_clearance<20:raise RuntimeError('Unsupported shore hinge or grounded drums')
    result=dict(actor_count=1,actor=a.get_path_name(),geometry=geometry,pose=position,contact_count=len(control),max_contact_error_cm=max(x['error_cm'] for x in control),hinge_above_ground_cm=hinge_gap,north_barrel_bottom_clearance_cm=bottom_clearance)
    N.write(out/'jetty-verification.json',dict(**result,contacts=control,ground=ground));return result


def verify_optional(world,out):
    return verify(world,config(),out) if owned_actors() else dict(actor_count=0)


def aircraft_geometry(out):
    world=U.get_editor_subsystem(U.UnrealEditorSubsystem).get_game_world()
    if world is None or 'UEDPIE_0_L_IslandJourney_V1' not in world.get_path_name():raise RuntimeError('Production PIE required')
    planes=U.GameplayStatics.get_all_actors_of_class(world,U.SeaplaneJourneyAircraft)
    if len(planes)!=1:raise RuntimeError('Unique real aircraft required')
    a=planes[0];body=a.get_editor_property('physics_body');mesh=body.get_collision_mesh()
    if mesh is None:raise RuntimeError('Aircraft native compound collision absent')
    hulls=[]
    for i,e in enumerate(mesh.get_editor_property('body_setup').get_editor_property('agg_geom').get_editor_property('convex_elems')):
        # Convex UPROPERTY fields are protected to Python; the supported struct
        # serializer exposes the complete native value for read-only inspection.
        hulls.append(dict(index=i,native_export=e.export_text()))
    components=[N.mesh_record(c) for c in a.get_components_by_class(U.StaticMeshComponent) if c.static_mesh]
    r=dict(result='AIRCRAFT_GEOMETRY_READ',body_transform=N.pose(body.get_world_transform()),collision_mesh=mesh.get_path_name(),hulls=hulls,components=components)
    N.write(out/'aircraft-geometry.json',r)
    return dict(result=r['result'],hull_count=len(hulls),component_count=len(components),receipt=str(out/'aircraft-geometry.json'))


def berth_sampler(world,p):
    """Native traces plus conservative bounds on the true nearest float/fender gap.

    A separating plane gives a lower bound on every possible surface distance.
    Two traced surface points give an upper bound on the nearest distance. When
    both bounds lie inside50..200cm, the real nearest distance must lie there too.
    Full component/hull box traces conservatively establish all-part clearance.
    """
    planes=U.GameplayStatics.get_all_actors_of_class(world,U.SeaplaneJourneyAircraft);jetties=owned_actors(world)
    if len(planes)!=1 or len(jetties)!=1:raise RuntimeError('Unique real aircraft and jetty required')
    a,j=planes[0],jetties[0];body=a.get_editor_property('physics_body');mesh=body.get_collision_mesh();deck=j.get_editor_property('floating_deck')
    hulls=[];floats=[]
    for e in mesh.get_editor_property('body_setup').get_editor_property('agg_geom').get_editor_property('convex_elems'):
        value=e.export_text();prefix=value.split(',IndexData=')[0]
        if 'Transform=(Rotation=(X=0.000000,Y=0.000000,Z=0.000000,W=1.000000),Translation=(X=0.000000,Y=0.000000,Z=0.000000),Scale3D=(X=1.000000,Y=1.000000,Z=1.000000))' not in value:raise RuntimeError('Aircraft convex transform contract differs')
        vertices=[list(map(float,v)) for v in re.findall(r'\(X=([-0-9.]+),Y=([-0-9.]+),Z=([-0-9.]+)\)',prefix)]
        if len(vertices)<4:raise RuntimeError('Native convex vertices unavailable')
        low=[min(v[k] for v in vertices) for k in range(3)];high=[max(v[k] for v in vertices) for k in range(3)]
        hulls.append((low,high))
        if high[2]<-80 and (high[1]<-80 or low[1]>80):floats.extend(vertices)
    if len(hulls)!=38 or len(floats)!=400:raise RuntimeError('Inspect changed aircraft compound before berth review')
    rubber=[]
    for i,slot in enumerate(deck.static_mesh.get_editor_property('static_materials')):
        if str(slot.get_editor_property('material_slot_name'))=='Island02Jetty_rubber':rubber.extend(U.ProceduralMeshLibrary.get_section_from_static_mesh(deck.static_mesh,0,i)[0])
    if not rubber:raise RuntimeError('Native fender source absent')
    min_fender=min(v.x for v in rubber);max_fender=max(v.x for v in rubber)
    H=N.module('probe_journey_spawn');ignored=[a,a.get_editor_property('gangway')]
    def trace(start,end,ignore):return H.hit_record(U,U.SystemLibrary.line_trace_single_by_profile(world,start,end,U.Name('PhysicsActor'),False,ignore,U.DrawDebugTrace.NONE,False))
    def sample():
        bt=body.get_world_transform();dt=deck.get_world_transform();centre=dt.inverse_transform_location(bt.translation);side=1 if centre.x>=0 else -1
        actual=[dt.inverse_transform_location(bt.transform_location(U.Vector(*v))) for v in floats]
        lower=min(v.x for v in actual)-max_fender if side>0 else min_fender-max(v.x for v in actual)
        ray_gaps=[]
        for row in range(p['fenders']['rows']):
            # Same authored fender row distribution; native section extrema and
            # successful component-specific traces validate the actual geometry.
            margin=p['deck']['width_m']/2
            y=(-p['deck']['length_m']/2+margin+row*(p['deck']['length_m']-2*margin)/(p['fenders']['rows']-1))*100
            for z in (-10,5,20):
                mid=dt.transform_location(U.Vector(side*210,y,z))
                jet=trace(mid,dt.transform_location(U.Vector(0,y,z)),ignored)
                plane=trace(mid,dt.transform_location(U.Vector(side*900,y,z)),[j])
                if jet.get('component')==deck.get_path_name() and plane.get('actor')==a.get_path_name():
                    if side*dt.inverse_transform_location(U.Vector(*jet['impact_point_cm'])).x<p['fenders']['x_m']*100:continue
                    ray_gaps.append(dict(gap_cm=math.dist(jet['impact_point_cm'],plane['impact_point_cm']),jetty_cm=jet['impact_point_cm'],float_cm=plane['impact_point_cm'],plane_component=plane['component']))
        parts=[]
        def box_control(name,t,low,high):
            local=U.Vector(*[(l+h)/2 for l,h in zip(low,high)]);q=t.transform_location(local);extent=U.Vector(*[(h-l)*abs(s)/2 for l,h,s in zip(low,high,N.xyz(t.scale3d))])
            hit=H.hit_record(U,U.SystemLibrary.box_trace_single_by_profile(world,q+U.Vector(0,0,.01),q,extent,t.rotation.rotator(),U.Name('PhysicsActor'),False,ignored,U.DrawDebugTrace.NONE,False))
            parts.append(dict(part=name,blocked=hit['blocking_hit'],hit_actor=hit.get('actor'),hit_component=hit.get('component')))
        for i,(low,high) in enumerate(hulls):box_control('native_convex_'+str(i),bt,low,high)
        for c in a.get_components_by_class(U.StaticMeshComponent):
            if c.static_mesh and c.static_mesh!=mesh:
                b=c.static_mesh.get_bounding_box();box_control(c.get_name(),c.get_world_transform(),N.xyz(b.min),N.xyz(b.max))
        gangway=a.get_editor_property('gangway')
        for c in gangway.get_components_by_class(U.StaticMeshComponent):
            if c.static_mesh:
                b=c.static_mesh.get_bounding_box();box_control('gangway_'+c.get_name(),c.get_world_transform(),N.xyz(b.min),N.xyz(b.max))
        velocity=body.get_physics_linear_velocity();tel=a.get_editor_property('flight_model').get_telemetry()
        return dict(body=N.pose(bt),jetty=N.pose(dt),aircraft_in_jetty_cm=N.xyz(centre),nearest_gap_lower_bound_cm=lower,nearest_gap_upper_bound_cm=min((v['gap_cm'] for v in ray_gaps),default=None),surface_ray_pairs=ray_gaps,all_part_box_queries=len(parts),blocked_parts=[x for x in parts if x['blocked']],ground_speed_mps=math.hypot(velocity.x,velocity.y)/100,engine_rpm=tel.get_editor_property('engine_rpm'),wet_probes=tel.get_editor_property('wet_probes'),saw_non_finite=tel.get_editor_property('saw_non_finite'))
    return sample


def berth_watch(p,out,read_only=False):
    world=U.get_editor_subsystem(U.UnrealEditorSubsystem).get_game_world()
    if not world or 'UEDPIE_0_L_IslandJourney_V1' not in world.get_path_name():raise RuntimeError('Production PIE required')
    sample=berth_sampler(world,p)
    if read_only:
        r=dict(result='BERTH_READ',sample=sample());N.write(out/'result.json',r);return dict(result=r['result'],receipt=str(out/'result.json'))
    if getattr(U,'_island02_berth_watch',False):raise RuntimeError('Berth observation already active')
    r=dict(result='RUNNING',samples=[],scope='Actual PIE geometry and speed evidence. Does not establish manual or headset use.');s=dict(start=U.GameplayStatics.get_time_seconds(world),last=-1,wall=time.perf_counter(),handle=None)
    def finish(error=None):
        U.unregister_slate_post_tick_callback(s['handle']);U._island02_berth_watch=False
        if not error and len(r['samples'])<35:error='Insufficient near-berth samples'
        r.update(result='BERTH_GEOMETRY_FAIL' if error else 'BERTH_GEOMETRY_PASS',error=error);N.write(out/'result.json',r)
    def tick(unused):
        try:
            if not U.get_editor_subsystem(U.LevelEditorSubsystem).is_in_play_in_editor():finish('PIE ended');return
            elapsed=U.GameplayStatics.get_time_seconds(world)-s['start']
            if time.perf_counter()-s['wall']>60:finish('Berth observation deadline');return
            if elapsed-s['last']<.25:return
            s['last']=elapsed;v=sample();r['samples'].append(dict(seconds=elapsed,**v))
            if v['saw_non_finite'] or v['wet_probes']==0 or v['ground_speed_mps']>.5 or v['engine_rpm']>=5 or v['nearest_gap_lower_bound_cm']<50 or v['nearest_gap_upper_bound_cm'] is None or v['nearest_gap_upper_bound_cm']>200 or v['blocked_parts']:finish('Near-berth geometry/speed envelope not maintained');return
            if elapsed>=10.5:finish()
        except Exception:finish(traceback.format_exc())
    U._island02_berth_watch=True;s['handle']=U.register_slate_post_tick_callback(tick);N.write(out/'result.json',r)
    return dict(result='BERTH_WATCH_RUNNING',receipt=str(out/'result.json'))


def watch(p,out):
    level=U.get_editor_subsystem(U.LevelEditorSubsystem)
    if not level.is_in_play_in_editor():raise RuntimeError('Existing owned PIE required')
    world=U.get_editor_subsystem(U.UnrealEditorSubsystem).get_game_world()
    if 'UEDPIE_0_L_IslandJourney_V1' not in world.get_path_name() or U.GameplayStatics.is_game_paused(world):raise RuntimeError('Unpaused production PIE required')
    actors=owned_actors(world)
    if len(actors)!=1:raise RuntimeError('One runtime jetty required')
    if getattr(U,'_island02_jetty_watch',False):raise RuntimeError('Jetty observation already running')
    a=actors[0];samples=[];s=dict(start=U.GameplayStatics.get_time_seconds(world),last=-1,wall=time.perf_counter(),handle=None)
    r=dict(result='RUNNING',pid=os.getpid(),samples=samples,scope='Read-only actual PIE jetty transforms and collision traces; no player or aircraft changes')
    def finish(error=None):
        U.unregister_slate_post_tick_callback(s['handle']);U._island02_jetty_watch=False
        heights=[x['pose']['deck']['location_cm'][2] for x in samples]
        if not error and (len(samples)<30 or max(heights)-min(heights)<4):error='Insufficient actual runtime motion samples'
        r.update(result='JETTY_MOTION_FAIL' if error else 'JETTY_MOTION_PASS',error=error,elapsed_s=U.GameplayStatics.get_time_seconds(world)-s['start'],height_range_cm=max(heights)-min(heights) if heights else None)
        N.write(out/'result.json',r)
    def tick(unused):
        try:
            if not level.is_in_play_in_editor():finish('PIE ended during observation');return
            elapsed=U.GameplayStatics.get_time_seconds(world)-s['start']
            if time.perf_counter()-s['wall']>75:finish('Observation wall deadline');return
            if elapsed-s['last']<.2:return
            s['last']=elapsed;pose=pose_record(a,p)
            if not pose['water_valid'] or abs(pose['deck']['location_cm'][2]-pose['water_height_cm'])>p['motion']['bob_amplitude_cm']+.01:raise RuntimeError('Runtime water height/motion invalid')
            hits=contacts(world,a);samples.append(dict(seconds=elapsed,pose=pose,max_contact_error_cm=max(x['error_cm'] for x in hits)))
            if elapsed>=13:finish()
        except Exception:finish(traceback.format_exc())
    U._island02_jetty_watch=True;s['handle']=U.register_slate_post_tick_callback(tick);N.write(out/'result.json',r)
    return dict(result='JETTY_MOTION_RUNNING',receipt=str(out/'result.json'))


def main(mode,run_id):
    if mode not in ('INSPECT','IMPORT','PLACE','CHECK','WATCH','AIRCRAFT_GEOMETRY','BERTH_READ','BERTH_WATCH','VIEW_OVERVIEW','VIEW_BARRELS','VIEW_SHORE') or not re.fullmatch(r'[a-z0-9-]{1,70}',run_id):raise ValueError('Declared jetty operation required')
    out=OUT/run_id;out.mkdir(parents=True,exist_ok=False);p=config();r=dict(mode=mode,pid=os.getpid(),result='FAIL',script_sha256=N.sha(Path(__file__)))
    (out/'operation.py').write_bytes(Path(__file__).read_bytes())
    provenance={}
    for path in [ROOT/'scripts/game/new_island.json',ROOT/'scripts/game/new_island_jetty.json',ROOT/'unreal/SeaplaneVR/Binaries/Win64/UnrealEditor-SeaplaneVR.dll',ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap']:
        provenance[str(path.relative_to(ROOT))]=N.sha(path)
    N.write(out/'provenance.json',provenance)
    try:
        if mode=='WATCH':return json.dumps(watch(p,out))
        if mode=='AIRCRAFT_GEOMETRY':return json.dumps(aircraft_geometry(out))
        if mode in ('BERTH_READ','BERTH_WATCH'):return json.dumps(berth_watch(p,out,mode=='BERTH_READ'))
        world=N.clean_world(mode=='PLACE');r['before']=inspect(world,p)
        if mode=='IMPORT':
            dirty=list(U.EditorLoadingAndSavingUtils.get_dirty_content_packages())+list(U.EditorLoadingAndSavingUtils.get_dirty_map_packages())
            allowed=p['native_directory']+'/MI_Island02Jetty_wood'
            if any(x.get_path_name()!=allowed for x in dirty):raise RuntimeError('Unrelated unsaved state before import')
        if mode=='INSPECT':r.update(result='JETTY_INSPECTED',source=source(p)[1])
        elif mode=='IMPORT':r.update(import_assets(p,out))
        elif mode=='PLACE':r.update(place(p,out))
        elif mode=='CHECK':r.update(result='JETTY_CHECK_PASS',verification=verify(world,p,out))
        else:
            camera={'VIEW_OVERVIEW':([18,187,14],[0,216,0]),'VIEW_BARRELS':([4,208,1.2],[0,210,.2]),'VIEW_SHORE':([7,240,4],[0,229,.5])}[mode]
            layout=N.config();layout['review_cameras_local_m']={'jetty':dict(position=camera[0],target=camera[1])};r.update(N.capture_view(layout,out,'jetty'))
        N.write(out/'result.json',r);return json.dumps(dict(**r,receipt=str(out/'result.json')))
    except Exception:
        r['error']=traceback.format_exc();N.write(out/'result.json',r);raise
