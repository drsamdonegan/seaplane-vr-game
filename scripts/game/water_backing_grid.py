"""Fixed Unreal MCP geometry control3; inspect before mutation, save only explicitly."""
from pathlib import Path
from collections import Counter
import importlib.util
import json
import math
import os
import re
import traceback
import unreal as U

ROOT=Path(__file__).resolve().parents[2]
MAP='/Game/SeaplaneVR/Maps/L_IslandJourney_V1'
ORIGINAL='/Engine/BasicShapes/Plane.Plane'
PREFLIGHT='p3-water-grid-preflight-2'
IMPORTED='p3-water-grid-import-1'
BEGIN='p3-water-grid-begin-1'
APPLIED='p3-water-grid-apply-1'
SAVED='p3-water-grid-save-1'


def module(name,relative):
    spec=importlib.util.spec_from_file_location(name,ROOT/relative)
    value=importlib.util.module_from_spec(spec);spec.loader.exec_module(value);return value


def read(path): return json.loads(Path(path).read_text(encoding='utf-8-sig'))
def write(path,value): Path(path).write_text(json.dumps(value,indent=2)+'\n',encoding='utf-8')
def receipt(name): return read(ROOT/'gates/mcp'/name/'result.json')


def geometry(mesh):
    description=mesh.get_static_mesh_description(0)
    if description is None: raise RuntimeError('Native imported mesh description unavailable')
    vertices=[];uvs=[];triangles=[]
    for i in range(description.get_triangle_count()):
        triangle=U.TriangleID()
        triangle.import_text('(IDValue=%d)' % i)
        if triangle.get_editor_property('id_value')!=i: raise RuntimeError('Native triangle ID construction failed')
        if not description.is_triangle_valid(triangle): raise RuntimeError('Sparse triangle IDs unsupported')
        corners=description.get_triangle_vertex_instances(triangle)
        if len(corners)!=3: raise RuntimeError('Incomplete native triangle')
        for corner in corners:
            v=description.get_vertex_position(description.get_vertex_instance_vertex(corner))
            uv=description.get_vertex_instance_uv(corner,0)
            triangles.append(len(vertices));vertices.append([v.x,v.y,v.z]);uvs.append([uv.x,uv.y])
    return {'vertices':vertices,'triangles':triangles,'uvs':uvs,
            'scope':'Native imported MeshDescription corners; actual render-buffer normals/UVs unverified'}


def verify_geometry(data,expected,p,require):
    """Compare native imported corners/triangles with the Blender export's lattice."""
    vertices=data['vertices'];n=p['subdivisions'];side=100*p['side_metres']
    require(all(math.isfinite(x) for key in ('vertices','uvs') for row in data[key] for x in row),'Nonfinite native geometry')
    require(len(data['triangles'])==6*n*n and len(vertices)==len(data['uvs']),'Native array counts differ')
    require(len(expected['vertices_unreal_cm'])==(n+1)**2,'Incomplete source lattice')
    def lattice(v):
        x=(v[0]/side+.5)*n;y=(v[1]/side+.5)*n
        i,j=round(x),round(y)
        require(0<=i<=n and 0<=j<=n and abs(v[2])<=p['geometry_tolerance_cm']
                and max(abs(x-i),abs(y-j))*side/n<=p['geometry_tolerance_cm'],'Position off source lattice')
        return j*(n+1)+i
    source={lattice(v):(v,uv) for v,uv in zip(expected['vertices_unreal_cm'],expected['uvs_unreal'])}
    require(len(source)==(n+1)**2,'Source lattice duplicate/omission')
    ids=[];max_position=0;max_uv=0
    for v,uv in zip(vertices,data['uvs']):
        identity=lattice(v);ids.append(identity);sv,suv=source[identity]
        max_position=max(max_position,max(abs(a-b) for a,b in zip(v,sv)))
        max_uv=max(max_uv,max(abs(a-b) for a,b in zip(uv,suv)))
    require(set(ids)==set(source),'Native vertex positions omit source lattice points')
    require(max_position<=p['geometry_tolerance_cm'] and max_uv<=p['uv_tolerance'],'Native position/UV mismatch')
    actual=Counter()
    for offset in range(0,len(data['triangles']),3):
        indexes=data['triangles'][offset:offset+3]
        require(all(0<=i<len(vertices) for i in indexes),'Invalid native index')
        actual[tuple(sorted(ids[i] for i in indexes))]+=1
    source_ids=[lattice(v) for v in expected['vertices_unreal_cm']]
    wanted=Counter(tuple(sorted(source_ids[i] for i in tri)) for tri in expected['triangles'])
    require(actual==wanted and all(v==1 for v in actual.values()),'Native triangle topology differs/duplicates')
    return {'native_vertices':len(vertices),'unique_lattice_vertices':len(source),'triangles':sum(actual.values()),
            'max_position_error_cm':max_position,'max_uv_error':max_uv,'exact_imported_triangle_position_uv_correspondence':True,
            'actual_render_buffer_normal_uv_correspondence':'UNVERIFIED'}


