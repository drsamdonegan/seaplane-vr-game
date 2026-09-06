"""Fixed serial Unreal MCP import/readback for the saved84-mesh normals derivative."""
from pathlib import Path
import hashlib,importlib.util,json,os,re,traceback
import unreal as U
ROOT=Path(__file__).resolve().parents[2]
CONTENT=ROOT/'unreal/SeaplaneVR/Content'
DEST='/Game/SeaplaneVR/Island/CanopyNormals_V1'
MAP='/Game/SeaplaneVR/Maps/L_IslandJourney_V1'
BASELINE=ROOT/'docs/audits/2026-09-06-canopy-palette/native/p3-canopy-palette-save-1/world.json'
def sha(p):
    with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def write(p,v):Path(p).write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8')
def require(x,message):
    if not x:raise RuntimeError(message)
def module(n,p):
    s=importlib.util.spec_from_file_location(n,ROOT/p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def files():return {p.relative_to(CONTENT).as_posix():sha(p) for p in CONTENT.rglob('*') if p.is_file() and p.suffix in ('.uasset','.umap','.uexp','.ubulk')}
def dirty():return [p.get_path_name() for p in list(U.EditorLoadingAndSavingUtils.get_dirty_content_packages())+list(U.EditorLoadingAndSavingUtils.get_dirty_map_packages())]
def main(mode,run_id,start=0,count=1):
    require(mode in ('PREFLIGHT','IMPORT','AUDIT'),'Fixed import operation required')
    require(re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]{0,69}',run_id or ''),'Safe fresh run ID required')
    run=ROOT/'gates/mcp'/run_id;require(not run.exists(),'Preserve prior run');run.mkdir(parents=True)
    r={'schema':'canopy-normals-native-v1','result':'FAIL','mode':mode,'run_id':run_id,'pid':os.getpid(),'mutation_started':False,'whole_game_acceptance':False,'meshes':{}}
    try:
        p=read(ROOT/'scripts/game/canopy_normals_profile.json');ex_path=ROOT/p['destination']/'export-verification.json';ex=read(ex_path)
        require(ex['status']=='PASS_SERIALIZED_EXPORTS' and len(ex['rows'])==84,'All84 verified exports required')
        r['exports_sha256']=sha(ex_path)
        sources=['scripts/game/import_canopy_normals.py','scripts/game/canopy_normals_profile.json','scripts/game/import_foliage_pilot.py','scripts/game/import_s21.py',
          'unreal/SeaplaneVR/Content/Python/seaplane_toolset/builders.py',
          'unreal/SeaplaneVR/Source/SeaplaneVRTests/Private/Audit/SeaplaneFoliagePilotAuditLibrary.cpp',
          'unreal/SeaplaneVR/Source/SeaplaneVRTests/Public/Audit/SeaplaneFoliagePilotAuditLibrary.h',
          'unreal/SeaplaneVR/Binaries/Win64/UnrealEditor-SeaplaneVRTests.dll']
        r['sources']={f:sha(ROOT/f) for f in sources}
        I=module('_normal_import','scripts/game/import_foliage_pilot.py');I.SPEC.loader.exec_module(I.common);C=I.common
        N=module('_normal_nav','scripts/game/make_navigation_scene.py');O=module('_normal_world','scripts/game/assign_production_cockpit.py')
        require(Path(U.Paths.convert_relative_path_to_full(U.Paths.project_dir())).resolve()==(ROOT/'unreal/SeaplaneVR').resolve(),'Wrong loaded project')
        editor=U.get_editor_subsystem(U.UnrealEditorSubsystem);world=editor.get_editor_world()
        require(world and world.get_path_name()==MAP+'.L_IslandJourney_V1' and editor.get_game_world() is None and not dirty(),'Clean production editor required')
        before=O.observe(U,N);N.C.equal(before,read(BASELINE),'Exact production baseline')
        r['content_before']=files();require(r['content_before'][MAP[6:]+'.umap']=='f6daa6761ddc67e897869f8a08a45298db6a9fcddcd6839409c822c00218841e','Saved map changed')
        plan=read(ROOT/p['plan']);require(0<=int(start)<21 and 1<=int(count)<=21-int(start),'Bounded21 scope')
        requested=plan['prototypes'][int(start):int(start)+int(count)];r['requested']=[v['prototype'] for v in requested]
        sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem)
        for row in requested:
            name=row['prototype'];target=DEST+'/'+name;package=CONTENT/(target[6:]+'.uasset')
            source=U.load_asset(row['derivative_mesh_proposed']);require(isinstance(source,U.StaticMesh) and source.get_num_lods()==4,'Existing4LOD source missing')
            require(not source.get_editor_property('nanite_settings').get_editor_property('enabled'),'Unexpected Nanite')
            collision=C.collision_facts(source);sizes=list(sub.get_lod_screen_sizes(source))
            slots=[str(v.get_editor_property('imported_material_slot_name')) for v in source.get_editor_property('static_materials')]
            require(len(slots)==len(set(slots)) and set(slots)==set(row['material_mapping']),'Original role identities')
            exports=sorted([v for v in ex['rows'] if v['prototype']==name],key=lambda x:x['lod'])
            for v in exports:require(sha(ROOT/v['fbx'])==v['fbx_sha256'],'Export bytes changed')
            entry={'package':package.relative_to(ROOT).as_posix(),'original_collision':collision,'original_sizes':sizes,'readbacks':[]};r['meshes'][name]=entry
            if mode in ('PREFLIGHT','IMPORT'):require(not U.EditorAssetLibrary.does_asset_exist(target) and not package.exists(),'Retain existing derivative; no overwrite')
            if mode=='PREFLIGHT':continue
            if mode=='IMPORT':
                r['mutation_started']=True;mesh=U.EditorAssetLibrary.duplicate_asset(source.get_path_name(),target)
                require(isinstance(mesh,U.StaticMesh) and mesh.get_path_name()==target+'.'+name,'Wrong duplicate identity')
                data=mesh.get_editor_property('asset_import_data');source_data=source.get_editor_property('asset_import_data')
                require(data is not source_data and data.get_outermost()==mesh.get_outermost(),'Shared import data')
                require(mesh.get_editor_property('body_setup') is not source.get_editor_property('body_setup'),'Shared collision data')
                pipeline,entry['pipeline_writes']=I.new_pipeline();data.set_pipelines([pipeline])
                for v in exports:
                    level=v['lod'];require(sub.import_lod(mesh,level,str(ROOT/v['fbx']))==level,'LOD import failed')
                    require(mesh.get_num_lods()==4,'4LOD count changed')
                    build=sub.get_lod_build_settings(mesh,level)
                    for k,val in {'use_full_precision_u_vs':True,'generate_lightmap_u_vs':False,'recompute_normals':False,'recompute_tangents':False}.items():build.set_editor_property(k,val)
                    sub.set_lod_build_settings(mesh,level,build)
                actual_slots=[str(v.get_editor_property('imported_material_slot_name')) for v in mesh.get_editor_property('static_materials')]
                require(actual_slots==slots,'Import changed material role order')
                for index,role in enumerate(slots):mesh.set_material(index,U.load_asset(row['material_mapping'][role]))
                require(sub.set_lod_screen_sizes(mesh,sizes),'Could not preserve screen sizes')
                for key in ('negative_bounds_extension','positive_bounds_extension'):mesh.set_editor_property(key,source.get_editor_property(key))
                U.EditorAssetLibrary.set_metadata_tag(mesh,'SeaplaneVR.CanopyNormals',ex['author_sha256'])
            else:mesh=U.load_asset(target)
            require(isinstance(mesh,U.StaticMesh) and mesh.get_num_lods()==4,'Saved derivative incomplete')
            require(C.collision_facts(mesh)==collision,'Collision representation changed')
            require(list(sub.get_lod_screen_sizes(mesh))==sizes,'LOD screen sizes changed')
            for level in range(4):
                facts=json.loads(U.SeaplaneFoliagePilotAuditLibrary.export_foliage_pilot_mesh_readback(mesh,level,run_id))
                require(facts.get('ok') and facts['source_triangles']==facts['render_triangles']==exports[level]['triangles'],'Native source/render triangle readback failed: '+str(facts))
                require(not facts['recompute_normals'] and not facts['recompute_tangents'] and not facts['generate_lightmap_uvs'] and facts['full_precision_uvs'],'Native build flags changed')
                for k in ('file','material_file'):facts[k+'_sha256']=sha(facts[k])
                require([s['imported_slot_name'] for s in facts['material_slots']]==slots,'Native role order differs')
                require(all(s['material']==row['material_mapping'][s['imported_slot_name']] for s in facts['material_slots']),'Native default materials differ')
                require(all(abs(facts['extended_bounds_cm'][side][axis]-row['all_lod_union_bounds_unreal_cm'][side][axis])<.02 for side in range(2) for axis in range(3)),'Native full-LOD bounds differ')
                entry['readbacks'].append(facts)
            if mode=='IMPORT':require(U.EditorAssetLibrary.save_loaded_asset(mesh,False),'Explicit derivative save failed')
            entry['package_sha256']=sha(package)
        N.C.equal(O.observe(U,N),before,'Full scene unchanged by standalone import')
        r['content_after']=files();allowed={DEST[6:]+'/'+name+'.uasset' for name in r['requested']} if mode=='IMPORT' else set()
        require({f:h for f,h in r['content_before'].items() if f not in allowed}=={f:h for f,h in r['content_after'].items() if f not in allowed},'Unrelated Content changed')
        require(set(r['content_after'])-set(r['content_before'])==allowed,'Unexpected new saved asset inventory')
        require(not dirty(),'Unexpected dirty packages')
        require(all(sha(ROOT/f)==h for f,h in r['sources'].items()),'Source changed during native call')
        r['result']=mode+'_VERIFIED'
    except Exception as e:r.update(error=str(e),traceback=traceback.format_exc())
    write(run/'result.json',r);require(r['result']!='FAIL',r.get('error','Import failed')+'; '+str(run/'result.json'))
    return json.dumps({'result':r['result'],'meshes':len(r['meshes']),'receipt':str(run/'result.json')})
