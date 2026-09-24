"""Serial native inspection/import/readback for UV-only shore-rock derivatives."""
from pathlib import Path
import json,gzip,importlib.util,os,re
import unreal as U
ROOT=Path(__file__).resolve().parents[2]
BASE=ROOT/'gates/mcp/lighting-sector-scene-fresh-close-1'
SOURCE=ROOT/'artifacts/environment/shore-rock-lightmaps-v3'
DEST='/Game/SeaplaneVR/Environment/ShoreRockLightmaps_V1'
def module(name,file):
    s=importlib.util.spec_from_file_location(name,ROOT/'scripts/game'/file);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def main(mode,run_id):
    global SOURCE
    W=module('_shore_lm_world','water_discontinuity.py');A,S,N,O,F=W.A,W.S,W.N,W.O,W.F
    S.require(mode in ['INSPECT','IMPORT','DISCARD_CLOSE'] or re.fullmatch(r'READ_(ORIGINAL|CANDIDATE)_[0-7]',mode),'Fixed UV-only native operation')
    S.require(re.fullmatch('[a-z0-9-]{1,70}',run_id),'Safe receipt name');out=ROOT/'gates/mcp'/run_id;S.require(not out.exists(),'Retain evidence');out.mkdir(parents=True)
    profile=S.read(ROOT/'scripts/game/shore_rock_lightmaps.json');base=ROOT/profile.get('native_baseline',str(BASE.relative_to(ROOT)))
    world_file=base/'world-after.json.gz';expected=json.loads(gzip.decompress(world_file.read_bytes())) if world_file.exists() else S.read(base/'world-after.json')
    pins=S.read(base/'packages.json') if (base/'packages.json').exists() else S.read(base/'result.json')['packages'];S.require(A.packages()==pins,'Exact saved environment baseline');S.compare_world(O.observe(U,N),expected,N.C)
    names=list(profile['assets']);paths=[DEST+'/'+n for n in names];SOURCE=ROOT/profile['candidate_directory'];exports=SOURCE/profile.get('candidate_export_directory','export')
    S.require(set(O.dirty_package_names(U))<=set(paths),'Only owned lightmap derivatives may be dirty')
    C=module('_shore_lm_facts','cliff_lightmap_native.py');L=module('_shore_lm_lods','cliff_lightmap_lods_native.py');sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem)
    originals=[U.load_asset('/Game/SeaplaneVR/Environment/ShoreRocks_V1/'+n) for n in names]
    # UE5.8 Python exposes only editor-visible BodySetup properties. Mirrored
    # cook flags and BuildScale3D are private import/build implementation data;
    # preserve source/build settings and verify actual component traces instead.
    body_properties=['double_sided_geometry','never_needs_cooked_collision_data','phys_material','default_instance','collision_trace_flag']
    def body_facts(m):
        body=m.get_editor_property('body_setup');r={}
        for prop in body_properties:
            v=body.get_editor_property(prop)
            if isinstance(v,(bool,int,float,str)) or v is None:r[prop]=v
            elif isinstance(v,U.Vector):r[prop]=[v.x,v.y,v.z]
            elif isinstance(v,U.Object):r[prop]=v.get_path_name()
            elif hasattr(v,'export_text'):r[prop]=v.export_text()
            else:r[prop]=str(v)
        return r
    def facts(m):
        r=C.facts(m);r.update(render_vertices=[m.get_num_vertices(i) for i in range(4)],screens=list(sub.get_lod_screen_sizes(m)),section_collision=[sub.is_section_collision_enabled(m,i,0) for i in range(4)],simple_collision_count=sub.get_simple_collision_count(m),convex_collision_count=sub.get_convex_collision_count(m),body=body_facts(m),lod_for_collision=m.get_editor_property('lod_for_collision'),nanite=m.get_editor_property('nanite_settings').get_editor_property('enabled'),material=m.get_material(0).get_path_name(),negative_bounds=[m.get_editor_property('negative_bounds_extension').x,m.get_editor_property('negative_bounds_extension').y,m.get_editor_property('negative_bounds_extension').z],positive_bounds=[m.get_editor_property('positive_bounds_extension').x,m.get_editor_property('positive_bounds_extension').y,m.get_editor_property('positive_bounds_extension').z]);return r
    r=dict(mode=mode,pid=os.getpid(),originals={n:facts(m) for n,m in zip(names,originals)},assets=list(U.EditorAssetLibrary.list_assets(DEST,True,False)),bake_attempted=False)
    if mode=='INSPECT':
        S.require(not r['assets'] and not O.dirty_package_names(U),'Clean empty destination inspection')
        r['line_trace_component_doc']=U.PrimitiveComponent.line_trace_component.__doc__
    if mode=='IMPORT':
        S.require(not r['assets'] and not O.dirty_package_names(U),'Import into inspected empty destination')
        inspected=S.read(ROOT/profile.get('native_inspection','gates/mcp/shore-rock-lm-inspect-2')/'result.json');N.C.equal(r['originals'],inspected['originals'],'Exact original mesh settings')
        proof=S.read(SOURCE/'fbx-verification.json');S.require(proof['status']=='PASS' and len(proof['lods'])==8,'Every original FBX payload preserved')
        I=module('_shore_lm_import','import_navigation_runtime.py');I.common.enable_interchange_fbx()
        for name,original in zip(names,originals):
            for lod in range(4):
                key=name+('_LOD'+str(lod) if lod else '');row=next(x for x in proof['lods'] if x['name']==key);S.require(S.sha(exports/(key+'.fbx'))==row['fbx_sha256'],'Pinned verified export')
            file=exports/(name+'.fbx');override,settings=I.pipeline(file);task=U.AssetImportTask();task.filename=str(file);task.destination_path=DEST;task.automated=True;task.save=False;task.replace_existing=False;task.options=override
            U.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task]);U.InterchangeManager.get_interchange_manager_scripted().wait_until_all_tasks_done(False);S.require(len(task.imported_object_paths)==1,'One imported base mesh');mesh=U.load_asset(task.imported_object_paths[0]);S.require(mesh.get_name()==name,'Original mesh name')
            for lod in range(1,4):S.require(sub.import_lod(mesh,lod,str(exports/(name+'_LOD'+str(lod)+'.fbx')))==lod,'Original authored LOD import')
            mesh.set_editor_property('static_materials',original.get_editor_property('static_materials'))
            for lod in range(4):
                build=sub.get_lod_build_settings(original,lod);build.generate_lightmap_u_vs=False;sub.set_lod_build_settings(mesh,lod,build)
                S.require(mesh.get_num_sections(lod)==original.get_num_sections(lod)==1,'Preserve single material section');sub.set_lod_material_slot(mesh,sub.get_lod_material_slot(original,lod,0),lod,0);sub.enable_section_collision(mesh,sub.is_section_collision_enabled(original,lod,0),lod,0)
            S.require(sub.set_lod_screen_sizes(mesh,list(sub.get_lod_screen_sizes(original))),'Preserve exact LOD thresholds')
            for prop in ['negative_bounds_extension','positive_bounds_extension']:mesh.set_editor_property(prop,original.get_editor_property(prop))
            for prop in body_properties:mesh.get_editor_property('body_setup').set_editor_property(prop,original.get_editor_property('body_setup').get_editor_property(prop))
            mesh.set_editor_property('lod_for_collision',original.get_editor_property('lod_for_collision'))
            mesh.set_editor_property('light_map_coordinate_index',1);mesh.set_editor_property('light_map_resolution',profile['provisional_base_resolution'])
            S.require(sub.get_simple_collision_count(mesh)==sub.get_simple_collision_count(original)==0 and sub.get_convex_collision_count(mesh)==sub.get_convex_collision_count(original)==0,'Exact complex-only collision policy')
            N.C.equal(body_facts(mesh),body_facts(original),'Preserve body setup settings and physical material')
            S.require(not mesh.get_editor_property('nanite_settings').get_editor_property('enabled'),'Preserve non-Nanite renderer')
        r['imported']={n:facts(U.load_asset(p)) for n,p in zip(names,paths)}
    if mode.startswith('READ_'):
        _,kind,index=mode.split('_');index=int(index);asset,lod=divmod(index,4);mesh=originals[asset] if kind=='ORIGINAL' else U.load_asset(paths[asset]);S.require(mesh is not None,'Expected mesh')
        r.update(name=names[asset],lod=lod,readback=L.read_lod(mesh,lod,out,S,F,1 if kind=='ORIGINAL' else (3 if profile.get('guard_channel')==2 else 2)))
    if mode=='DISCARD_CLOSE':
        S.require(set(r['assets'])=={p+'.'+p.split('/')[-1] for p in paths},'Only two owned unsaved imports')
        for p in paths:S.require(U.EditorAssetLibrary.delete_asset(p),'Discard rejected unbound mesh')
        S.require(not O.dirty_package_names(U),'Clean original scene after discard')
    S.require(A.packages()==pins,'No save allowed before native verification');S.compare_world(O.observe(U,N),expected,N.C);r.update(result='SHORE_ROCK_LIGHTMAP_'+mode+'_PASS',dirty=O.dirty_package_names(U));F.write(out/'result.json',r)
    if mode=='DISCARD_CLOSE':U.SystemLibrary.execute_console_command(N.world(U),'QUIT_EDITOR')
    return json.dumps({k:v for k,v in r.items() if k not in ['originals','imported']})
