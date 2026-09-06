"""Serial Unreal MCP authoring of the measured closed buoyancy boundary only."""
from pathlib import Path
import hashlib,importlib.util,json,os,re,shutil,traceback
import unreal as U
ROOT=Path(__file__).absolute().parents[3]
PROFILE='docs/vr/hydrodynamics-v3.json'
KEY='SeaplaneVR/Fixtures/Journey/DA_JourneyFixtureAircraft.uasset'
PREFLIGHT='p3-buoyancy-preflight-1'
APPLY='p3-buoyancy-apply-1'
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def write(p,v):Path(p).write_bytes((json.dumps(v,indent=2)+'\n').encode('utf-8'))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def module(name,path):
 s=importlib.util.spec_from_file_location(name,ROOT/path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def main(mode,run_id):
 assert mode in ('PREFLIGHT','APPLY','AUDIT') and re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]{0,69}',run_id)
 out=ROOT/'gates/mcp'/run_id;out.mkdir(exist_ok=False)
 r=dict(schema='aircraft-buoyancy-geometry-v1',mode=mode,run_id=run_id,pid=os.getpid(),result='FAIL',mutation_started=False,whole_game_acceptance=False,script_sha256=sha(__file__),profile_sha256=sha(ROOT/PROFILE))
 try:
  C=module('_buoyancy_base','scripts/game/audit_gangway_pose_fixture.py')
  N=module('_buoyancy_navigation','scripts/game/make_navigation_scene.py')
  O=module('_buoyancy_world','scripts/game/assign_production_cockpit.py')
  M=module('_buoyancy_design','scripts/game/mass_properties/unreal_mass.py')
  N.clean(U);assert Path(U.Paths.project_dir()).resolve()==(ROOT/'unreal/SeaplaneVR').resolve()
  assert N.world(U).get_outermost().get_path_name()==C.PRODUCTION
  before=C.files();write(out/'content-before.json',before)
  baseline=read(ROOT/'gates/mcp'/APPLY/'content-after.json') if mode=='AUDIT' else read(ROOT/'docs/audits/2026-09-07-mass-flight/baseline.json')['content_after']
  assert before==baseline,'Saved Content baseline mismatch'
  profile=read(ROOT/PROFILE);assert profile['version']==3
  p=ROOT/profile['geometry'];assert sha(p)==profile['geometry_sha256'];g=read(p)
  for path in ('geometry-validation-1','geometry-kernel-1'):
   assert read(ROOT/'gates/p3-hull-hydrostatics'/path/'result.json')['result']=='PASS'
  data=U.load_asset(profile['asset']);assert isinstance(data,U.SeaplaneAircraftDataAsset)
  old=M.design(data);write(out/'data-before.json',old)
  target=dict(buoyancy_geometry_version=1,buoyancy_vertices_m=g['vertices_body_m'],buoyancy_triangles=g['triangles'])
  if mode!='AUDIT':
   assert before[KEY]==profile['before_sha256']
   assert old['buoyancy_geometry_version']==0 and old['buoyancy_vertices_m']==[] and old['buoyancy_triangles']==[]
  if mode=='APPLY':
   assert run_id==APPLY and read(ROOT/'gates/mcp'/PREFLIGHT/'result.json')['result']=='VERIFIED'
   assert old==read(ROOT/'gates/mcp'/PREFLIGHT/'data-before.json')
   shutil.copy2(C.CONTENT/KEY,out/'DA_JourneyFixtureAircraft.before.uasset')
   vectors=[U.Vector(*v) for v in target['buoyancy_vertices_m']]
   triangles=[U.IntVector(*t) for t in target['buoyancy_triangles']]
   assert [[v.x,v.y,v.z] for v in vectors]==target['buoyancy_vertices_m']
   assert [[t.x,t.y,t.z] for t in triangles]==target['buoyancy_triangles']
   r['mutation_started']=True
   data.set_editor_property('buoyancy_vertices_m',vectors)
   data.set_editor_property('buoyancy_triangles',triangles)
   data.set_editor_property('buoyancy_geometry_version',1)
   assert U.EditorAssetLibrary.save_loaded_asset(data,False),'DataAsset save failed'
  new=M.design(data);write(out/'data-after.json',new)
  expected=dict(old)
  if mode!='PREFLIGHT':expected.update(target)
  assert new==expected,'Unexpected aircraft property change'
  worlds=dict(C.WORLDS)
  worlds['/Game/SeaplaneVR/Maps/L_JourneyRecoveryFixture']='docs/audits/2026-09-07-tachometer/raw/gates/mcp/p3-tachometer-audit-1/L_JourneyRecoveryFixture.after.json'
  r['worlds']={}
  for path,world_baseline in worlds.items():
   if N.world(U).get_outermost().get_path_name()!=path:assert U.EditorLoadingAndSavingUtils.load_map(path)
   N.clean(U);observation=O.observe(U,N);N.C.equal(observation,read(ROOT/world_baseline),'Unchanged saved world '+path)
   planes=list(U.GameplayStatics.get_all_actors_of_class(N.world(U),U.SeaplaneJourneyAircraft))
   assert len(planes)==1 and planes[0].get_editor_property('data')==data
   write(out/(path.rsplit('/',1)[1]+'.json'),observation);r['worlds'][path]=True
  assert U.EditorLoadingAndSavingUtils.load_map(C.PRODUCTION);N.clean(U)
  after=C.files();write(out/'content-after.json',after)
  assert {k:v for k,v in before.items() if k!=KEY}=={k:v for k,v in after.items() if k!=KEY}
  if mode!='APPLY':assert before==after
  else:assert before[KEY]!=after[KEY]
  r.update(result='VERIFIED',content_count=len(after),data_before_sha256=before[KEY],data_after_sha256=after[KEY],geometry_version=new['buoyancy_geometry_version'],vertices=len(new['buoyancy_vertices_m']),triangles=len(new['buoyancy_triangles']),protected_unchanged=True)
 except Exception as e:r.update(error=str(e),traceback=traceback.format_exc())
 write(out/'result.json',r);return json.dumps(r)
