"""One normals-only canopy visual control, with reversible full-scene comparison."""
from pathlib import Path
import copy,json,os
import unreal as U
import importlib.util
ROOT=Path(__file__).resolve().parents[2]
s=importlib.util.spec_from_file_location('_normal_scene_common',ROOT/'scripts/game/import_canopy_normals.py')
H=importlib.util.module_from_spec(s);s.loader.exec_module(H)
BEGIN='p3-canopy-normals-begin-1'
SAVED='p3-canopy-normals-save-1'
ASSET_AUDIT='p3-canopy-normals-audit-1'
def receipt(n):return H.read(ROOT/'gates/mcp'/n/'result.json')
def main(mode,run_id):
    H.require(mode in ('BEGIN','APPLY','CHECK','RESTORE','SAVE','AUDIT','FINISH'),'Fixed scene operation required')
    run=ROOT/'gates/mcp'/run_id;H.require(not run.exists(),'Preserve prior run');run.mkdir(parents=True)
    r={'schema':'canopy-normals-scene-v1','mode':mode,'run_id':run_id,'pid':os.getpid(),'result':'FAIL','mutation_started':False,'whole_game_acceptance':False}
    try:
        N=H.module('_normal_scene_nav','scripts/game/make_navigation_scene.py');O=H.module('_normal_scene_world','scripts/game/assign_production_cockpit.py')
        ue=U.get_editor_subsystem(U.UnrealEditorSubsystem);world=ue.get_editor_world()
        ed=U.get_editor_subsystem(U.LevelEditorSubsystem)
        H.require(world and world.get_path_name()==H.MAP+'.L_IslandJourney_V1' and ue.get_game_world() is None,'Exact production editor required')
        sources=['scripts/game/apply_canopy_normals.py','scripts/game/import_canopy_normals.py','unreal/SeaplaneVR/Content/Python/seaplane_toolset/builders.py']
        r['sources']={f:H.sha(ROOT/f) for f in sources}
        assets=receipt(ASSET_AUDIT);host=H.read(ROOT/'gates/mcp'/ASSET_AUDIT/'host-verification.json')
        H.require(assets['result']=='AUDIT_VERIFIED' and len(assets['meshes'])==21 and host['status']=='PASS_NATIVE_CORRESPONDENCE' and host['receipt_sha256']==H.sha(ROOT/'gates/mcp'/ASSET_AUDIT/'result.json'),'Fresh verified21 assets required')
        for v in assets['meshes'].values():H.require(H.sha(ROOT/v['package'])==v['package_sha256'],'Verified candidate asset changed')
        r['content_before']=H.files();r['game_view_before']=bool(ed.editor_get_game_view());before=O.observe(U,N)
        baseline=H.read(H.BASELINE);normalized=copy.deepcopy(before);actors=U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors();components={}
        plan=H.read(ROOT/'docs/audits/2026-09-05-navigation-foliage-native-plan/native-contract.json')
        for row in plan['prototypes']:
            owners=[a for a in actors if row['actor_tag_proposed'] in [str(t) for t in a.tags]];H.require(len(owners)==1,'Unique21 scope required')
            actor=owners[0];cs=actor.get_components_by_class(U.HierarchicalInstancedStaticMeshComponent);H.require(len(cs)==1,'One HISM per scope')
            c=cs[0];path=c.get_path_name();ap=actor.get_path_name();name=row['prototype'];original=row['derivative_mesh_proposed'];candidate=H.DEST+'/'+name+'.'+name
            H.require(c.static_mesh.get_path_name() in (original,candidate) and c.get_instance_count()==row['instance_count'],'Current mesh/instance scope changed')
            H.require(list(c.get_cull_distances())==[0,220000] and c.get_editor_property('forced_lod_model')==0,'Saved automatic LOD/cull policy changed')
            normalized['actors'][ap]['components'][path]['mesh']=original
            components[path]={'component':c,'actor':ap,'original':original,'candidate':candidate}
        N.C.equal(normalized,baseline,'Entire current world outside21 mesh references')
        H.require(len(components)==21,'Incomplete component scope')
        if mode=='BEGIN':
            H.require(run_id==BEGIN and not H.dirty(),'Exact clean baseline required')
            H.require(all(v['component'].static_mesh.get_path_name()==v['original'] for v in components.values()),'Original meshes required at begin')
            N.C.equal(before,baseline,'Complete baseline scene');H.write(run/'world.json',before)
        else:
            base=receipt(BEGIN);H.require(base['result']=='BEGIN_VERIFIED' and base['sources']==r['sources'],'Frozen scene-control baseline required')
            H.require(mode=='AUDIT' or base['pid']==os.getpid() or (mode=='FINISH' and receipt('p3-canopy-normals-scene-audit-1')['pid']==os.getpid()),'Wrong scene-control process')
        r['meshes_before']={k:v['component'].static_mesh.get_path_name() for k,v in components.items()}
        if mode in ('APPLY','RESTORE'):
            old='original' if mode=='APPLY' else 'candidate';new='candidate' if mode=='APPLY' else 'original'
            H.require(all(v['component'].static_mesh.get_path_name()==v[old] for v in components.values()),'Unexpected current mesh assignments')
            r['mutation_started']=True
            for v in components.values():
                c=v['component'];c.modify();H.require(c.set_static_mesh(U.load_asset(v[new])),'Native HISM mesh setter failed')
        after=O.observe(U,N);normalized=copy.deepcopy(after)
        for path,v in components.items():normalized['actors'][v['actor']]['components'][path]['mesh']=v['original']
        N.C.equal(normalized,baseline,'Full scene/instances/palette unchanged outside21 mesh references')
        r['native_components']={k:json.loads(U.SeaplaneFoliagePilotAuditLibrary.inspect_foliage_hism(v['component'])) for k,v in components.items()}
        if mode in ('BEGIN','CHECK','SAVE','AUDIT','FINISH'):H.require(all(v.get('ok') for v in r['native_components'].values()),'Native completed cluster/render counts/bounds not ready')
        if mode=='SAVE':
            H.require(run_id==SAVED and all(v['component'].static_mesh.get_path_name()==v['candidate'] for v in components.values()),'Complete candidate required to save')
            r['mutation_started']=True;H.require(U.EditorLoadingAndSavingUtils.save_map(world,H.MAP),'Explicit map save failed');H.write(run/'world.json',after)
        if mode=='AUDIT':
            saved=receipt(SAVED);H.require(saved['result']=='SAVE_VERIFIED' and saved['pid']!=os.getpid() and not H.dirty(),'Fresh saved process required')
            H.require(r['content_before']==saved['content_after'],'Fresh saved asset/map hashes changed')
            N.C.equal(after,H.read(ROOT/'gates/mcp'/SAVED/'world.json'),'Entire fresh saved world')
        if mode in ('BEGIN','APPLY','RESTORE','CHECK','AUDIT'):ed.editor_set_game_view(True)
        if mode=='FINISH':ed.editor_set_game_view(base['game_view_before'])
        r['content_after']=H.files();allowed={H.MAP[6:]+'.umap'} if mode=='SAVE' else set()
        H.require({f:h for f,h in r['content_before'].items() if f not in allowed}=={f:h for f,h in r['content_after'].items() if f not in allowed},'Unexpected saved Content change')
        H.require(set(H.dirty())<={H.MAP} and (mode not in ('SAVE','AUDIT') or not H.dirty()),'Unexpected dirty state')
        r.update(result=mode+'_VERIFIED',game_view_after=bool(ed.editor_get_game_view()),meshes_after={k:v['component'].static_mesh.get_path_name() for k,v in components.items()})
        H.write(run/'after.json',after)
    except Exception as e:
        import traceback
        r.update(error=str(e),traceback=traceback.format_exc())
    H.write(run/'result.json',r);H.require(r['result']!='FAIL',r.get('error','Scene control failed')+'; '+str(run/'result.json'))
    return json.dumps({'result':r['result'],'receipt':str(run/'result.json')})
