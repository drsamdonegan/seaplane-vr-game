"""Save only the reviewed sea-material assignment, then reload exact625world."""
from pathlib import Path
import json,gzip,copy
def run(N,s,H,out,observe,verify):
 U=N.U;P=H.with_name('beach-remesh-integration-v001');read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
 assert s['selected']=='SeaGroups02' and not s.get('motion',{}).get('active') and not (H/'production-manifest.json').exists()
 assert read(H/'visual-review.json')['decision']=='retain_working_revision'
 assert read(H/'cost-summary.json')['result']=='OCEAN_WAVE1_MONO_ABAB_COST_RECORDED'
 assert read(H/'preservation.json')['result']=='INTEGRATED_PRESERVATION_PASS'
 assert read(H/'asset-verification.json')['result']=='OCEAN_WAVE_ASSETS_VERIFIED'
 for run in ('aaa131-aerial-motion-1','aaa131-approach-motion-1'):assert read(H/(run+'-complete.json'))['result']=='OCEAN_WAVE1_MOTION_RESTORED'
 verify();old=read(P/'production-manifest.json');q=read(H/'SeaGroups02.json')
 for name,digest in q['packages'].items():assert N.sha(N.ROOT/name)==digest
 assert N.module('new_island_water_native').graph_proof(N,U.load_asset(q['parent']))[0]==q['signature']
 file=N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap';backup=H/'JourneyBeforeOceanWaves.umap.rollback';assert not backup.exists();backup.write_bytes(file.read_bytes());assert N.sha(backup)==old['map_sha256']
 level=U.get_editor_subsystem(U.LevelEditorSubsystem);assert level.save_current_level();assert U.EditorLoadingAndSavingUtils.load_map(N.MAP)
 N.module('make_navigation_scene').C.equal(observe(),s['after'],'Only sea assignment saved and reopened');N.clean_world()
 built=N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1_BuiltData.uasset';assert N.sha(built)==old['built_data_sha256']
 (H/'production-world.json.gz').write_bytes(gzip.compress(json.dumps(observe()).encode(),mtime=0))
 r=dict(result='OCEAN_WAVE_PRODUCTION_SAVED_REOPENED',map=N.MAP,map_sha256=N.sha(file),built_data_sha256=N.sha(built),built_data=old['built_data'],actors=625,mesh=old['mesh'],water=q['material'],water_graph_signature=q['signature'],packages=q['packages'],prior_production=str(P/'production-manifest.json'),source=old['source'],package_pending=True,whole_goal_accepted=False)
 N.write(H/'production-manifest.json',r);s.update(before=copy.deepcopy(s['after']),selected='Original',saved=True);verify();return r