def main(mode,run_id):
    A=module('_grid_assets','scripts/game/instruments/unreal_assets.py')
    N=module('_grid_nav','scripts/game/make_navigation_scene.py')
    O=module('_grid_observer','scripts/game/assign_production_cockpit.py')
    I=module('_grid_import','scripts/game/import_cockpit_close.py')
    p=read(ROOT/'scripts/game/water_backing_grid.json')
    A.require(mode in ('PREFLIGHT','IMPORT','BEGIN','APPLY','RESTORE','SAVE','AUDIT','FINISH'),'Unsupported fixed mode')
    A.require(re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]{0,79}',run_id or ''),'Fresh safe run required')
    run=ROOT/'gates/mcp'/run_id;A.require(not run.exists(),'Retain earlier evidence');run.mkdir(parents=True)
    report={'schema':'water-backing-grid-control3-v1','mode':mode,'run_id':run_id,'pid':os.getpid(),
            'result':'FAIL','mutation_started':False,'whole_game_acceptance':False}
    try:
        A.require(Path(U.Paths.convert_relative_path_to_full(U.Paths.project_dir())).resolve()==(ROOT/'unreal/SeaplaneVR').resolve(),'Wrong project')
        editor=U.get_editor_subsystem(U.LevelEditorSubsystem)
        A.require(not editor.is_in_play_in_editor(),'Stop PIE first')
        world=N.world(U);A.require(world.get_outermost().get_path_name()==MAP,'Exact production world required')
        A.require(not I.dirty() or mode in ('RESTORE','SAVE','FINISH'),'Clean editor required')
        A.require(set(I.dirty())<={MAP},'Unrelated dirty content')
        map_rel=str(Path(MAP[6:]+'.umap'));mesh_package=p['destination']+'/'+p['name'];mesh_path=mesh_package+'.'+p['name']
        mesh_rel=str(Path(mesh_package[6:]+'.uasset'))
        paths=[Path(__file__),ROOT/'scripts/game/water_backing_grid.json',ROOT/'scripts/game/author_water_backing.py',
               ROOT/'scripts/game/import_cockpit_close.py',ROOT/'scripts/game/import_s21.py',ROOT/'scripts/game/assign_production_cockpit.py',
               ROOT/'scripts/game/make_navigation_scene.py',ROOT/'scripts/game/navigation_scene_contract.py',
               ROOT/'scripts/game/instruments/unreal_assets.py',ROOT/'unreal/SeaplaneVR/Content/Python/seaplane_toolset/builders.py']
        report['sources']={f.relative_to(ROOT).as_posix():A.sha(f) for f in paths}
        protected=A.files();report['content_before']=protected
        owners=[a for a in U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors() if a.get_actor_label()=='GEN_DeepOcean']
        A.require(len(owners)==1,'Unique observed backing required')
        actor=owners[0];components=actor.get_components_by_class(U.StaticMeshComponent)
        A.require(len(components)==1,'One backing component required');component=components[0]
        A.require(component.get_num_materials()==1 and component.get_material(0).get_path_name()==p['material'],'Original single backing material required')
        A.require(component.get_collision_enabled()==U.CollisionEnabled.NO_COLLISION and not component.is_simulating_physics(),'Render-only backing required')
        original=U.load_asset(ORIGINAL)
        report.update(component=component.get_path_name(),actor=actor.get_path_name(),mesh_before=component.static_mesh.get_path_name(),
                      game_view_before=bool(editor.editor_get_game_view()),dirty_before=I.dirty())
        before=O.observe(U,N);write(run/'before.json',before)
        if mode=='PREFLIGHT':
            A.require(run_id==PREFLIGHT and protected[map_rel]==p['production_map_sha256'] and report['mesh_before']==ORIGINAL,'Original preflight required')
            A.require(callable(getattr(original,'get_static_mesh_description',None)),'Native mesh-description reader missing')
            report['original_geometry']=geometry(original)
            report['original_bounds']=I.common.mesh_bounds(original)
            report['native_reader_doc']=original.get_static_mesh_description.__doc__
            report['original_triangles']=original.get_num_triangles(0)
            A.require(original.get_num_sections(0)==1,'Original plane section count differs')
            A.require(not U.EditorAssetLibrary.does_asset_exist(mesh_package) and not (A.CONTENT/mesh_rel).exists(),'New destination required')
        else:
            preflight=receipt(PREFLIGHT);A.require(preflight['result']=='PREFLIGHT_VERIFIED','Successful native preflight required')
            source=ROOT/p['source_directory'];manifest=read(source/'manifest.json')
            A.require(manifest['result']=='BLENDER_EXPORTED' and manifest['profile_sha256']==A.sha(ROOT/'scripts/game/water_backing_grid.json'),'Current Blender export required')
            for file,digest in manifest['files'].items(): A.require(A.sha(ROOT/file)==digest,'Blender source changed '+file)
            report['export_manifest_sha256']=A.sha(source/'manifest.json')
            if mode=='IMPORT':
                A.require(run_id==IMPORTED and protected[map_rel]==p['production_map_sha256'],'Pinned import required')
                A.require(component.static_mesh==original and not U.EditorAssetLibrary.does_asset_exist(mesh_package),'New asset/original scene required')
                override,settings=I.pipeline(source/(p['name']+'.fbx'));report['pipeline_settings']=settings
                task=I.task_for(source/(p['name']+'.fbx'),override);task.set_editor_property('destination_path',p['destination'])
                report['mutation_started']=True
                U.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
                U.InterchangeManager.get_interchange_manager_scripted().wait_until_all_tasks_done(False)
                objects=list(task.get_objects());A.require(len(objects)==1 and objects[0].get_path_name()==mesh_path,'Exactly one named import required')
                mesh=objects[0];mesh.set_material(0,U.load_asset(p['material']))
                U.get_editor_subsystem(U.StaticMeshEditorSubsystem).enable_section_collision(mesh,False,0,0)
            else: mesh=U.load_asset(mesh_path)
            A.require(isinstance(mesh,U.StaticMesh) and mesh.get_num_lods()==1 and mesh.get_num_sections(0)==1,'One native mesh/LOD/section required')
            A.require(mesh.get_num_triangles(0)==2*p['subdivisions']**2 and mesh.get_num_tex_coords(0)==1,'Native triangle/UV channel counts differ')
            A.require(not mesh.get_editor_property('nanite_settings').get_editor_property('enabled'),'Unexpected Nanite')
            report['collision']=I.common.collision_facts(mesh)
            A.require(report['collision']['simple_count']==0 and not U.get_editor_subsystem(U.StaticMeshEditorSubsystem).is_section_collision_enabled(mesh,0,0),'Unexpected visual mesh collision')
            A.require(len(I.common.material_slots(mesh))==1 and mesh.get_material(0).get_path_name()==p['material'],'Single original role material required')
            native=geometry(mesh);write(run/'native-geometry.json',native)
            report['geometry']=verify_geometry(native,read(source/'expected.json'),p,A.require)
            N.C.equal(I.common.mesh_bounds(mesh),preflight['original_bounds'],'Native original footprint/depth')
            if mode=='IMPORT': A.require(U.EditorAssetLibrary.save_loaded_asset(mesh,False),'Explicit grid asset save failed')
            if mode in ('BEGIN','APPLY','RESTORE','SAVE','AUDIT','FINISH'):
                imported=receipt(IMPORTED)
                A.require(imported['result']=='IMPORT_VERIFIED' and A.sha(A.CONTENT/mesh_rel)==imported['content_after'][mesh_rel],'Saved imported grid changed')
            if mode=='BEGIN':
                A.require(run_id==BEGIN and report['mesh_before']==ORIGINAL and protected[map_rel]==p['production_map_sha256'],'Clean original scene required')
                A.require(imported['pid']!=os.getpid(),'Fresh process required after asset import')
                N.C.equal(before,read(ROOT/'gates/mcp'/PREFLIGHT/'before.json'),'Full original world after grid import')
                editor.editor_set_game_view(True)
            elif mode in ('APPLY','RESTORE','SAVE','FINISH'):
                base=receipt(BEGIN)
                if mode=='FINISH' and base['pid']!=os.getpid():
                    base=receipt('p3-water-grid-audit-1')
                    A.require(base['result']=='AUDIT_VERIFIED','Successful current fresh audit required')
                else: A.require(base['result']=='BEGIN_VERIFIED','Successful scene baseline required')
                A.require(base['pid']==os.getpid(),'Same active scene-control editor required')
                A.require(base['sources']==report['sources'],'Sources changed during scene control')
                initial=read(ROOT/'gates/mcp'/BEGIN/'before.json')
                if mode=='APPLY':
                    A.require(run_id==APPLIED and report['mesh_before']==ORIGINAL,'Pinned original mesh swap required')
                    N.C.equal(before,initial,'Complete original world before mesh swap')
                    report['mutation_started']=True;A.require(component.set_static_mesh(mesh),'Native backing mesh assignment failed')
                elif mode=='RESTORE':
                    A.require(report['mesh_before']==mesh_path,'Candidate must be active before restore')
                    report['mutation_started']=True;A.require(component.set_static_mesh(original),'Original mesh restore failed')
                elif mode=='SAVE':
                    A.require(run_id==SAVED and report['mesh_before']==mesh_path,'Pinned active candidate required')
                    applied=receipt(APPLIED);A.require(applied['result']=='APPLY_VERIFIED' and applied['pid']==os.getpid(),'Successful current apply required')
                    N.C.equal(before,read(ROOT/'gates/mcp'/APPLIED/'after.json'),'Candidate unchanged before explicit save')
                    report['mutation_started']=True;A.require(U.EditorLoadingAndSavingUtils.save_map(world,MAP),'Explicit production map save failed')
                elif mode=='FINISH': editor.editor_set_game_view(base['game_view_before'])
            elif mode=='AUDIT':
                saved=receipt(SAVED);A.require(saved['result']=='SAVE_VERIFIED' and saved['pid']!=os.getpid(),'Fresh process required after map save')
                A.require(protected==saved['content_after'],'Saved Content differs from successful save')
                N.C.equal(before,read(ROOT/'gates/mcp'/SAVED/'after.json'),'Complete fresh saved world')
                A.require(report['mesh_before']==mesh_path,'Fresh saved grid assignment missing')
                editor.editor_set_game_view(True)
        after=O.observe(U,N);write(run/'after.json',after)
        comparison=read(run/'after.json')
        if mode in ('APPLY','RESTORE'):
            comparison['actors'][actor.get_path_name()]['components'][component.get_path_name()]['mesh']=before['actors'][actor.get_path_name()]['components'][component.get_path_name()]['mesh']
        N.C.equal(comparison,before,'Full world outside single permitted mesh swap')
        if mode=='RESTORE': N.C.equal(after,read(ROOT/'gates/mcp'/BEGIN/'before.json'),'Exact restored baseline')
        current=A.files();allowed={mesh_rel} if mode=='IMPORT' else ({map_rel} if mode=='SAVE' else set())
        A.require({f:h for f,h in protected.items() if f not in allowed}=={f:h for f,h in current.items() if f not in allowed},'Unexpected saved Content change')
        A.require(all(A.sha(ROOT/f)==h for f,h in report['sources'].items()),'Source changed during operation')
        A.require(not I.dirty() or (mode in ('APPLY','RESTORE','FINISH') and set(I.dirty())<={MAP}),'Unexpected dirty packages after operation')
        if mode in ('BEGIN','APPLY','AUDIT'): A.require(editor.editor_get_game_view(),'Native Game View required')
        report.update(result=mode+'_VERIFIED',content_after=current,mesh_after=component.static_mesh.get_path_name(),
                      game_view_after=bool(editor.editor_get_game_view()),dirty_after=I.dirty())
    except Exception as error: report.update(error=str(error),traceback=traceback.format_exc())
    write(run/'result.json',report)
    A.require(report['result']!='FAIL',report.get('error','Grid operation failed')+'; '+str(run/'result.json'))
    return json.dumps({k:v for k,v in report.items() if k not in ('content_before','content_after','sources','original_geometry')})
