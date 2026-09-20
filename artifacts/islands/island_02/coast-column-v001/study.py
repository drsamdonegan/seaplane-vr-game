"""Save and reopen a separate working world; never replace the playable map."""
from pathlib import Path
import json,gzip,copy,re,os
H=Path(__file__).parent;MAP='/Game/SeaplaneVR/Islands/Island02/CoastColumn_V1Trial/L_Island02CoastIntegration01'
def norm(w):return json.loads(re.sub(r'0x[0-9A-Fa-f]+','ADDR',json.dumps(w)))
def main(N,s,mode,out,observe):
 U=N.U;V=N.module('make_navigation_scene');world=U.get_editor_subsystem(U.UnrealEditorSubsystem);content=N.ROOT/'unreal/SeaplaneVR/Content';original=N.MAP
 if mode=='SAVE_STUDY':
  assert s.get('water_selected')=='ColumnShelf03' and s.get('shelf');c=U.find_object(None,s['shelf']).static_mesh_component;assert c.get_editor_property('cast_shadow')
  assert not U.EditorAssetLibrary.does_asset_exist(MAP);V.C.equal(norm(observe()),norm(s['after']),'Reviewed working world exact before SaveAs')
  expected=json.loads(json.dumps(s['after']).replace(original,MAP).replace('.L_IslandJourney_V1', '.L_Island02CoastIntegration01'))
  assert U.EditorLoadingAndSavingUtils.save_map(world.get_editor_world(),MAP);assert U.EditorLoadingAndSavingUtils.load_map(MAP);actual=observe();V.C.equal(norm(actual),norm(expected),'Working coast map saved and reopened exact');assert not U.EditorLoadingAndSavingUtils.get_dirty_map_packages() and not U.EditorLoadingAndSavingUtils.get_dirty_content_packages()
  (H/'study-world.json.gz').write_bytes(gzip.compress(json.dumps(actual).encode()));record=dict(result='COAST_WORKING_MAP_SAVED_REOPENED',map=MAP,map_sha256=N.sha(content/(MAP[6:]+'.umap')),world_sha256=N.sha(H/'study-world.json.gz'),actors=len(actual['actors']),mesh='/Game/SeaplaneVR/Islands/Island02/CoastFracture_V1Trial/SM_Island02_CoastShelf03.SM_Island02_CoastShelf03',material='ColumnShelf03',cast_shadow=True,decision='Provisional integrated art scene; exterior oblique clarity and silhouette integration remain open',production_promoted=False,whole_goal_accepted=False);N.write(H/'study-manifest.json',record)
 elif mode=='VERIFY_STUDY':
  record=json.loads((H/'study-manifest.json').read_text());assert N.sha(content/(MAP[6:]+'.umap'))==record['map_sha256'];assert N.sha(H/'study-world.json.gz')==record['world_sha256'];assert U.EditorLoadingAndSavingUtils.load_map(MAP);V.C.equal(norm(observe()),norm(json.loads(gzip.decompress((H/'study-world.json.gz').read_bytes()))),'Fresh saved working coast world exact');assert not U.EditorLoadingAndSavingUtils.get_dirty_map_packages() and not U.EditorLoadingAndSavingUtils.get_dirty_content_packages();record=dict(result='COAST_WORKING_MAP_FRESH_VERIFIED',pid=os.getpid(),map=MAP,map_sha256=record['map_sha256'],actors=record['actors'],whole_goal_accepted=False);N.write(H/'study-fresh.json',record)
 else:raise ValueError(mode)
 assert U.EditorLoadingAndSavingUtils.load_map(original);s.update(after=copy.deepcopy(s['before']),selected='Original');s.pop('shelf',None);V.C.equal(norm(observe()),norm(s['before']),'Production restored after working scene verification');N.clean_world();return record
