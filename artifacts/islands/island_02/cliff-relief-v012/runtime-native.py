"""Cost/motion on the exact V12 two-section preview, restoring it afterwards."""
from pathlib import Path
import importlib.util,json,math,os
H=Path(__file__).parent;BASE=Path('D:/SeaplaneVR-Authoring/new-island/art-native')
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def main(N,mode,run_id):
    spec=importlib.util.spec_from_file_location('_relief12_runtime',H/'cost-motion-runner.py');C=importlib.util.module_from_spec(spec);spec.loader.exec_module(C);U=N.U
    if mode in ('STATUS','CANCEL'):
        s=getattr(U,C.KEY,{});assert s and s['out'].name==run_id
        if mode=='CANCEL' and s['active']:s['finish']('Explicit cancellation')
        return json.dumps(dict(active=s['active'],result=s['receipt']['result'],receipt=str(s['out']/'result.json')))
    allowed={'COST_FLANK':'aaa03-relief12-cost-flank-1','COST_WIDE':'aaa03-relief12-cost-wide-1','MOTION_START':'aaa03-relief12-motion-1'}
    assert allowed[mode]==run_id and not getattr(U,C.KEY,{}).get('active')
    world=N.clean_world(False);parent=getattr(U,'_island02_cliff_relief_v12',None)
    assert parent and parent['pid']==os.getpid()
    C.N.C.equal(C.O.observe(U,C.N),parent['after'],'Exact V12 preview before runtime diagnostics')
    assert N.packages()==parent['packages']
    q=read(H/'native-config.json');terrain=read(N.ROOT/q['terrain']);export=read(H/'export-manifest.json')
    assert N.sha(H/'DriftwoodCove_CliffRelief.blend')==export['source_sha256']
    bindings=[];actors=U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors()
    for row in export['meshes']:
        found=[a for a in actors if isinstance(a,U.StaticMeshActor) and a.get_actor_label()=='Island02_'+row['name']];assert len(found)==1
        c=found[0].static_mesh_component
        old=q['native_directory']+'/'+row['native_name']+'.'+row['native_name'];new=terrain['native_directory']+'/'+row['name']+'.'+row['name']
        assert c.static_mesh.get_path_name()==old
        bindings.append(dict(component=c.get_path_name(),old=old,new=new))
    assert len(bindings)==2
    def camera(pos,target):
        a=N.local_world(terrain,pos);d=N.local_world(terrain,target)-a
        return dict(location_cm=N.xyz(a),rotation_deg=[math.degrees(math.atan2(d.z,math.hypot(d.x,d.y))),math.degrees(math.atan2(d.y,d.x)),0])
    v=q['camera_overrides']['shore_flank' if mode=='COST_FLANK' else 'whole_lagoon'];motion=mode=='MOTION_START'
    cameras=dict(pier=camera([18,175,2],[55,169,6]),boarding=camera([18,201,2],[53,193,6])) if motion else dict(pier=camera(v['position'],v['target']))
    config=dict(views=cameras,bindings=bindings,orders=dict(START_PIER=['baseline','candidate','candidate','baseline','baseline','candidate']))
    if motion:config['motion_geometry']='candidate'
    out=BASE/run_id;out.mkdir(exist_ok=False);(out/'executed-helper.py').write_bytes(Path(__file__).read_bytes());(out/'executed-runner.py').write_bytes((H/'cost-motion-runner.py').read_bytes())
    before=C.O.observe(U,C.N);C.F.world_file(out/'world-before.json.gz',before)
    r=dict(result='FAIL',mode=mode,pid=os.getpid(),helper_sha256=N.sha(Path(__file__)),geometry_meanings=dict(baseline='Canonical V35 meshes; same material overrides, lighting and world',candidate='V12 shared angular fracture planes with correlated bedding; same material overrides, lighting and world'),bindings=bindings,camera_definition=cameras,source_sha256=export['source_sha256'])
    return C.start('START_MOTION' if motion else 'START_PIER',run_id,out,r,config,world,U.get_editor_subsystem(U.LevelEditorSubsystem),[],before,C.A.packages())
