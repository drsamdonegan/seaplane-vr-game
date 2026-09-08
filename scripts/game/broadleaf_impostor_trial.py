"""Review the single prepared hemisphere impostor on the existing 64-tree grove."""
from pathlib import Path
import copy,gzip,importlib.util,json,os,re,traceback
import unreal as U
ROOT=Path(__file__).resolve().parents[2]
spec=importlib.util.spec_from_file_location('_impostor_prepared',ROOT/'scripts/game/broadleaf_impostor.py');Q=importlib.util.module_from_spec(spec);spec.loader.exec_module(Q)
B,S,N,O,F,A,D=Q.B,Q.S,Q.N,Q.O,Q.F,Q.A,Q.D
COMP=S.MAP+'.L_IslandJourney_V1:PersistentLevel.BP_VegHISM_C_76.HISM'
ACTOR=COMP.rsplit('.',1)[0]
BASE=ROOT/'gates/mcp/crown-policy-fresh-finish-1/world-after.json.gz'

def expected_world(p,base,preview):
    expected=copy.deepcopy(base)
    if preview:
        row=expected['actors'][ACTOR]['components'][COMP]
        row['mesh']=p['impostor']['native_facts']['mesh']
        row['materials']=row['materials']+[p['impostor']['native_facts']['last_material']]
    return expected

def main(mode,run_id):
    C=F.module('_impostor_cost','broadleaf_cost.py')
    if mode in ['COST_STATUS','COST_CANCEL']:return C.main('STATUS' if mode=='COST_STATUS' else 'RESTORE',run_id)
    S.require(mode in ['INSPECT','VIEW','PREVIEW','CHECK','COST','RESTORE','SAVE','AUDIT','FINISH'] and re.fullmatch('[a-z0-9-]{1,70}',run_id),'Fixed final canopy trial required')
    S.require(not getattr(U,C.KEY,{}).get('active'),'Cost run still active')
    out=ROOT/'gates/mcp'/run_id;S.require(not out.exists(),'Fresh trial receipt required');out.mkdir(parents=True)
    r=dict(result='FAIL',mode=mode,pid=os.getpid(),AAA_accepted=False)
    try:
        p=S.read(B.PROFILE);q=p['impostor'];level=U.get_editor_subsystem(U.LevelEditorSubsystem)
        S.require(p['native_visual_cycles_used']==3 and N.world(U).get_outermost().get_path_name()==S.MAP and not level.is_in_play_in_editor() and not O.dirty_package_names(U),'Clean production and existing final cycle required')
        pins=S.read(ROOT/q.get('saved_receipt','gates/mcp/crown-impostor-finish-assets-2/result.json'))['packages']
        S.require(A.packages()==pins,'Prepared saved bytes differ')
        base=json.loads(gzip.decompress(BASE.read_bytes()));before=O.observe(U,N);preview=q['stage'] in ['PREVIEW','SAVED']
        S.compare_world(before,expected_world(p,base,preview),N.C)
        policies=D.policies();r['policies_before']=policies
        old=S.read(ROOT/p['distance_policy']['saved_receipt'])['policies_after'];N.C.equal(policies,old,'Saved HISM LOD policies')
        c=U.find_object(None,COMP);mesh=U.load_asset(Q.MESH);S.require(c and mesh and mesh.get_num_lods()==5,'Prepared fifth LOD required')
        r['triangles']=[mesh.get_num_triangles(i) for i in range(5)]
        S.require(r['triangles']==[258676,130013,67088,29328,8],'Prepared LOD geometry differs')
        if mode=='INSPECT':
            S.require(q['stage']=='READY_UNASSIGNED','Unassigned new representation required')
            q.update(inspect_pid=os.getpid(),original_game_view=bool(level.editor_get_game_view()))
            r['new_material']=mesh.get_material(3).get_path_name();r['screens']=list(U.get_editor_subsystem(U.StaticMeshEditorSubsystem).get_lod_screen_sizes(mesh))
        elif mode=='VIEW':level.editor_set_game_view(True)
        elif mode=='PREVIEW':
            S.require(q['stage']=='READY_UNASSIGNED' and q['inspect_pid']==os.getpid(),'Current inspected candidate required')
            S.require(c.set_static_mesh(mesh),'New mesh assignment failed');level.editor_set_game_view(True);q['stage']='PREVIEW';preview=True
        elif mode=='COST':
            S.require(q['stage']=='PREVIEW','Current candidate required')
            setup=dict(runs={'START':dict(group='coastal_hemisphere_impostor')},orders={'START':['enabled','disabled','disabled','enabled','enabled','disabled']},camera=dict(location_cm=[8000,-48000,8550],rotation_deg=[-8.53077,90,0]),capture_frames=240,watchdog_seconds=120)
            r['cost_scope']='64-tree native hemisphere candidate visible minus hidden at held250m; last8triangle level is expected by configured distance policy, not render-thread selection proof. Monoscopic editor only.'
            return C.start('START',run_id,out,r,setup,N.world(U),level,[c],before,pins)
        elif mode=='RESTORE':
            S.require(q['stage']=='PREVIEW','Current preview required')
            S.require(c.set_static_mesh(U.load_asset(B.B.asset(p,'SM_CoastalCrown_02'))),'Original saved mesh restore failed')
            q['stage']='PARKED';preview=False;level.editor_set_game_view(q['original_game_view'])
        elif mode=='SAVE':
            S.require(q['stage']=='PREVIEW' and q.get('verdict')=='IMPROVED','Reviewed visual and measured cost improvement required')
            c.modify();S.require(level.save_current_level(),'Explicit trial save failed')
            q.update(stage='SAVED',saved_receipt=(out/'result.json').relative_to(ROOT).as_posix(),save_pid=os.getpid());level.editor_set_game_view(q['original_game_view'])
        elif mode=='AUDIT':S.require(q['stage']=='SAVED' and q['save_pid']!=os.getpid(),'Fresh saved candidate required')
        elif mode=='FINISH':level.editor_set_game_view(q['original_game_view'])
        after=O.observe(U,N);S.compare_world(after,expected_world(p,base,preview),N.C);N.C.equal(D.policies(),policies,'All HISM LOD policies retained')
        current=A.packages();S.require(all(current[k]==v for k,v in pins.items() if mode!='SAVE' or k!=A.MAPFILE),'Unrelated native bytes differ')
        r.update(result='IMPOSTOR_TRIAL_'+mode+'_PASS',packages=current,dirty_after=O.dirty_package_names(U),actors=len(after['actors']),policies_after=D.policies())
        S.require(not r['dirty_after'],'Unexpected dirty package');F.world_file(out/'world-after.json.gz',after);F.write(B.PROFILE,p)
    except Exception as e:r.update(error=str(e),traceback=traceback.format_exc())
    F.write(out/'result.json',r);S.require(r['result']!='FAIL',r.get('error','Impostor trial failed'))
    return json.dumps(dict(result=r['result'],receipt=str(out/'result.json'),pid=r['pid']))
