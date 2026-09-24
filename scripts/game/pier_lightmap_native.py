"""Scoped pier lightmap preparation, invoked serially through Unreal MCP."""
from pathlib import Path
import json, os, re
import copy
import unreal as U
from importlib.util import spec_from_file_location, module_from_spec

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT/'gates/mcp/continuation-current-inspect-1/result.json'
PARTS = {'SM_Pier_BeachRamp': 220, 'SM_Pier_HingeApron': 221,
         'SM_Pier_Neck': 222, 'SM_Pier_Understructure': 84}
DEST = '/Game/SeaplaneVR/Environment/PierLightmap_V1'
SOURCE = ROOT/'artifacts/environment/pier-lightmap-uv-v4'


def module(name, file):
    spec = spec_from_file_location(name, ROOT/'scripts/game'/file)
    result = module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def main(mode, run_id):
    if mode.startswith('LOD_'):
        return review_lods(mode[4:],run_id)
    if mode not in ['INSPECT','CLOSE']:
        return candidate(mode,run_id)
    W = module('_pier_uv_world', 'water_discontinuity.py')
    A, S, N, O, F = W.A, W.S, W.N, W.O, W.F
    C = module('_pier_uv_facts', 'cliff_lightmap_native.py')
    L = module('_pier_uv_readback', 'cliff_lightmap_lods_native.py')
    S.require(mode in ['INSPECT', 'CLOSE'], 'Fixed pier inspection operation')
    S.require(re.fullmatch('[a-z0-9-]{1,70}', run_id), 'Safe fresh evidence ID')
    out = ROOT/'gates/mcp'/run_id
    S.require(not out.exists(), 'Retain previous evidence')
    out.mkdir(parents=True)
    level = U.get_editor_subsystem(U.LevelEditorSubsystem)
    S.require(not level.is_in_play_in_editor() and N.world(U).get_outermost().get_path_name() == S.MAP,
              'Production editor without PIE required')
    before = O.observe(U, N)
    S.compare_world(before, S.read(BASE)['world_after'], N.C)
    S.require(not O.dirty_package_names(U), 'Clean saved production required')
    pins = A.packages()
    S.require(pins == S.read(ROOT/'gates/mcp/beach-lm-fresh-close-1/result.json')['packages'],
              'Saved production packages differ from accepted baseline')
    rows = {}
    if mode == 'INSPECT':
        actors = N.actors(U)[0]
        sub = U.get_editor_subsystem(U.StaticMeshEditorSubsystem)
        for name, number in PARTS.items():
            actor = actors[S.MAP+'.L_IslandJourney_V1:PersistentLevel.StaticMeshActor_'+str(number)]
            component = actor.get_component_by_class(U.StaticMeshComponent)
            mesh = component.static_mesh
            S.require(mesh.get_name() == name, 'Expected pier mesh binding '+name)
            S.require(component.get_collision_enabled() == U.CollisionEnabled.NO_COLLISION,
                      'Render-only pier mesh required')
            row = dict(component=component.get_path_name(), facts=C.facts(mesh),
                       screens=list(sub.get_lod_screen_sizes(mesh)), lods=[])
            for lod in range(mesh.get_num_lods()):
                folder = out/name/str(lod)
                folder.mkdir(parents=True)
                row['lods'].append(dict(lod=lod, **L.read_lod(mesh, lod, folder, S, F,
                                          sub.get_num_uv_channels(mesh, lod))))
            rows[name] = row
    after = O.observe(U, N)
    S.compare_world(after, before, N.C)
    S.require(A.packages() == pins and not O.dirty_package_names(U), 'Readback changed saved state')
    F.world_file(out/'world-after.json.gz', after)
    result = dict(result='PIER_LIGHTMAP_'+mode+'_PASS', pid=os.getpid(),
                  actors=len(after['actors']), packages=pins, meshes=rows, dirty=[], saved=False)
    F.write(out/'result.json', result)
    if mode == 'CLOSE':
        U.SystemLibrary.execute_console_command(N.world(U), 'QUIT_EDITOR')
    return json.dumps({k:v for k,v in result.items() if k not in ['packages','meshes']})


