"""Serial native collision integration for the already reviewed source8 wall."""
import math
import unreal as U
from pathlib import Path
import importlib.util
ROOT=Path(__file__).resolve().parents[2]
spec=importlib.util.spec_from_file_location('_collision_structure_binding',ROOT/'scripts/game/cliff_structure_native.py')
B=importlib.util.module_from_spec(spec);spec.loader.exec_module(B)
A,S,N,O,F=B.A,B.S,B.N,B.O,B.F
SOURCE=ROOT/'artifacts/environment/cliff-structure-v8/collision'


def geometry(mesh,out):
    d=mesh.get_static_mesh_description(0);rows=[]
    for i in range(d.get_triangle_count()):
        tid=U.TriangleID(id_value=i);S.require(d.is_triangle_valid(tid),'Dense native collision triangles')
        rows.append([[v.x,v.y,v.z] for v in [d.get_vertex_position(d.get_vertex_instance_vertex(c)) for c in d.get_triangle_vertex_instances(tid)]])
    F.world_file(out/'collision-source.json.gz',dict(triangles=rows));rows=[]
    dynamic=U.new_object(U.DynamicMesh)
    dynamic,status=U.GeometryScript_AssetUtils.copy_mesh_from_static_mesh_v2(mesh,dynamic,U.GeometryScriptCopyMeshFromAssetOptions(),U.GeometryScriptMeshReadLOD(lod_type=U.GeometryScriptLODType.RENDER_DATA,lod_index=0),False)
    S.require(status==U.GeometryScriptOutcomePins.SUCCESS,'Collision render readback')
    for i in range(dynamic.get_triangle_count()):
        valid,a,b,c=U.GeometryScript_MeshQueries.get_triangle_positions(dynamic,i);S.require(valid,'Complete collision triangles');rows.append([[v.x,v.y,v.z] for v in [a,b,c]])
    F.world_file(out/'collision-render.json.gz',dict(triangles=rows))


