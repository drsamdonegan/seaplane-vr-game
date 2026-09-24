"""Inspect and extend the existing submerged HISM groups; preserve original instances."""
from pathlib import Path
import copy,gzip,importlib.util,json,os,re,traceback
import unreal as U
ROOT=Path(__file__).resolve().parents[2]
spec=importlib.util.spec_from_file_location('_dressing_shared',ROOT/'scripts/game/cliff_material_finish.py')
B=importlib.util.module_from_spec(spec);spec.loader.exec_module(B)
A,S,N,O,F=B.A,B.S,B.N,B.O,B.F
PROFILE=ROOT/'scripts/game/shallow_dressing.json'

def transform(row):
    t=U.Transform();t.translation=U.Vector(*row[:3]);t.rotation=U.Quat(*row[3:7]);t.scale3d=U.Vector(*row[7:]);return t

def bind(p,candidate):
    prepared={g['component']:[transform(t) for t in g['original']+(g['additional'] if candidate else [])] for g in p['groups'].values()}
    for g in p['groups'].values():
        c=U.load_object(None,g['component']);c.modify();c.clear_instances()
        rows=g['original']+(g['additional'] if candidate else [])
        c.add_instances(prepared[g['component']],False,False,False)
        S.require(c.get_instance_count()==len(rows),'All declared instances retained')

def verify(p,base):
    now=O.observe(U,N);normal=copy.deepcopy(now)
    for g in p.get('groups',{}).values():
        row=normal['actors'][g['actor']]['components'][g['component']]
        old=base['actors'][g['actor']]['components'][g['component']]
        expected=g['original']+(g['additional'] if p['stage'] in ['PREVIEW','SAVED'] else [])
        actual=row['instance_local_transforms']
        S.require(len(actual)==len(expected),'Exact instance count')
        for t,e in zip(actual,expected):
            S.require(max(abs(a-b) for a,b in zip(t[:3]+t[7:],e[:3]+e[7:]))<.002,'Exact placement and scale')
            S.require(abs(sum(a*b for a,b in zip(t[3:7],e[3:7])))>.999999,'Exact rotation')
        for field in ['instance_count','instance_local_transforms','instance_transforms_sha256']:row[field]=old[field]
    S.compare_world(normal,base,N.C);return now