def review_lods(mode, run_id):
    """Inspect and temporarily isolate existing deck LODs; never save assets."""
    import gzip, traceback
    W=module('_pier_lod_world','water_discontinuity.py')
    A,S,N,O,F=W.A,W.S,W.N,W.O,W.F
    S.require(mode in ['INSPECT','FIRST','LAST','NO_SHADOW','RESTORE'] and re.fullmatch('[a-z0-9-]{1,70}',run_id),'Fixed deck LOD review')
    out=ROOT/'gates/mcp'/run_id; S.require(not out.exists(),'Fresh receipt');out.mkdir(parents=True)
    r=dict(result='FAIL',mode=mode,pid=os.getpid(),diagnostic_only=True)
    try:
        base=ROOT/'gates/mcp/bake-fallback-fresh-audit-1'
        pins=S.read(base/'result.json')['packages']
        baseline=json.loads(gzip.decompress((base/'world-after.json.gz').read_bytes()))
        level=U.get_editor_subsystem(U.LevelEditorSubsystem)
        S.require(N.world(U).get_outermost().get_path_name()==S.MAP and not level.is_in_play_in_editor(),'Production editor required')
        S.require(A.packages()==pins and not O.dirty_package_names(U),'Clean saved fallback required')
        key='_seaplane_pier_lod_review';state=getattr(U,key,{})
        def verify_world():
            observed=O.observe(U,N)
            for path in state.get('original',{}):
                actor=path.rsplit('.',1)[0]
                component=observed['actors'][actor]['components'][path]
                S.require(component['cast_shadow']==(not state.get('shadow_off',False)),'Expected diagnostic shadow state')
                component['cast_shadow']=True
            S.compare_world(observed,baseline,N.C)
        verify_world()
        actors=N.actors(U)[0];components=[];sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem)
        for name,number in PARTS.items():
            if name=='SM_Pier_Understructure':continue
            c=actors[S.MAP+'.L_IslandJourney_V1:PersistentLevel.StaticMeshActor_'+str(number)].get_component_by_class(U.StaticMeshComponent)
            S.require(c.static_mesh.get_path_name()==DEST+'/'+name+'.'+name and c.get_collision_enabled()==U.CollisionEnabled.NO_COLLISION,'Exact render-only deck binding')
            components.append(c)
        def facts():
            return {c.get_path_name():dict(mesh=c.static_mesh.get_path_name(),forced=c.get_editor_property('forced_lod_model'),cast_shadow=c.get_editor_property('cast_shadow'),screens=list(sub.get_lod_screen_sizes(c.static_mesh)),triangles=[c.static_mesh.get_num_triangles(i) for i in range(c.static_mesh.get_num_lods())],materials=[c.get_material(i).get_path_name() for i in range(c.get_num_materials())]) for c in components}
        r['before']=facts()
        if mode=='INSPECT':
            S.require(not state and all(v['forced']==0 and v['cast_shadow'] and len(v['triangles'])==2 for v in r['before'].values()),'Original automatic two-LOD deck')
            state=dict(pid=os.getpid(),original=r['before'],active=0)
            r['setter_doc']=components[0].set_forced_lod_model.__doc__
            setattr(U,key,state)
        else:
            S.require(state.get('pid')==os.getpid() and all(v['forced']==state['active'] for v in r['before'].values()),'Same inspected LOD session')
            target={'FIRST':1,'LAST':2,'NO_SHADOW':0,'RESTORE':0}[mode]
            for c in components:c.set_forced_lod_model(target)
            state['active']=target
            for c in components:c.set_cast_shadow(mode!='NO_SHADOW')
            state['shadow_off']=mode=='NO_SHADOW'
        r['after']=facts()
        S.require(all(v['forced']==state['active'] for v in r['after'].values()),'Forced LOD readback')
        verify_world()
        S.require(A.packages()==pins and not O.dirty_package_names(U),'No save or unrelated scene mutation')
        r.update(result='PIER_LOD_'+mode+'_PASS',all_packages_unchanged=True,dirty=[])
        if mode=='RESTORE':delattr(U,key)
    except Exception as error:r.update(error=str(error),traceback=traceback.format_exc())
    F.write(out/'result.json',r);S.require(r['result']!='FAIL',r.get('error','Deck LOD review failed'))
    return json.dumps(r)


