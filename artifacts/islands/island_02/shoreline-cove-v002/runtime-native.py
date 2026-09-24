"""Finite paired render cost and water-level camera motion on the exact candidate."""
from pathlib import Path
import importlib.util,json,math,os
H=Path(__file__).parent;OLD=H.with_name('shoreline-cove-v001');BASE=Path('D:/SeaplaneVR-Authoring/new-island/art-native')
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def main(N,mode,run_id):
    spec=importlib.util.spec_from_file_location('_cove_cost_motion',H/'cost-motion-runner.py');C=importlib.util.module_from_spec(spec);spec.loader.exec_module(C);U=N.U
    if mode in ('STATUS','CANCEL'):
        s=getattr(U,C.KEY,{});assert s and s['out'].name==run_id
        if mode=='CANCEL' and s['active']:s['finish']('Explicit cancellation')
        return json.dumps(dict(active=s['active'],result=s['receipt']['result'],receipt=str(s['out']/'result.json')))
    allowed={'COST_FLANK':'aaa04-cove2-cost-flank-1','COST_WIDE':'aaa04-cove2-cost-wide-1','MOTION_START':'aaa04-cove2-motion-1'}
    assert allowed[mode]==run_id and not getattr(U,C.KEY,{}).get('active')
    world=N.clean_world(False);parent=getattr(U,'_island02_shoreline_cove_v1',None);material=getattr(U,'_island02_shore_cove_material_v2',None)
    assert parent and material and parent['pid']==material['pid']==os.getpid() and not material.get('after')
    C.N.C.equal(C.O.observe(U,C.N),parent['depth_preview_after'],'Exact qualified geometry and matching depth before runtime review')
    assert N.packages()==parent['packages']==material['packages']
    for path,digest in read(H/'inputs.json').items():assert N.sha(N.ROOT/path)==digest
    for path,digest in read(OLD/'material-prepared-v2.json')['packages'].items():assert N.sha(N.ROOT/'unreal/SeaplaneVR/Content'/path)==digest
    terrain=read(N.ROOT/read(OLD/'native-config.json')['terrain']);bindings=[]
    for row in material['rows']:
        c=U.load_object(None,row['component']);assert c.get_material(row['slot']).get_path_name()==row['old']
        bindings.append(dict(**row,new='/Game/SeaplaneVR/Islands/Island02/ShorelineCoveTransition_V2/MI_'+row['kind']+'.MI_'+row['kind']))
    assert len(bindings)==52
    def camera(pos,target):
        a=N.local_world(terrain,pos);d=N.local_world(terrain,target)-a
        return dict(location_cm=N.xyz(a),rotation_deg=[math.degrees(math.atan2(d.z,math.hypot(d.x,d.y))),math.degrees(math.atan2(d.y,d.x)),0])
    views=read(OLD/'native-config.json')['camera_overrides'];v=views['shore_flank' if mode=='COST_FLANK' else 'whole_lagoon'];motion=mode=='MOTION_START'
    cameras=dict(pier=camera([18,175,2],[55,169,6]),boarding=camera([18,201,2],[53,193,6])) if motion else dict(pier=camera(v['position'],v['target']))
    config=dict(views=cameras,bindings=bindings,orders=dict(START_PIER=['previous','corrected','corrected','previous','previous','corrected']))
    if motion:config['motion_material']='previous'
    out=BASE/run_id;out.mkdir(exist_ok=False);(out/'executed-helper.py').write_bytes(Path(__file__).read_bytes());(out/'executed-runner.py').write_bytes((H/'cost-motion-runner.py').read_bytes())
    before=C.O.observe(U,C.N);C.F.world_file(out/'world-before.json.gz',before)
    r=dict(result='FAIL',mode=mode,pid=os.getpid(),helper_sha256=N.sha(Path(__file__)),material_meanings=dict(corrected='saved SurfaceV9/ShoreDetailV1/regional ShoreTransitionV1 bindings on candidate geometry/depth',previous='qualified ShorelineCoveTransitionV2 on same geometry/depth'),bindings=bindings,camera_definition=cameras)
    return C.start('START_MOTION' if motion else 'START_PIER',run_id,out,r,config,world,U.get_editor_subsystem(U.LevelEditorSubsystem),[],before,C.A.packages())
