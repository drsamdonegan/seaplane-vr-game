"""Measured spawn support after the coherent cove reduction; no flight/controls edits."""
from pathlib import Path
import copy,gzip,json,os,traceback
import unreal as U
ROOT=Path(__file__).resolve().parents[2]


def main(B,mode,run_id):
    S,N,O,F,A=B.S,B.N,B.O,B.F,B.A
    profile=ROOT/'scripts/game/cosy_journey.json';p=S.read(profile);out=Path(p['native_evidence_storage_root'])/run_id
    S.require(mode in ['INSPECT','SAVE','AUDIT','CLOSE'] and not out.exists(),'Fresh measured journey operation');out.mkdir()
    r=dict(result='FAIL',mode=mode,pid=os.getpid(),AAA_accepted=False)
    try:
        base=Path(p['baseline']);baseline=json.loads(gzip.decompress((base/'world-after.json.gz').read_bytes()));pins=S.read(base/'result.json')['packages']
        level=U.get_editor_subsystem(U.LevelEditorSubsystem);world=N.world(U)
        S.require(world.get_outermost().get_path_name()==S.MAP and not level.is_in_play_in_editor() and not O.dirty_package_names(U),'Clean production editor')
        expected=p.get('saved_packages',pins);S.require(A.packages()==expected,'Exact saved content')
        before=O.observe(U,N);F.world_file(out/'world-before.json.gz',before)
        def verify():
            after=O.observe(U,N);normal=copy.deepcopy(after)
            if p['stage']=='SAVED':
                for row in p['targets']:
                    ap=row['actor'];old=baseline['actors'][ap];now=normal['actors'][ap];wanted=list(old['transform']);wanted[2]=row['new_z_cm']
                    S.require(max(abs(a-b) for a,b in zip(now['transform'],wanted))<.001,'Only measured vertical anchor correction')
                    now['transform']=copy.deepcopy(old['transform'])
                    for cp,c in now['components'].items():
                        for k in ['world_transform','relative_transform']:
                            if k in c:c[k]=copy.deepcopy(old['components'][cp][k])
            S.compare_world(normal,baseline,N.C);return after
        verify();P=F.module('_cosy_spawn_hit','probe_journey_spawn.py')
        actors=list(U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors())
        anchors=[a for a in actors if a.get_actor_label() in ['PlayerStart_Island','Recovery_Shore']];S.require(len(anchors)==2,'Current spawn and recovery anchors')
        def trace(a,raised=False):
            v=a.get_actor_location();start=U.Vector(v.x,v.y,v.z+(50 if raised else 0));end=U.Vector(v.x,v.y,v.z-(500 if raised else 15))
            return P.hit_record(U,U.SystemLibrary.capsule_trace_single_by_profile(world,start,end,30,88,U.Name('Pawn'),False,anchors,U.DrawDebugTrace.NONE,False))
        r['measurements']=[]
        for a in anchors:
            contact=trace(a);floor=trace(a,True);r['measurements'].append(dict(actor=a.get_path_name(),label=a.get_actor_label(),position=P.xyz(a.get_actor_location()),contact=contact,floor=floor))
        if mode=='INSPECT':
            S.require(p['stage']=='DEFINED','Inspect one current layout');p['targets']=[]
            for row in r['measurements']:
                h=row['floor'];S.require(h['blocking_hit'] and not h['initial_overlap'] and h['impact_normal'][2]>.7,'Measured walkable support')
                z=h['location_cm'][2]+2.;S.require(abs(z-row['position'][2])<15,'Small vertical correction only')
                p['targets'].append(dict(actor=row['actor'],old_z_cm=row['position'][2],new_z_cm=z))
            p['stage']='INSPECTED'
        elif mode=='SAVE':
            S.require(p['stage']=='INSPECTED','Measure first')
            for row in p['targets']:
                a=U.load_object(None,row['actor']);v=a.get_actor_location();S.require(abs(v.z-row['old_z_cm'])<.001,'Original anchor unchanged');v.z=row['new_z_cm'];a.modify();a.set_actor_location(v,False,True)
            p['stage']='SAVED';verify();r['after_support']=[trace(a) for a in anchors]
            S.require(all(h['blocking_hit'] and not h['initial_overlap'] and 1<h['distance_cm']<4 and h['impact_normal'][2]>.7 for h in r['after_support']),'Both anchors clear and supported')
            S.require(level.save_current_level(),'Save measured anchors');p.update(save_pid=os.getpid(),saved_packages=A.packages())
        elif mode=='AUDIT':
            S.require(p['stage']=='SAVED' and p['save_pid']!=os.getpid(),'Fresh combined scene required')
            S.require(all(row['contact']['blocking_hit'] and not row['contact']['initial_overlap'] for row in r['measurements']),'Fresh supported spawn and recovery')
            p['fresh_pid']=os.getpid();level.editor_set_game_view(True)
            U.log('COSY_JOURNEY_LIGHTING_BEGIN '+run_id);U.SystemLibrary.execute_console_command(world,'DumpUnbuiltLightInteractions');U.log('COSY_JOURNEY_LIGHTING_END '+run_id)
        if mode in ['SAVE','AUDIT']:
            lagoon=S.read(ROOT/'scripts/game/lagoon_cosy.json');r['routes']=F.module('_cosy_final_routes','lagoon_cosy_support.py').survey(U,lagoon,P,N)
            q=r['routes'];S.require(not any(v['hit']['blocking_hit'] for v in q['sweeps']) and q['continuous_pier_ground'] and q['max_pier_step_cm']<15 and all(v['hit']['blocking_hit'] and -v['hit']['impact_point_cm'][2]>=600 for v in q['depth']),'Combined route/depth contracts')
        after=verify();F.world_file(out/'world-after.json.gz',after);F.write(profile,p);r.update(result='COSY_JOURNEY_'+mode+'_PASS',packages=A.packages(),actors=len(after['actors']),dirty=O.dirty_package_names(U))
        if mode=='CLOSE':U.SystemLibrary.execute_console_command(world,'QUIT_EDITOR')
    except Exception as e:r.update(error=str(e),traceback=traceback.format_exc())
    F.write(out/'result.json',r);return json.dumps(dict(result=r['result'],error=r.get('error'),receipt=str(out/'result.json')))