def candidate(mode,run_id):
    W=module('_pier_bind_world','water_discontinuity.py');A,S,N,O,F=W.A,W.S,W.N,W.O,W.F
    C=module('_pier_bind_facts','cliff_lightmap_native.py');L=module('_pier_bind_read','cliff_lightmap_lods_native.py')
    S.require(mode in ['IMPORT','READ','APPLY','SAVE','AUDIT','CANDIDATE_CLOSE'],'Fixed candidate operation')
    S.require(re.fullmatch('[a-z0-9-]{1,70}',run_id),'Safe evidence ID')
    out=ROOT/'gates/mcp'/run_id;S.require(not out.exists(),'Retain evidence');out.mkdir(parents=True)
    level=U.get_editor_subsystem(U.LevelEditorSubsystem)
    S.require(not level.is_in_play_in_editor() and N.world(U).get_outermost().get_path_name()==S.MAP,'Production editor required')
    inspection=S.read(ROOT/'gates/mcp/pier-lm-inspect-1/result.json')
    pins=inspection['packages'];expected=S.read(BASE)['world_after'];actors=N.actors(U)[0]
    targets={name:actors[S.MAP+'.L_IslandJourney_V1:PersistentLevel.StaticMeshActor_'+str(number)].get_component_by_class(U.StaticMeshComponent) for name,number in PARTS.items()}
    owned={DEST+'/'+name for name in PARTS}
    bound=[c.static_mesh.get_path_name()==DEST+'/'+name+'.'+name for name,c in targets.items()]
    S.require(all(bound) or not any(bound),'No mixed pier binding')
    if any(bound):
        S.require(mode in ['SAVE','AUDIT','CANDIDATE_CLOSE'],'Expected unbound candidates for this operation')
        for name,c in targets.items():expected['actors'][c.get_owner().get_path_name()]['components'][c.get_path_name()]['mesh']=DEST+'/'+name+'.'+name
    before=O.observe(U,N);S.compare_world(before,expected,N.C)
    dirty=set(O.dirty_package_names(U));S.require(dirty<=owned|({S.MAP} if any(bound) else set()),'Unrelated dirty packages')
    if mode in ['IMPORT','AUDIT','CANDIDATE_CLOSE']:S.require(not dirty,'Clean initial state required')
    packages=A.packages();mapfile='SeaplaneVR/Maps/L_IslandJourney_V1.umap'
    if mode in ['AUDIT','CANDIDATE_CLOSE']:
        S.require(packages==S.read(ROOT/'gates/mcp/pier-lm-save-1/result.json')['packages'],
                  'Fresh packages must reproduce the explicit save')
    S.require(all(packages.get(k)==v for k,v in pins.items() if k!=mapfile),'Unrelated production packages changed')
    S.require(set(packages)-set(pins)<={p.removeprefix('/Game/')+'.uasset' for p in owned},'Unexpected new packages')
    if mode!='SAVE' and not any(bound):S.require(packages[mapfile]==pins[mapfile],'Unbound production map changed')
    source=S.read(SOURCE/'fbx-verification.json');S.require(source['status']=='PASS','Verified FBX required')
    sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem);rows={}
    if mode=='IMPORT':
        S.require(not U.EditorAssetLibrary.list_assets(DEST,True,False),'Inspected empty destination required')
        I=module('_pier_bind_import','import_navigation_runtime.py');I.common.enable_interchange_fbx()
        for name,c in targets.items():
            original=c.static_mesh;lod_rows=[r for r in source['lods'] if r['base']==name]
            for row in lod_rows:S.require(S.sha(SOURCE/'export-channel'/(row['name']+'.fbx'))==row['fbx_sha256'],'Verified FBX changed')
            file=SOURCE/'export-channel'/(name+'.fbx');override,settings=I.pipeline(file)
            task=U.AssetImportTask();task.filename=str(file);task.destination_path=DEST;task.destination_name=name
            task.automated=True;task.save=False;task.replace_existing=False;task.options=override
            U.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task]);U.InterchangeManager.get_interchange_manager_scripted().wait_until_all_tasks_done(False)
            S.require(len(task.imported_object_paths)==1,'Exactly one imported mesh required')
            mesh=U.load_asset(task.imported_object_paths[0]);S.require(mesh.get_path_name()==DEST+'/'+name+'.'+name,'Unexpected import identity')
            for row in lod_rows[1:]:S.require(sub.import_lod(mesh,row['lod'],str(SOURCE/'export-channel'/(row['name']+'.fbx')))==row['lod'],'Authored LOD import failed')
            mesh.set_editor_property('static_materials',original.get_editor_property('static_materials'))
            for lod in range(original.get_num_lods()):
                build=sub.get_lod_build_settings(original,lod);build.generate_lightmap_u_vs=False
                sub.set_lod_build_settings(mesh,lod,build)
                S.require(mesh.get_num_sections(lod)==original.get_num_sections(lod),'Preserve material section inventory')
                for section in range(mesh.get_num_sections(lod)):
                    sub.set_lod_material_slot(mesh,sub.get_lod_material_slot(original,lod,section),lod,section)
                    sub.enable_section_collision(mesh,False,lod,section)
            S.require(sub.set_lod_screen_sizes(mesh,inspection['meshes'][name]['screens']),'Original LOD distances required')
            mesh.set_editor_property('light_map_coordinate_index',1)
            mesh.set_editor_property('light_map_resolution',lod_rows[0]['provisional_base_resolution'])
    for name,c in targets.items():
        mesh=U.load_asset(DEST+'/'+name);facts=C.facts(mesh);original=inspection['meshes'][name]['facts']
        S.require(facts['triangles']==original['triangles'] and facts['uv_channels']==[2]*facts['lods'],'Exact geometry counts and new UV1 required')
        S.require(facts['lightmap_channel']==1 and facts['lightmap_resolution']<=512,'Bounded bake allocation required')
        rows[name]=dict(facts=facts,lods=[],component_override_light_map_res=c.get_editor_property('override_light_map_res'),
                        component_overridden_light_map_res=c.get_editor_property('overridden_light_map_res'))
        if mode in ['READ','AUDIT']:
            for lod in range(mesh.get_num_lods()):
                folder=out/name/str(lod);folder.mkdir(parents=True)
                rows[name]['lods'].append(dict(lod=lod,**L.read_lod(mesh,lod,folder,S,F,2)))
        if mode=='AUDIT':
            prior=S.read(ROOT/'gates/mcp/pier-lm-read-1/result.json')['meshes'][name]
            N.C.equal(facts,prior['facts'],'Fresh pier asset facts')
            N.C.equal(rows[name]['lods'],prior['lods'],'Fresh exact source/render payloads')
    if mode in ['APPLY','SAVE']:
        verified=S.read(ROOT/'gates/pier-lightmap-native/integration.json')
        S.require(verified['status']=='PASS' and len(verified['lods'])==9,'All native preservation/layout checks required')
        if mode=='APPLY':
            S.require(all(not c.get_editor_property('override_light_map_res') for c in targets.values()),
                      'Review component allocation overrides before binding')
            for name,c in targets.items():
                S.require(c.get_collision_enabled()==U.CollisionEnabled.NO_COLLISION,'Preserve render-only pier')
                c.get_owner().modify();c.modify();S.require(c.set_static_mesh(U.load_asset(DEST+'/'+name)),'Explicit mesh binding failed')
                expected['actors'][c.get_owner().get_path_name()]['components'][c.get_path_name()]['mesh']=DEST+'/'+name+'.'+name
            level.editor_set_game_view(True)
        else:
            S.require(all(bound),'Bind reviewed meshes before saving production')
            for name in PARTS:S.require(U.EditorAssetLibrary.save_loaded_asset(U.load_asset(DEST+'/'+name),False),'Explicit asset save failed')
            S.require(level.save_current_level(),'Explicit map save failed')
    after=O.observe(U,N);S.compare_world(after,expected,N.C)
    current=A.packages();S.require(all(current.get(k)==v for k,v in pins.items() if k!=mapfile),'Save changed unrelated packages')
    if mode not in ['SAVE']:S.require(current==packages,'Unexpected implicit save')
    dirty=O.dirty_package_names(U)
    S.require(set(dirty)<=owned|({S.MAP} if mode=='APPLY' else set()),'Unexpected final dirty state')
    if mode in ['SAVE','AUDIT','CANDIDATE_CLOSE']:S.require(not dirty,'Explicit save/close must be clean')
    F.world_file(out/'world-after.json.gz',after)
    result=dict(result='PIER_LIGHTMAP_'+mode+'_PASS',pid=os.getpid(),actors=len(after['actors']),meshes=rows,
                packages=current,dirty=dirty,production_bound=mode in ['APPLY','SAVE','AUDIT','CANDIDATE_CLOSE'])
    F.write(out/'result.json',result)
    if mode=='CANDIDATE_CLOSE':U.SystemLibrary.execute_console_command(N.world(U),'QUIT_EDITOR')
    if mode=='AUDIT':level.editor_set_game_view(True)
    return json.dumps({k:v for k,v in result.items() if k not in ['packages','meshes']})