def main(mode,run_id):
    if mode.startswith('MOTION_'):return B.B.module('_dressing_motion','cliff_material_motion.py').main(mode[7:],run_id,PROFILE,verify)
    S.require(mode in ['INSPECT','SURVEY','PREVIEW','RESTORE','RECOVER_FIRST_GROUP','SAVE','AUDIT','CLOSE','COST_BEACH','COST_CLOSE'] and re.fullmatch('[a-z0-9-]{1,75}',run_id),'Declared seabed dressing operation')
    p=S.read(PROFILE);out=Path(p['native_evidence_storage_root'])/run_id;S.require(not out.exists(),'Fresh evidence');out.mkdir(parents=True)
    r=dict(result='FAIL',mode=mode,pid=os.getpid(),AAA_accepted=False)
    try:
        base=json.loads(gzip.decompress((ROOT/p['baseline']/'world-after.json.gz').read_bytes()));pins=S.read(ROOT/p['baseline']/'result.json')['packages']
        S.require(A.packages()==p.get('saved_packages',pins),'Exact saved content before operation')
        level=U.get_editor_subsystem(U.LevelEditorSubsystem)
        S.require(N.world(U).get_outermost().get_path_name()==S.MAP and not level.is_in_play_in_editor(),'Production world without PIE')
        if mode=='RECOVER_FIRST_GROUP':
            S.require(p['stage']=='INSPECTED' and O.dirty_package_names(U)==[S.MAP],'Exact failed first-group preview')
            failed=S.read(Path(p['native_evidence_storage_root'])/'dressing1-preview-1/result.json')
            S.require(failed['result']=='FAIL' and 'Quat' in failed['error'],'Known transform constructor failure')
            now=O.observe(U,N);F.world_file(out/'failed-world.json.gz',now);normal=copy.deepcopy(now);g=next(iter(p['groups'].values()))
            row=normal['actors'][g['actor']]['components'][g['component']];old=base['actors'][g['actor']]['components'][g['component']]
            S.require(row['instance_count']==0 and row['instance_local_transforms']==[],'Only first group cleared')
            for field in ['instance_count','instance_local_transforms','instance_transforms_sha256']:row[field]=old[field]
            S.compare_world(normal,base,N.C);bind(p,False);S.require(level.save_current_level(),'Restore exact original instance arrays');p['saved_packages']=A.packages()
        S.require(set(O.dirty_package_names(U))<=({S.MAP} if p['stage']=='PREVIEW' else set()),'Only declared map preview dirty')
        F.world_file(out/'world-before.json.gz',verify(p,base))
        if mode=='INSPECT':
            S.require(p['stage']=='DEFINED','Fresh dressing inspection');p['groups']={}
            for ap,a in base['actors'].items():
                if not a.get('label','').startswith('ShallowBenthos_'):continue
                for cp,c in a['components'].items():
                    if 'instance_count' not in c:continue
                    obj=U.load_object(None,cp);mesh=obj.static_mesh
                    S.require(obj.get_collision_enabled()==U.CollisionEnabled.NO_COLLISION and not obj.cast_shadow,'Existing render-only marine groups')
                    S.require(c['world_transform']==[0.,0.,0.,0.,0.,0.,1.,1.,1.,1.],'World-aligned instance owner')
                    p['groups'][mesh.get_name()]=dict(actor=ap,component=cp,mesh=mesh.get_path_name(),materials=c['materials'],bounds=A.I.common.mesh_bounds(mesh),original=c['instance_local_transforms'],additional=[])
            S.require(len(p['groups'])==7 and sum(len(g['original']) for g in p['groups'].values())==p.get('expected_original_instances',86),'Inspected current marine detail')
            p.update(stage='INSPECTED',inspection_pid=os.getpid());r['groups']=p['groups']
        elif mode=='SURVEY':
            S.require(p['stage']=='INSPECTED' and p.get('placement_proof'),'Inspect and plan before native surface survey')
            proof=S.read(ROOT/p['placement_proof']['path']);S.require(S.sha(ROOT/p['placement_proof']['path'])==p['placement_proof']['sha256'],'Pinned planned points')
            Q=B.B.module('_marine_ground_hit','probe_journey_spawn.py');world=N.world(U);r['surface_hits']=[]
            for i,row in enumerate(proof['placements']):
                x,y,z=row['transform'][:3]
                hit=Q.hit_record(U,U.SystemLibrary.line_trace_single_by_profile(world,U.Vector(x,y,10000),U.Vector(x,y,-2000),U.Name('Pawn'),True,[],U.DrawDebugTrace.NONE,False))
                height=hit['impact_point_cm'][2] if hit['blocking_hit'] else None
                valid=height is not None and abs(height-row['ground_centre_cm'])<15 and height<-60
                r['surface_hits'].append(dict(index=i,valid=valid,hit=hit))
            level.editor_set_game_view(True)
        elif mode=='PREVIEW':
            S.require(p['stage']=='INSPECTED' and p['inspection_pid']==os.getpid() and p.get('placement_proof'),'Inspected and grounded additions')
            S.require(S.sha(ROOT/p['placement_proof']['path'])==p['placement_proof']['sha256'],'Pinned native-ground placement proof')
            proof=S.read(ROOT/p['placement_proof']['path'])
            if p.get('native_surface_proof'):
                evidence=p['native_surface_proof'];S.require(S.sha(ROOT/evidence['path'])==evidence['sha256'],'Pinned native ground visibility')
                survey=S.read(ROOT/evidence['path']);S.require(survey['result']=='SHALLOW_DRESSING_SURVEY_PASS','Successful current scene ground survey')
                S.require([row['source_index'] for row in proof['placements']]==[h['index'] for h in survey['surface_hits'] if h['valid']],'Only clear submerged ground retained')
            for name,g in p['groups'].items():S.require(g['additional']==[row['transform'] for row in proof['placements'] if row['mesh']==name],'Exact surveyed additions')
            S.require(0<sum(len(g['additional']) for g in p['groups'].values())<=900,'Bounded marine additions')
            for g in p['groups'].values():
                for t in g['additional']:S.require(t[2]+g['bounds']['max_cm'][2]*t[9]<-30,'Submerged tops outside walking space')
            bind(p,True);p['stage']='PREVIEW';level.editor_set_game_view(True)
        elif mode.startswith('COST_'):
            def binding(name):bind(p,name=='candidate')
            return B.B.module('_dressing_cost','cliff_material_cost.py').main(mode.split('_')[1].lower(),run_id,p,base,out,verify,binding)
        elif mode=='RESTORE':
            S.require(p['stage']=='PREVIEW','Existing dressing preview');bind(p,False);p['stage']='RESTORED'
            S.require(level.save_current_level(),'Save restored original instances');p['saved_packages']=A.packages()
        elif mode=='SAVE':
            S.require(p['stage']=='PREVIEW' and p.get('visual_improved') and p.get('cost_verified'),'Reviewed and measured dressing')
            S.require(level.save_current_level(),'Explicit map save');p.update(stage='SAVED',saved_packages=A.packages(),save_pid=os.getpid())
        elif mode=='AUDIT':
            S.require(p['stage']=='SAVED' and p['save_pid']!=os.getpid(),'Fresh saved scene');level.editor_set_game_view(True)
            U.log('DRESSING_BUILD_VALIDITY_BEGIN '+run_id);U.SystemLibrary.execute_console_command(N.world(U),'DumpUnbuiltLightInteractions');U.log('DRESSING_BUILD_VALIDITY_END '+run_id)
        elif mode=='CLOSE':S.require(not O.dirty_package_names(U),'Save or restore before closing')
        after=verify(p,base);F.world_file(out/'world-after.json.gz',after)
        S.require(A.packages()==p.get('saved_packages',pins),'Exact protected assets after operation')
        r.update(result='SHALLOW_DRESSING_'+mode+'_PASS',packages=A.packages(),actors=len(after['actors']),dirty=O.dirty_package_names(U),stage=p['stage'])
        F.write(PROFILE,p)
        if mode=='CLOSE':U.SystemLibrary.execute_console_command(N.world(U),'QUIT_EDITOR')
    except Exception as e:r.update(error=str(e),traceback=traceback.format_exc())
    F.write(out/'result.json',r);S.require(r['result']!='FAIL',r.get('error','Dressing operation failed'))
    return json.dumps(dict(result=r['result'],receipt=str(out/'result.json'),pid=r['pid']))
