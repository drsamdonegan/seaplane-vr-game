"""Serial Unreal MCP: reuse one world-space sand finish across adjoining substrates."""
from pathlib import Path
import copy,gzip,importlib.util,json,os,re,traceback
import unreal as U
ROOT=Path(__file__).resolve().parents[2];PROFILE=ROOT/'scripts/game/shore_material_continuity.json'
def module(name,file):
    spec=importlib.util.spec_from_file_location(name,ROOT/'scripts/game'/file);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
A=module('_shore_continuity_shared','aircraft_fittings_native.py');S,N,O,F=A.S,A.N,A.O,A.F

def main(mode,run_id):
    S.require(mode in ['INSPECT','VIEW','PREVIEW','SAVE','RESTORE','AUDIT','FINISH'] and re.fullmatch('[a-z0-9-]{1,70}',run_id),'Fixed continuity mode required')
    out=ROOT/'gates/mcp'/run_id;S.require(not out.exists(),'Preserve receipts');out.mkdir(parents=True);r=dict(result='FAIL',mode=mode,pid=os.getpid(),AAA_accepted=False,helper_sha256=S.sha(Path(__file__)))
    try:
        p=S.read(PROFILE);baseline=ROOT/p['baseline'];original=S.read(baseline/'result.json');base=json.loads(gzip.decompress((baseline/'world-before.json.gz').read_bytes()));prior=S.read(baseline/'packages.json')
        level=U.get_editor_subsystem(U.LevelEditorSubsystem);S.require(N.world(U).get_outermost().get_path_name()==S.MAP and not level.is_in_play_in_editor(),'Production NoPIE required')
        targets={a.get_actor_label():a for a in N.actors(U)[0].values() if a.get_actor_label() in p['labels']};S.require(set(targets)==set(p['labels']),'Target set differs');components={};r['targets']={}
        for label,a in targets.items():
            cs=a.get_components_by_class(U.StaticMeshComponent);S.require(len(cs)==1 and cs[0].get_num_materials()==1,'Single substrate component/slot required');c=cs[0];components[label]=c;r['targets'][label]=dict(actor=a.get_path_name(),component=c.get_path_name(),mesh=c.static_mesh.get_path_name(),material=c.get_material(0).get_path_name(),collision=str(c.get_collision_enabled()))
        def verify():
            expected=copy.deepcopy(base)
            if p['stage'] in ['PREVIEW','SAVED_PARTIAL']:
                for row in r['targets'].values():expected['actors'][row['actor']]['components'][row['component']].update(materials=[p['material']],override_materials=[p['material']])
            observed=O.observe(U,N);S.compare_world(observed,expected,N.C);actual=A.packages();S.require(set(actual)==set(prior) and all(actual[k]==v for k,v in prior.items() if k!=A.MAPFILE or p['stage'] not in ['SAVED_PARTIAL','REJECTED']),'Unexpected Content changes')
            S.require(set(O.dirty_package_names(U))<=({S.MAP} if p['stage']=='PREVIEW' else set()),'Unexpected dirty packages');return observed,actual
        before,_=verify();F.world_file(out/'world-before.json.gz',before)
        if mode=='INSPECT':
            S.require(p['stage']=='DEFINED' and S.read(ROOT/'scripts/game/water_discontinuity.json')['stage']=='RESTORED','Completed water control required')
            S.require(all(row['material']==p['original_material'] for row in r['targets'].values()),'Original substrate materials differ')
            mat=U.load_asset(p['material']);S.require(isinstance(mat,U.MaterialInstanceConstant),'Existing sand instance required');parent=mat.get_editor_property('parent');S.require(parent.get_path_name()=='/Game/SeaplaneVR/Environment/BeachSurface_V1/M_CoastSand.M_CoastSand','Reviewed coast parent required')
            stats=U.MaterialEditingLibrary.get_statistics(parent);r['shader_statistics']={k:int(stats.get_editor_property(k)) for k in ['num_vertex_shader_instructions','num_pixel_shader_instructions','num_samplers']};S.require(r['shader_statistics']['num_pixel_shader_instructions']>0,'Existing compiled material required')
            p.update(stage='READY',original_game_view=bool(level.editor_get_game_view()),inspection_pid=os.getpid(),inspected_targets=r['targets'])
        elif mode=='VIEW':level.editor_set_game_view(True)
        elif mode=='PREVIEW':
            S.require(p['stage']=='READY' and p['visual_cycles_used']==0 and p['maximum_visual_cycles']==3,'First inspected integration candidate required');p.update(stage='PREVIEW',visual_cycles_used=1);F.write(PROFILE,p)
            mat=U.load_asset(p['material'])
            for label,c in components.items():targets[label].modify();c.modify();c.set_material(0,mat)
            level.editor_set_game_view(True)
        elif mode=='SAVE':
            S.require(p['stage']=='PREVIEW' and p.get('visual_verdict')=='IMPROVED','Reviewed candidate required');S.require(level.save_current_level(),'Explicit map save failed');p.update(stage='SAVED_PARTIAL',save_pid=os.getpid(),saved_receipt=(out/'result.json').relative_to(ROOT).as_posix())
        elif mode=='RESTORE':
            S.require(p['stage']=='PREVIEW','Existing preview required')
            for label,c in components.items():targets[label].modify();c.modify();c.set_material(0,U.load_asset(p['original_material']))
            S.require(level.save_current_level(),'Restore save failed');p['stage']='REJECTED'
        elif mode=='AUDIT':S.require(p['stage']=='SAVED_PARTIAL' and p['save_pid']!=os.getpid(),'Fresh saved audit required')
        elif mode=='FINISH':level.editor_set_game_view(p['original_game_view'])
        after,actual=verify();F.world_file(out/'world-after.json.gz',after)
        if mode=='AUDIT':S.require(actual==S.read(ROOT/p['saved_receipt'])['packages'],'Fresh package bytes differ')
        F.write(PROFILE,p);r.update(result='SHORE_CONTINUITY_'+mode+'_PASS',actors=len(after['actors']),dirty_after=O.dirty_package_names(U),packages=actual,stage=p['stage'])
    except Exception as e:r.update(error=str(e),traceback=traceback.format_exc())
    F.write(out/'result.json',r);S.require(r['result']!='FAIL',r.get('error','Continuity operation failed'));return json.dumps(dict(result=r['result'],receipt=str(out/'result.json'),pid=r['pid']))
