"""Temporary native full-detail foliage diagnostic; no Content or scene saves."""
from pathlib import Path
import importlib.util,json,os,re,traceback
import unreal as U
ROOT=Path(__file__).resolve().parents[2]
BEGIN='p3-canopy-lod-begin-2'
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def module(name,path):
    spec=importlib.util.spec_from_file_location(name,ROOT/path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def main(mode,run_id):
    A=module('_lod_assets','scripts/game/instruments/unreal_assets.py');N=module('_lod_nav','scripts/game/make_navigation_scene.py');O=module('_lod_world','scripts/game/assign_production_cockpit.py')
    p=read(ROOT/'scripts/game/canopy_lod_probe.json')
    A.require(mode in ('BEGIN','FORCE','RESTORE','FINISH'),'Fixed mode required')
    A.require(re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]{0,79}',run_id or ''),'Safe fresh ID required')
    run=ROOT/'gates/mcp'/run_id;A.require(not run.exists(),'Retain prior evidence');run.mkdir(parents=True)
    r={'schema':'canopy-lod-probe-v1','mode':mode,'run_id':run_id,'pid':os.getpid(),'result':'FAIL','whole_game_acceptance':False,'mutation_started':False}
    try:
        A.require(Path(U.Paths.convert_relative_path_to_full(U.Paths.project_dir())).resolve()==(ROOT/'unreal/SeaplaneVR').resolve(),'Wrong project')
        editor=U.get_editor_subsystem(U.LevelEditorSubsystem);A.require(not editor.is_in_play_in_editor(),'Stopped editor required')
        world=N.world(U);A.require(world.get_outermost().get_path_name()==p['map'],'Exact map required')
        dirty=lambda:sorted({x.get_path_name() for x in list(U.EditorLoadingAndSavingUtils.get_dirty_map_packages())+list(U.EditorLoadingAndSavingUtils.get_dirty_content_packages())})
        A.require(not dirty(),'Clean editor required')
        sources=[Path(__file__),ROOT/'scripts/game/canopy_lod_probe.json',ROOT/'scripts/game/assign_production_cockpit.py',ROOT/'scripts/game/make_navigation_scene.py',ROOT/'scripts/game/navigation_scene_contract.py',ROOT/'scripts/game/instruments/unreal_assets.py',ROOT/'unreal/SeaplaneVR/Content/Python/seaplane_toolset/builders.py']
        r['sources']={f.relative_to(ROOT).as_posix():A.sha(f) for f in sources}
        content=A.files();r['content_before']=content
        A.require(content[str(Path(p['map'][6:]+'.umap'))]==p['map_sha256'],'Saved map changed')
        before=O.observe(U,N);N.C.equal(before,read(ROOT/'gates/mcp/p3-canopy-palette-save-1/world.json'),'Entire accepted palette scene')
        all_hisms=[c for a in U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors() for c in a.get_components_by_class(U.HierarchicalInstancedStaticMeshComponent) if c.get_instance_count()]
        hisms=[];excluded={}
        for c in all_hisms:
            owner=before['actors'][c.get_owner().get_path_name()];observed=owner['components'][c.get_path_name()]
            if any(t.startswith('navruntime:foliage:') for t in owner['tags']):
                A.require(not owner['hidden'] and observed['visible'] and not observed['hidden_in_game'],'Production canopy must remain visible');hisms.append(c)
            else:
                A.require(owner['hidden'] and not observed['visible'] and observed['hidden_in_game'],'Unscoped visible HISM would invalidate this diagnostic')
                excluded[c.get_path_name()]={'instances':c.get_instance_count(),'actor_hidden':owner['hidden'],'visible':observed['visible'],'hidden_in_game':observed['hidden_in_game']}
        A.require(len(excluded)==49 and sum(x['instances'] for x in excluded.values())==8086,'Exact disabled historical foliage required')
        r['excluded_hidden_hisms']=excluded
        A.require(len(hisms)==p['prototype_count'] and sum(c.get_instance_count() for c in hisms)==p['instance_count'],'Global diagnostic requires exact21 visible canopy groups only')
        r['components']={c.get_path_name():{'mesh':c.static_mesh.get_path_name(),'instances':c.get_instance_count(),'forced_lod_model':int(c.get_editor_property('forced_lod_model')),'lods':c.static_mesh.get_num_lods(),'culls':list(c.get_cull_distances())} for c in hisms}
        A.require(all(v['forced_lod_model']==0 and v['lods']==4 and v['culls']==[0,220000] for v in r['components'].values()),'Automatic4LOD canopy and saved culls required')
        def cvar():
            raw=U.SystemLibrary.get_console_variable_string_value('foliage.ForceLOD');typed=U.SystemLibrary.get_console_variable_int_value('foliage.ForceLOD')
            A.require(raw and int(raw)==typed,'Native CVar getters disagree');return typed
        r.update(cvar_before=cvar(),game_view_before=bool(editor.editor_get_game_view()))
        expected=p['force_cvar'] if mode=='RESTORE' else p['baseline_cvar'];A.require(r['cvar_before']==expected,'Unexpected active forceLOD')
        if mode=='BEGIN':
            A.require(run_id==BEGIN,'Pinned baseline ID required');editor.editor_set_game_view(True)
        else:
            base=read(ROOT/'gates/mcp'/BEGIN/'result.json');A.require(base['result']=='BEGIN_VERIFIED' and base['pid']==os.getpid() and base['sources']==r['sources'] and base['content_before']==content,'Same frozen baseline required')
            if mode in ('FORCE','RESTORE'):
                value=p['force_cvar'] if mode=='FORCE' else p['baseline_cvar'];r['mutation_started']=True
                U.SystemLibrary.execute_console_command(world,'foliage.ForceLOD '+str(value));A.require(cvar()==value,'Native CVar write/read differs')
            if mode=='FINISH':editor.editor_set_game_view(base['game_view_before'])
        N.C.equal(O.observe(U,N),before,'Complete scene unchanged');after=A.files();A.require(after==content and not dirty(),'All saved Content and cleanliness preserved')
        A.require(all(A.sha(ROOT/f)==h for f,h in r['sources'].items()),'Sources changed during call')
        if mode in ('BEGIN','FORCE','RESTORE'):A.require(editor.editor_get_game_view(),'Explicit Game View required')
        r.update(result=mode+'_VERIFIED',cvar_after=cvar(),game_view_after=bool(editor.editor_get_game_view()),all_content_unchanged=True)
    except Exception as e:r.update(error=str(e),traceback=traceback.format_exc())
    (run/'result.json').write_text(json.dumps(r,indent=2)+'\n',encoding='utf-8');A.require(r['result']!='FAIL',r.get('error','LOD probe failed')+'; '+str(run/'result.json'))
    return json.dumps({k:v for k,v in r.items() if k not in ('sources','content_before','components')})
