"""User-authorized limestone material revisions on saved structural geometry."""
from pathlib import Path
import copy,gzip,json,os,re,traceback,importlib.util
import unreal as U
ROOT=Path(__file__).resolve().parents[2]
spec=importlib.util.spec_from_file_location('_finish_structure',ROOT/'scripts/game/cliff_structure_native.py');B=importlib.util.module_from_spec(spec);spec.loader.exec_module(B)
A,S,N,O,F=B.A,B.S,B.N,B.O,B.F
PROFILE=ROOT/'scripts/game/cliff_material_finish.json'
OLD='/Game/SeaplaneVR/Environment/Materials/MI_Rock_Island.MI_Rock_Island'


def targets(p):
    return [U.load_object(None,row['component']) for row in p.get('targets',[])]

def candidate(p,row):
    return p['destination']+'/'+row.get('candidate','MI_CliffFront')


def verify(p,baseline):
    world=O.observe(U,N);normal=copy.deepcopy(world)
    if p['stage'] in ['PREVIEW','SAVED']:
        for item in p['targets']:
            row=normal['actors'][item['actor']]['components'][item['component']]
            path=candidate(p,item)
            S.require(row['materials']==[path+'.'+path.rsplit('/',1)[1]]*len(item['materials']),'Only declared cliff materials')
            prior=baseline['actors'][item['actor']]['components'][item['component']]
            for key in ['materials','override_materials']:row[key]=prior[key]
    S.compare_world(normal,baseline,N.C);return world


