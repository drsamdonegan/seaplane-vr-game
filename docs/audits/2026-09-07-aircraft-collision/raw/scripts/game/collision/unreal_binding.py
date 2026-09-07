"""Serial MCP: inspect/save/audit only the production aircraft collision reference."""
from pathlib import Path
import hashlib, importlib.util, json, os, re, shutil, traceback
import unreal as U
ROOT=Path(__file__).absolute().parents[3]
SCOPE=ROOT/'gates/p3-aircraft-collision'
DATA='/Game/SeaplaneVR/Fixtures/Journey/DA_JourneyFixtureAircraft'
MESH='/Game/SeaplaneVR/Aircraft/Journey/Traversal_V1/SM_S21_CockpitTraversal'
KEY=DATA[6:]+'.uasset'

def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def write(p,v):Path(p).write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def module(name,path):
    spec=importlib.util.spec_from_file_location(name,ROOT/path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m

def main(mode,run_id):
    assert mode in ('PREFLIGHT','APPLY','AUDIT')
    assert re.fullmatch(r'p3-aircraft-collision-(preflight|apply|audit)-[1-3]',run_id)
    run=ROOT/'gates/mcp'/run_id;run.mkdir(parents=True,exist_ok=False)
    r=dict(schema='aircraft-collision-binding-v1',mode=mode,run_id=run_id,pid=os.getpid(),result='FAIL',
        script_sha256=sha(__file__),mutation_started=False,acceptance_eligible=False)
    try:
        C=module('_collision_files','scripts/game/audit_gangway_pose_fixture.py')
        N=module('_collision_world','scripts/game/make_navigation_scene.py')
        D=module('_collision_data','scripts/game/mass_properties/unreal_mass.py')
        T=module('_collision_traversal','scripts/game/import_journey_traversal.py')
        assert os.path.normcase(os.path.abspath(U.Paths.project_dir()))==os.path.normcase(os.path.abspath(ROOT/'unreal/SeaplaneVR')),'Wrong loaded project'
        N.clean(U);assert N.world(U).get_outermost().get_path_name()==C.PRODUCTION
        assert not U.get_editor_subsystem(U.LevelEditorSubsystem).is_in_play_in_editor()
        before=C.files();write(run/'content-before.json',before)
        baseline=read(ROOT/C.BASELINE)['content_after']
        if mode=='AUDIT':baseline=read(ROOT/'gates/mcp/p3-aircraft-collision-apply-1/baseline.json')['content_after']
        assert before==baseline,'Saved baseline differs'
        data=U.load_asset(DATA);mesh=U.load_asset(MESH)
        assert isinstance(data,U.SeaplaneAircraftDataAsset) and isinstance(mesh,U.StaticMesh)
        assert before[MESH[6:]+'.uasset']=='4216b5fe5338da673535f86f2ad10b21596e32e80bf34523662eb0b68ce5ba13'
        runtime,expected,pins=T.contract.validate()
        T.common.FBX=str(T.contract.SOURCE/runtime['traversal_fbx']['path'])
        r['native_mesh']=T.verify(mesh,expected)
        prior=D.design(data);write(run/'data-before.json',prior)
        old_mesh=data.get_editor_property('physics_collision_mesh')
        r['before_mesh']=old_mesh.get_path_name() if old_mesh else None
        assert old_mesh==(mesh if mode=='AUDIT' else None),'Unexpected collision binding'
        assert prior['mass_kg']==1400 and prior['mass_properties']['enabled']
        if mode=='APPLY':
            assert run_id=='p3-aircraft-collision-apply-1'
            assert read(ROOT/'gates/mcp/p3-aircraft-collision-preflight-2/result.json')['result']=='VERIFIED'
            assert read(SCOPE/'focused-1/verification.json')['result']=='PASS','Native geometry/contact test must pass first'
            shutil.copy2(C.CONTENT/KEY,run/'DA_JourneyFixtureAircraft.before.uasset')
            r['mutation_started']=True;data.set_editor_property('physics_collision_mesh',mesh)
            assert U.EditorAssetLibrary.save_loaded_asset(data,False),'Explicit DataAsset save failed'
        after_design=D.design(data);write(run/'data-after.json',after_design)
        assert {k:v for k,v in prior.items() if k!='physics_collision_mesh'}=={k:v for k,v in after_design.items() if k!='physics_collision_mesh'}
        current=data.get_editor_property('physics_collision_mesh')
        assert current==(None if mode=='PREFLIGHT' else mesh)
        r['after_mesh']=current.get_path_name() if current else None
        after=C.files();write(run/'content-after.json',after)
        changed={k for k in before.keys()|after.keys() if before.get(k)!=after.get(k)}
        assert changed==({KEY} if mode=='APPLY' else set()),'Unexpected Content change'
        N.clean(U)
        write(run/'baseline.json',{'content_after':after})
        r.update(result='SAVED_VERIFIED' if mode=='APPLY' else 'VERIFIED',content_count=len(after),
            changed=sorted(changed),asset_sha256=after[KEY],other_data_unchanged=True,
            limits='Saved contact representation only; existing query mesh retains coarse approximations and neutral surfaces. Dynamic berth, route, flight, packaging and device acceptance are separate.')
    except Exception as e:r.update(error=str(e),traceback=traceback.format_exc())
    write(run/'result.json',r)
    assert r['result']!='FAIL',r.get('error','Collision binding failed')+'; '+str(run/'result.json')
    return json.dumps(r)