def operation(mode,p,r,out,baseline):
    sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem);colliders=B.colliders()
    I=B.module('_structure_collision_import','import_navigation_runtime.py')
    if mode=='COLLISION_INSPECT':
        S.require(p['stage']=='RESTORED' and not p.get('collision_imported'),'Read original collision before integration')
        r['colliders']={i:dict(actor=c.get_owner().get_actor_label(),mesh=c.static_mesh.get_path_name(),facts=I.common.collision_facts(c.static_mesh),sections=c.static_mesh.get_num_sections(0),double_sided=bool(c.static_mesh.get_editor_property('body_setup').get_editor_property('double_sided_geometry'))) for i,c in colliders.items()}
        p['collision_inspected']=r['colliders']
    elif mode=='COLLISION_IMPORT':
        S.require(p['stage']=='RESTORED' and p.get('collision_inspected') and not p.get('collision_imported'),'Inspected unbound collision import')
        manifest=S.read(SOURCE/'manifest.json');file=SOURCE/'COLV_CliffStructure_02.fbx';S.require(S.sha(file)==manifest['fbx_sha256'],'Frozen collision source')
        S.require(S.read(SOURCE/'whole-patch-check.json')['all_centres_within_previous_plus_15cm'] and manifest['core']['max_m']<=manifest['core_limit_m'],'Source collision checks')
        for name in B.COLLIDERS.values():S.require(not U.EditorAssetLibrary.does_asset_exist(B.DEST+'/'+name),'New owned collision destination')
        options,_=I.pipeline(file);I.common.enable_interchange_fbx()
        task=U.AssetImportTask();task.filename=str(file);task.destination_path=B.DEST;task.destination_name=B.COLLIDERS[193];task.automated=True;task.save=False;task.replace_existing=False;task.options=options
        U.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task]);U.InterchangeManager.get_interchange_manager_scripted().wait_until_all_tasks_done(False)
        S.require(len(task.imported_object_paths)==1,'One physical collider')
        query=U.EditorAssetLibrary.duplicate_asset(B.PATH,B.DEST+'/'+B.COLLIDERS[159]);S.require(query is not None,'Exact reviewed geometry duplicated for traversal queries')
        for i,c in colliders.items():
            mesh=U.load_asset(B.DEST+'/'+B.COLLIDERS[i]);mesh.set_editor_property('static_materials',c.static_mesh.get_editor_property('static_materials'))
            body=mesh.get_editor_property('body_setup');body.set_editor_property('collision_trace_flag',U.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
            body.set_editor_property('double_sided_geometry',c.static_mesh.get_editor_property('body_setup').get_editor_property('double_sided_geometry'))
            for section in range(mesh.get_num_sections(0)):sub.set_lod_material_slot(mesh,0,0,section);sub.enable_section_collision(mesh,True,0,section)
            settings=sub.get_lod_build_settings(mesh,0);settings.generate_lightmap_u_vs=False;settings.recompute_normals=False;settings.recompute_tangents=False;sub.set_lod_build_settings(mesh,0,settings)
            S.require(U.EditorAssetLibrary.save_loaded_asset(mesh,False),'Save owned collision mesh')
            S.require(mesh.get_num_triangles(0)==(315783 if i==159 else manifest['triangles']),'Exact collider triangle count')
        p.update(collision_imported=True,restored_packages=A.packages())
    elif mode=='COLLISION_READ':
        S.require(p.get('collision_imported') and not p.get('collision_bound'),'Read unbound physical geometry')
        geometry(U.load_asset(B.DEST+'/'+B.COLLIDERS[193]),out)
        # Duplicate query mesh retains the reviewed geometry; read it independently too.
        query=out/'query';query.mkdir();geometry(U.load_asset(B.DEST+'/'+B.COLLIDERS[159]),query)
    elif mode=='COLLISION_BIND':
        S.require(p['stage']=='PREVIEW' and p.get('collision_transport_verified') and not p.get('collision_bound'),'Verified collider transport and reviewed shape')
        for i,c in colliders.items():c.modify();S.require(c.set_static_mesh(U.load_asset(B.DEST+'/'+B.COLLIDERS[i])),'Bind matching collision')
        p['collision_bound']=True
    elif mode=='COLLISION_CHECK':
        S.require(p.get('collision_bound'),'Bound collision required')
        for i,c in colliders.items():
            facts=I.common.collision_facts(c.static_mesh);S.require('USE_COMPLEX_AS_SIMPLE' in facts['complexity'].upper() and facts['simple_count']==0,'Collision representation')
            S.require(all(sub.is_section_collision_enabled(c.static_mesh,0,s) for s in range(c.static_mesh.get_num_sections(0))),'Every collider section enabled')
        Q=B.module('_structure_collision_query','probe_journey_spawn.py');world=N.world(U);allactors=list(U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors());r['positive_controls']=[]
        # These rays isolate each changed collider and exercise its actual native response.
        for i,c in colliders.items():
            ignored=[a for a in allactors if a!=c.get_owner()]
            for angle in [55,65,75,82]:
                for z in [4,12,24]:
                    a=math.radians(angle);start=U.Vector(0,-10000,z*100);end=start+U.Vector(math.cos(a)*20000,-math.sin(a)*20000,0)
                    profile='Pawn' if i==159 else 'PhysicsActor'
                    value=Q.hit_record(U,U.SystemLibrary.line_trace_single_by_profile(world,start,end,U.Name(profile),False,ignored,U.DrawDebugTrace.NONE,False))
                    S.require(value['blocking_hit'],'Changed cliff collision positive missed')
                    r['positive_controls'].append(dict(collider=i,angle=angle,z_m=z,hit=value))
        r['routes']=[];ignored=[a for a in allactors if a not in [c.get_owner() for c in colliders.values()]]
        for name,start,end,size,profile in [('beach-pier',[7965,-19000,210],[8500,-16200,210],[35,35,90],'Pawn'),('departure',[0,-13274.336,1000],[0,76725.665,1000],[1750,250,1000],'PhysicsActor')]:
            value=Q.hit_record(U,U.SystemLibrary.box_trace_single_by_profile(world,U.Vector(*start),U.Vector(*end),U.Vector(*size),U.Rotator(),U.Name(profile),False,ignored,U.DrawDebugTrace.NONE,False))
            S.require(not value['blocking_hit'],'Changed collider obstructs '+name);r['routes'].append(dict(name=name,hit=value))
        p['collision_verified']=True;r['collision_acceptance']='Native positive rays and isolated affected-collider corridor sweeps; not a played or headset journey.'