def main(mode,run_id,profile_path=None):
    profile_path=Path(profile_path) if profile_path else PROFILE
    if mode.startswith('MOTION_'):return B.module('_limestone_motion','cliff_material_motion.py').main(mode[7:],run_id,profile_path)
    S.require(mode in ['INSPECT','BUILD','PREVIEW','REFINE','RESTORE','PURGE_REJECTED','SAVE','AUDIT','COST_BEACH','COST_CLOSE','CLOSE'] and re.fullmatch('[a-z0-9-]{1,80}',run_id),'Fixed material operation')
    profile=S.read(profile_path)
    out=Path(profile.get('native_evidence_storage_root',str(ROOT/'gates/mcp')))/run_id;S.require(not out.exists(),'Fresh evidence');out.mkdir(parents=True)
    r=dict(result='FAIL',mode=mode,pid=os.getpid(),AAA_accepted=False)
    try:
        p=S.read(profile_path);base=ROOT/p['baseline'];baseline=json.loads(gzip.decompress((base/'world-after.json.gz').read_bytes()));pins=S.read(base/'result.json')['packages']
        if mode in ['SAVE','RESTORE','CLOSE']:S.require(not p.get('active_control'),'Restore diagnostic renderer settings first')
        packages=A.packages();expected=p.get('saved_packages',pins)
        S.require(all(packages.get(k)==v for k,v in expected.items()),'Protected saved content unchanged')
        additions=set(packages)-set(pins);prefix=p['destination'][len('/Game/'):]
        S.require(all(k.startswith(prefix+'/') for k in additions),'Only declared material assets')
        level=U.get_editor_subsystem(U.LevelEditorSubsystem);S.require(N.world(U).get_outermost().get_path_name()==S.MAP and not level.is_in_play_in_editor(),'Saved production map without PIE')
        S.require(set(O.dirty_package_names(U))<=({S.MAP} if p['stage']=='PREVIEW' else set()),'Only material preview dirt')
        before=verify(p,baseline);F.world_file(out/'world-before.json.gz',before)
        if mode=='INSPECT':
            S.require(p['stage'] in ['DEFINED','BUILT'],'Fresh material continuation');prior_stage=p['stage']
            level.editor_set_game_view(True)
            p['targets']=[]
            for ap,a in before['actors'].items():
                for cp,c in a.get('components',{}).items():
                    if p.get('component_filter') and cp not in p['component_filter']:continue
                    mapping=p.get('input_material_mapping',{p.get('input_material',OLD):'MI_CliffFront'})
                    if c.get('observable_render_eligible') and c.get('materials') and c['materials'][0] in mapping and all(m==c['materials'][0] for m in c['materials']):
                        obj=U.load_object(None,cp);S.require(obj is not None,'Live cliff component')
                        p['targets'].append(dict(actor=ap,component=cp,mesh=c['mesh'],materials=c['materials'],overrides=c['override_materials'],candidate=mapping[c['materials'][0]]))
            S.require(len(p['targets'])>=p.get('minimum_targets',2),'Declared material coverage');r['targets']=p['targets']
            if p.get('inspect_parent_graph'):
                parent=U.load_asset(p['input_material']).get_editor_property('parent')
                r['parent_graph']=dict(path=parent.get_path_name(),custom=[dict(name=n.get_name(),description=n.get_editor_property('description'),code=n.get_editor_property('code')) for n in U.MaterialEditingLibrary.get_material_expressions(parent) if isinstance(n,U.MaterialExpressionCustom)])
            if p.get('builder_inspection'):
                r['inputs']=B.module('_finish_material_inspect',p['builder']).inspect(p,S,F)
            p['stage']='BUILT' if prior_stage=='BUILT' else 'INSPECTED'
        elif mode=='BUILD':
            S.require(p['stage']=='INSPECTED','Inspect first')
            r['material']=B.module('_finish_material_build',p.get('builder','build_limestone_material.py')).main(p,S,F);p['stage']='BUILT'
        elif mode=='PREVIEW':
            S.require(p['stage']=='BUILT','Compiled material required')
            for c,item in zip(targets(p),p['targets']):
                material=U.load_asset(candidate(p,item));S.require(material,'Built candidate material')
                c.modify()
                for i in range(c.get_num_materials()):c.set_material(i,material)
            p.update(stage='PREVIEW',reviews=p['reviews']+1);level.editor_set_game_view(True)
        elif mode=='REFINE':
            S.require(p['stage']=='PREVIEW' and p.get('refinement'),'Declared material preview refinement')
            r['refinement']=B.module('_finish_material_refine',p['builder']).refine(p,S,F);p['reviews']+=1
        elif mode=='RESTORE':
            S.require(p['stage']=='PREVIEW','Existing material comparison')
            for c,item in zip(targets(p),p['targets']):
                c.modify();c.set_editor_property('override_materials',[U.load_asset(v) if v else None for v in item['overrides']])
            p['stage']='RESTORED';S.require(level.save_current_level(),'Restore saved bindings');p['saved_packages']=A.packages()
        elif mode=='PURGE_REJECTED':
            S.require(p['stage']=='RESTORED' and not p.get('visual_improved'),'Restored rejected material only')
            proof=S.read(ROOT/p['rejected_backup']);S.require(S.sha(ROOT/proof['archive'])==proof['sha256'],'Verified native rollback archive')
            names=[p['destination']+'/'+n for n in ['MI_CliffFront','M_CliffFront']]
            S.require(set(U.EditorAssetLibrary.list_assets(p['destination'],True,False))==set(n+'.'+n.rsplit('/',1)[1] for n in names),'Exactly two trial assets')
            for name in names:
                key=name[len('/Game/'):]+'.uasset';row=next(v for v in proof['files'] if v['path']=='unreal/SeaplaneVR/Content/'+key)
                S.require(packages[key]==row['sha256'],'Exact archived trial asset')
                refs=U.EditorAssetLibrary.find_package_referencers_for_asset(name,True)
                S.require(all(str(v).startswith(p['destination']+'/') for v in refs),'No external trial references: '+str(refs))
            for name in names:S.require(U.EditorAssetLibrary.delete_asset(name),'Remove rejected unbound material')
            p.update(stage='PURGED',saved_packages=A.packages())
        elif mode.startswith('COST_'):
            return B.module('_limestone_cost','cliff_material_cost.py').main(mode[5:].lower(),run_id,p,baseline,out)
        elif mode=='SAVE':
            accepted=p.get('visual_improved',False)
            if p.get('performance_only'):
                cost=S.read(ROOT/p['cost_evidence'])
                S.require(p.get('visual_preserved') and set(cost['views'])=={'beach','close'},'Optimization requires preserved visuals and both timing views')
                pairs=[v['candidate_minus_previous_median'] for v in cost['views'].values()]
                S.require(all(len(v)==3 and all(row['GPUTime']<0 for row in v) for v in pairs),'All six paired measurements must improve for performance-only acceptance')
                accepted=True
            S.require(p['stage']=='PREVIEW' and accepted and p.get('cost_verified'),'Reviewed appearance and cost evidence required');S.require(level.save_current_level(),'Save reviewed material');p.update(stage='SAVED',saved_packages=A.packages(),save_pid=os.getpid())
        elif mode=='AUDIT':
            S.require(p['stage']=='SAVED' and p['save_pid']!=os.getpid(),'Fresh saved review');level.editor_set_game_view(True)
            U.log('CLIFF_MATERIAL_BUILD_VALIDITY_BEGIN '+run_id);U.SystemLibrary.execute_console_command(N.world(U),'DumpUnbuiltLightInteractions');U.log('CLIFF_MATERIAL_BUILD_VALIDITY_END '+run_id)
        elif mode=='CLOSE':S.require(not O.dirty_package_names(U),'Save or restore before close')
        after=verify(p,baseline);F.world_file(out/'world-after.json.gz',after);F.write(profile_path,p)
        r.update(result='CLIFF_MATERIAL_'+mode+'_PASS',packages=A.packages(),actors=len(after['actors']),dirty=O.dirty_package_names(U),stage=p['stage'])
        if mode=='CLOSE':U.SystemLibrary.execute_console_command(N.world(U),'QUIT_EDITOR')
    except Exception as e:r.update(error=str(e),traceback=traceback.format_exc())
    F.write(out/'result.json',r);S.require(r['result']!='FAIL',r.get('error','Material operation failed'))
    return json.dumps(dict(result=r['result'],receipt=str(out/'result.json'),pid=os.getpid()))
