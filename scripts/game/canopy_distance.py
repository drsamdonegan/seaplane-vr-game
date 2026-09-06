"""Serial Unreal MCP distance-only control over the21 existing production HISMs."""
from pathlib import Path
import importlib.util,json,math,os,re,traceback
import unreal as U

ROOT=Path(__file__).resolve().parents[2]
BEGIN='p3-canopy-distance-begin-1'
SAVED='p3-canopy-distance-save-1'


def module(name,file):
    spec=importlib.util.spec_from_file_location(name,ROOT/file)
    value=importlib.util.module_from_spec(spec);spec.loader.exec_module(value);return value
def read(path): return json.loads(Path(path).read_text(encoding='utf-8-sig'))
def write(path,value): Path(path).write_text(json.dumps(value,indent=2)+'\n',encoding='utf-8')
def receipt(name): return read(ROOT/'gates/mcp'/name/'result.json')


def main(mode,run_id):
    A=module('_canopy_assets','scripts/game/instruments/unreal_assets.py')
    N=module('_canopy_nav','scripts/game/make_navigation_scene.py')
    O=module('_canopy_world','scripts/game/assign_production_cockpit.py')
    p=read(ROOT/'scripts/game/canopy_distance.json');MAP=p['map']
    A.require(mode in ('BEGIN','NULL','RESTORE','EXTEND','SAVE','AUDIT','FINISH'),'Unsupported fixed mode')
    A.require(re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]{0,79}',run_id or ''),'Fresh safe run ID required')
    run=ROOT/'gates/mcp'/run_id;A.require(not run.exists(),'Retain earlier evidence');run.mkdir(parents=True)
    r={'schema':'canopy-distance-control-v1','mode':mode,'run_id':run_id,'pid':os.getpid(),'result':'FAIL',
       'mutation_started':False,'whole_game_acceptance':False}
    try:
        A.require(Path(U.Paths.convert_relative_path_to_full(U.Paths.project_dir())).resolve()==(ROOT/'unreal/SeaplaneVR').resolve(),'Wrong project')
        editor=U.get_editor_subsystem(U.LevelEditorSubsystem)
        A.require(not editor.is_in_play_in_editor(),'Stop PIE first')
        world=N.world(U);A.require(world.get_outermost().get_path_name()==MAP,'Exact production map required')
        dirty=lambda:sorted({x.get_path_name() for x in list(U.EditorLoadingAndSavingUtils.get_dirty_map_packages())+list(U.EditorLoadingAndSavingUtils.get_dirty_content_packages())})
        A.require(set(dirty())<={MAP},'Unrelated dirty packages')
        sources=[Path(__file__),ROOT/'scripts/game/canopy_distance.json',ROOT/'scripts/game/assign_production_cockpit.py',
                 ROOT/'scripts/game/make_navigation_scene.py',ROOT/'scripts/game/navigation_scene_contract.py',
                 ROOT/'scripts/game/instruments/unreal_assets.py',ROOT/'unreal/SeaplaneVR/Content/Python/seaplane_toolset/builders.py',
                 ROOT/'docs/audits/2026-09-06-pass2-exit/views/manifest.json',
                 ROOT/'docs/audits/2026-09-05-navigation-foliage-native-plan/native-contract.json']
        r['sources']={str(f.relative_to(ROOT)):A.sha(f) for f in sources}
        current=A.files();r['content_before']=current;map_rel=str(Path(MAP[6:]+'.umap'))
        before=O.observe(U,N);write(run/'before.json',before)
        plan=read(ROOT/'docs/audits/2026-09-05-navigation-foliage-native-plan/native-contract.json')
        components={};framing_bounds={}
        views=read(ROOT/'docs/audits/2026-09-06-pass2-exit/views/manifest.json')['views']
        cameras={row['name']:[row['arguments']['captureTransform']['location'][k] for k in ('x','y','z')]
                 for row in views if row['name'] in ('pier','exterior','aerial')}
        A.require(len(cameras)==3,'Three pinned production review cameras required')
        for row in plan['prototypes']:
            actors=[a for a in U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors() if row['actor_tag_proposed'] in [str(t) for t in a.get_editor_property('tags')]]
            A.require(len(actors)==1,'Unique current foliage actor required')
            hisms=actors[0].get_components_by_class(U.HierarchicalInstancedStaticMeshComponent)
            A.require(len(hisms)==1,'Exactly one runtime HISM per actor');c=hisms[0]
            A.require(c.static_mesh.get_path_name()==row['derivative_mesh_proposed'] and c.get_instance_count()==row['instance_count'],'Current prototype/count differs')
            A.require(c.get_collision_enabled()==U.CollisionEnabled.NO_COLLISION and not c.is_simulating_physics(),'Render-only canopy required')
            components[c.get_path_name()]=c
            observed=before['actors'][actors[0].get_path_name()]['components'][c.get_path_name()]
            N.C.equal(observed['world_transform'],[0,0,0,0,0,0,1,1,1,1],'Identity canopy component basis')
            bounds=row['all_lod_union_bounds_unreal_cm']
            radius=math.sqrt(sum(max(abs(bounds[0][i]),abs(bounds[1][i]))**2 for i in range(3)))
            poses=observed['instance_local_transforms']
            A.require(all(max(abs(x-1) for x in pose[7:])<1e-6 for pose in poses),'Unit source tree scale required')
            framing_bounds[c.get_path_name()]={name:max(math.dist(pose[:3],camera)+radius for pose in poses) for name,camera in cameras.items()}
        A.require(len(components)==p['prototype_count'] and sum(c.get_instance_count() for c in components.values())==p['instance_count'],'Exact21/18367 canopy scope required')
        def distances():
            result={}
            for path,c in components.items():
                values=[int(c.get_editor_property(k)) for k in ('instance_start_cull_distance','instance_end_cull_distance')]
                A.require(list(c.get_cull_distances())==values,'Native cull getter/property disagreement')
                result[path]=values
            return result
        old=distances();r.update(distances_before=old,game_view_before=bool(editor.editor_get_game_view()),dirty_before=dirty())
        expected_old=p['baseline_end_cm']
        if mode=='BEGIN':
            A.require(run_id==BEGIN and not dirty() and current[map_rel]==p['baseline_map_sha256'],'Clean saved baseline required')
            N.C.equal(before,read(ROOT/'gates/mcp/p3-water-grid-finish-1/after.json'),'Current original world before cull control')
            r['native_setter_doc']=U.InstancedStaticMeshComponent.set_cull_distances.__doc__
            editor.editor_set_game_view(True)
        elif mode=='AUDIT':
            saved=receipt(SAVED);A.require(saved['result']=='SAVE_VERIFIED' and saved['pid']!=os.getpid(),'Fresh saved process required')
            A.require(saved['content_after']==current,'Saved content changed')
            N.C.equal(before,read(ROOT/'gates/mcp'/SAVED/'after.json'),'Fresh entire saved world')
            expected_old=p['candidate_end_cm'];editor.editor_set_game_view(True)
        else:
            base=receipt(BEGIN)
            if mode=='FINISH' and base['pid']!=os.getpid(): base=receipt('p3-canopy-distance-audit-1')
            A.require(base['result'] in ('BEGIN_VERIFIED','AUDIT_VERIFIED') and base['pid']==os.getpid(),'Current baseline/audit process required')
            A.require(base['sources']==r['sources'],'Sources changed during control')
            if mode in ('NULL','EXTEND'):
                N.C.equal(before,read(ROOT/'gates/mcp'/BEGIN/'before.json'),'Full original world before distance-only edit')
                target=p['null_end_cm'] if mode=='NULL' else p['candidate_end_cm']
            elif mode=='RESTORE': expected_old=p['null_end_cm'];target=p['baseline_end_cm']
            elif mode in ('SAVE','FINISH'):
                expected_old=p['candidate_end_cm'] if mode=='SAVE' or current[map_rel]!=p['baseline_map_sha256'] else p['baseline_end_cm']
            if mode in ('NULL','RESTORE','EXTEND'):
                A.require(all(value==[p['start_cm'],expected_old] for value in old.values()),'Unexpected source cull distances')
                r['mutation_started']=True
                for c in components.values(): c.set_cull_distances(p['start_cm'],target)
                A.require(all(value==[p['start_cm'],target] for value in distances().values()),'Native distance setter failed')
            elif mode=='SAVE':
                A.require(run_id==SAVED and all(value==[p['start_cm'],expected_old] for value in old.values()),'Pinned extended candidate required')
                r['mutation_started']=True;A.require(U.EditorLoadingAndSavingUtils.save_map(world,MAP),'Explicit map save failed')
            elif mode=='FINISH': editor.editor_set_game_view(base['game_view_before'])
        A.require(all(value==[p['start_cm'],expected_old] for value in old.values()),'Unexpected initial native distances')
        after=O.observe(U,N);write(run/'after.json',after);N.C.equal(after,before,'Whole observed world outside separately recorded distance fields')
        changed=A.files();allowed={map_rel} if mode=='SAVE' else set()
        A.require({f:h for f,h in current.items() if f not in allowed}=={f:h for f,h in changed.items() if f not in allowed},'Unexpected saved Content change')
        A.require(set(dirty())<={MAP} and (mode!='SAVE' or not dirty()),'Unexpected dirty result')
        A.require(all(A.sha(ROOT/f)==h for f,h in r['sources'].items()),'Source changed during call')
        if mode in ('BEGIN','NULL','EXTEND','AUDIT'): A.require(editor.editor_get_game_view(),'Explicit Game View required')
        final_distances=distances()
        r['framing_distance_regression_guard']={
            'scope':'Native root positions plus full source-verified LOD union radius; visibility lead, not pixel/performance acceptance',
            'maximum_bound_distance_cm':max(v for row in framing_bounds.values() for v in row.values()),
            'all_bound_spheres_inside_end':all(final_distances[path][1]==0 or max(values.values())<=final_distances[path][1]
                                              for path,values in framing_bounds.items())}
        if mode in ('EXTEND','SAVE','AUDIT'):
            A.require(r['framing_distance_regression_guard']['all_bound_spheres_inside_end'],'Canopy draw distance clips a pinned production framing')
        r.update(result=mode+'_VERIFIED',distances_after=distances(),content_after=changed,game_view_after=bool(editor.editor_get_game_view()),dirty_after=dirty())
    except Exception as error: r.update(error=str(error),traceback=traceback.format_exc())
    write(run/'result.json',r);A.require(r['result']!='FAIL',r.get('error','Canopy distance failed')+'; '+str(run/'result.json'))
    return json.dumps({k:v for k,v in r.items() if k not in ('sources','content_before','content_after','distances_before','distances_after')})
