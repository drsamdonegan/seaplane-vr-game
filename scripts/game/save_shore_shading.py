"""Save only the two source-matched shore meshes, then discard level rebuild dirt."""
from pathlib import Path
import importlib.util,json,gzip,os
import unreal as U
ROOT=Path(__file__).resolve().parents[2]
def main(mode,run_id):
 spec=importlib.util.spec_from_file_location('_rock_save_shared',ROOT/'scripts/game/water_discontinuity.py');W=importlib.util.module_from_spec(spec);spec.loader.exec_module(W);A,S,N,O,F=W.A,W.S,W.N,W.O,W.F
 out=ROOT/'gates/mcp'/run_id;S.require(not out.exists(),'Preserve evidence');out.mkdir(parents=True)
 base=ROOT/('gates/mcp/rock-normal-save-1' if mode=='CLOSE' else 'gates/mcp/rock-shading-close-1');pins=S.read(base/'result.json')['packages'];world=json.loads(gzip.decompress((base/'world-after.json.gz').read_bytes()))
 S.compare_world(O.observe(U,N),world,N.C);S.require(A.packages()==pins,'Saved packages changed')
 names=['SM_ShoreLedge_01','SM_ShoreBoulder_01'];paths=['/Game/SeaplaneVR/Environment/ShoreRocks_V1/'+n for n in names]
 if mode=='SAVE':
  report=S.read(ROOT/'gates/rock-normal-read/fixed-correspondence.json');S.require(len(report['rows'])==8,'All LODs required')
  for row in report['rows']:S.require(row['position_cm']<.02 and row['normal_component']<.004 and row['tangent_component']<.004 and row['uv']<2e-6 and row['winding_agrees'],'Source correspondence failed')
  S.require(set(O.dirty_package_names(U))<=set(paths)|{S.MAP},'Unrelated dirty assets')
  for path in paths:S.require(U.EditorAssetLibrary.save_loaded_asset(U.load_asset(path),False),'Explicit mesh save failed')
  S.require(U.EditorLoadingAndSavingUtils.load_map(S.MAP),'Discard level rebuild dirt failed')
  current=A.packages();changed={k for k in current if current[k]!=pins.get(k)};S.require(changed=={'SeaplaneVR/Environment/ShoreRocks_V1/'+n+'.uasset' for n in names},'Only two mesh packages may change');pins=current
 S.compare_world(O.observe(U,N),world,N.C);S.require(not O.dirty_package_names(U),'Clean final state required');F.world_file(out/'world-after.json.gz',world)
 r=dict(result='SHORE_SHADING_'+mode+'_PASS',pid=os.getpid(),packages=pins,actors=len(world['actors']),dirty=[]);F.write(out/'result.json',r)
 if mode=='CLOSE':U.SystemLibrary.execute_console_command(N.world(U),'QUIT_EDITOR')
 return json.dumps(dict(result=r['result'],receipt=str(out/'result.json')))
