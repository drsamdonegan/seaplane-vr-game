"""Serial Unreal MCP: measured two-float displacement correction on the shared aircraft data."""
from pathlib import Path
import hashlib,importlib.util,json,os,re,shutil,struct,traceback
import unreal as U
ROOT=Path(__file__).absolute().parents[3]
PROFILE="docs/vr/hydrodynamics-v2.json"
KEY="SeaplaneVR/Fixtures/Journey/DA_JourneyFixtureAircraft.uasset"
APPLY="p3-float-volume-apply-1"
PREFLIGHT="p3-float-volume-preflight-1"
def read(p):return json.loads(Path(p).read_text(encoding="utf-8-sig"))
def write(p,v):Path(p).write_bytes((json.dumps(v,indent=2)+"\n").encode("utf-8"))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def module(name,path):
 s=importlib.util.spec_from_file_location(name,ROOT/path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def main(mode,run_id):
 assert mode in ("PREFLIGHT","APPLY","AUDIT") and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,69}",run_id)
 out=ROOT/"gates/mcp"/run_id;out.mkdir(exist_ok=False)
 r={"schema":"aircraft-float-volume-v2","run_id":run_id,"mode":mode,"pid":os.getpid(),"result":"FAIL","mutation_started":False,"whole_game_acceptance":False,"script_sha256":sha(__file__),"profile_sha256":sha(ROOT/PROFILE)}
 try:
  C=module("_float_base","scripts/game/audit_gangway_pose_fixture.py")
  N=module("_float_navigation","scripts/game/make_navigation_scene.py")
  O=module("_float_world","scripts/game/assign_production_cockpit.py")
  M=module("_float_design","scripts/game/mass_properties/unreal_mass.py")
  N.clean(U);assert Path(U.Paths.project_dir()).resolve()==(ROOT/"unreal/SeaplaneVR").resolve()
  assert N.world(U).get_outermost().get_path_name()==C.PRODUCTION
  before=C.files();write(out/"content-before.json",before)
  baseline=read(ROOT/"gates/mcp"/APPLY/"content-after.json") if mode=="AUDIT" else read(ROOT/"docs/audits/2026-09-07-aircraft-balance/baseline.json")["content_after"]
  assert before==baseline,"Saved Content differs"
  profile=read(ROOT/PROFILE);assert profile["version"]==2
  data=U.load_asset(profile["asset"]);assert isinstance(data,U.SeaplaneAircraftDataAsset)
  old=M.design(data);write(out/"data-before.json",old)
  assert len(old["water_panels"])==10 and old["mass_properties"]["enabled"]
  wanted=[]
  for index,name,y in ((8,"FloatL",-4.4),(9,"FloatR",4.4)):
   panel=old["water_panels"][index];assert abs(panel["offset_m"][1]-y)<1e-6
   wanted.append(struct.unpack("f",struct.pack("f",profile["float_volume_m3"][name]))[0])
  if mode!="AUDIT":
   assert before[KEY]==profile["before_sha256"]
   assert all(abs(old["water_panels"][i]["volume_m3"]-.08)<1e-8 for i in (8,9))
  if mode=="APPLY":
   assert run_id==APPLY and read(ROOT/"gates/mcp"/PREFLIGHT/"result.json")["result"]=="VERIFIED"
   assert old==read(ROOT/"gates/mcp"/PREFLIGHT/"data-before.json")
   shutil.copy2(C.CONTENT/KEY,out/"DA_JourneyFixtureAircraft.before.uasset")
   panels=list(data.get_editor_property("water_panels"))
   for i,volume in zip((8,9),wanted):panels[i].set_editor_property("volume_m3",volume)
   r["mutation_started"]=True;data.set_editor_property("water_panels",panels)
   assert U.EditorAssetLibrary.save_loaded_asset(data,False),"DataAsset save failed"
  new=M.design(data);write(out/"data-after.json",new)
  expected=json.loads(json.dumps(old))
  if mode!="PREFLIGHT":
   for i,volume in zip((8,9),wanted):expected["water_panels"][i]["volume_m3"]=volume
  assert new==expected,"Unexpected aircraft data change"
  worlds=dict(C.WORLDS)
  worlds["/Game/SeaplaneVR/Maps/L_JourneyRecoveryFixture"]="docs/audits/2026-09-07-tachometer/raw/gates/mcp/p3-tachometer-audit-1/L_JourneyRecoveryFixture.after.json"
  r["worlds"]={}
  for path,world_baseline in worlds.items():
   if N.world(U).get_outermost().get_path_name()!=path:assert U.EditorLoadingAndSavingUtils.load_map(path)
   N.clean(U);observation=O.observe(U,N);N.C.equal(observation,read(ROOT/world_baseline),"Unchanged saved world "+path)
   planes=list(U.GameplayStatics.get_all_actors_of_class(N.world(U),U.SeaplaneJourneyAircraft))
   assert len(planes)==1 and planes[0].get_editor_property("data")==data
   write(out/(path.rsplit("/",1)[1]+".json"),observation);r["worlds"][path]=True
  assert U.EditorLoadingAndSavingUtils.load_map(C.PRODUCTION);N.clean(U)
  after=C.files();write(out/"content-after.json",after)
  assert {k:v for k,v in before.items() if k!=KEY}=={k:v for k,v in after.items() if k!=KEY}
  if mode!="APPLY":assert before==after
  r.update(result="VERIFIED",content_count=len(after),data_before_sha256=before[KEY],data_after_sha256=after[KEY],hydrodynamics_version=2,applied_float_volume_m3=[new["water_panels"][i]["volume_m3"] for i in (8,9)],protected_unchanged=True)
 except Exception as e:r.update(error=str(e),traceback=traceback.format_exc())
 write(out/"result.json",r);return json.dumps(r)
