"""Finite matched ground cost / motion diagnostic using retained project runner."""
from pathlib import Path
import json,math,os
HERE=Path(__file__).parent
BASE=Path('D:/SeaplaneVR-Authoring/new-island/art-native')
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def main(N,mode,run_id):
    C=N.module('shore_cost_motion');U=N.U
    if mode in ('STATUS','CANCEL'):
        s=getattr(U,C.KEY,{});assert s and s['out'].name==run_id
        if mode=='CANCEL' and s['active']:s['finish']('Explicit cancellation')
        return json.dumps(dict(active=s['active'],result=s['receipt']['result'],receipt=str(s['out']/'result.json')))
    assert {'COST_START':'aaa05-ground-coverage-cost-1','MOTION_START':'aaa05-ground-coverage-motion-1'}[mode]==run_id
    assert not getattr(U,C.KEY,{}).get('active');world=N.clean_world();q=read(HERE/'config.json');terrain=read(N.ROOT/q['terrain'])
    assert N.sha(N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap')==q['expected_map_sha256']
    inspected=read(BASE/'aaa05-ground-shape-inspect-1/result.json');assert inspected['pid']==os.getpid() and inspected['result']=='CURRENT_GROUND_NATIVE_INSPECTED'
    target=read(BASE/'aaa05-ground-coverage-prepare-1/result.json');assert target['result']=='GROUND_COVERAGE_PREPARED_UNBOUND'
    for folder in ('aaa05-ground-shape-prepare-1','aaa05-ground-coverage-prepare-1'):
        for path,digest in read(BASE/folder/'result.json')['packages'].items():assert N.sha(N.ROOT/'unreal/SeaplaneVR/Content'/path)==digest
    components=[];slots={};old='/Game/SeaplaneVR/Islands/Island02/Surface_V8/MI_Island02_RockyRidge.MI_Island02_RockyRidge'
    for row in read(BASE/'aaa05-ground-shape-inspect-1/ground-bindings.json'):
        c=U.load_object(None,row['component']);assert c.get_material(2).get_path_name()==old;components.append(c);slots[c.get_path_name()]=2
    assert len(components)==17
    def camera(pos,target):
        a=N.local_world(terrain,pos);d=N.local_world(terrain,target)-a
        return dict(location_cm=N.xyz(a),rotation_deg=[math.degrees(math.atan2(d.z,math.hypot(d.x,d.y))),math.degrees(math.atan2(d.y,d.x)),0])
    motion=mode=='MOTION_START';v=read(N.ROOT/'scripts/game/new_island_art_views.json')['views']['whole_island']
    views=dict(pier=camera([-11.94842693999172,140.04260879449666,57.0871533203125],[-44.14214389081275,83.57523247072525,37.0871533203125]),boarding=camera([-36,132,56],[-44.14214389081275,83.57523247072525,37.0871533203125])) if motion else dict(pier=camera(v['position'],v['target']))
    spec=dict(views=views,corrected_material=old,previous_material=target['candidate'],material_slots=slots,orders=dict(START_PIER=['previous','corrected','corrected','previous','previous','corrected']))
    if motion:spec['motion_material']='previous'
    out=BASE/run_id;out.mkdir(exist_ok=False);before=C.O.observe(U,C.N);C.F.world_file(out/'world-before.json.gz',before)
    r=dict(result='FAIL',mode=mode,pid=os.getpid(),helper_sha256=N.sha(Path(__file__)),material_meanings=dict(corrected='saved SurfaceV8',previous='GroundCoverageV1 with current-shape atlas'),scope='Limited mono editor motion/cost; no flight/physics/stereo/headset acceptance')
    return C.start('START_MOTION' if motion else 'START_PIER',run_id,out,r,spec,world,U.get_editor_subsystem(U.LevelEditorSubsystem),components,before,C.A.packages())
