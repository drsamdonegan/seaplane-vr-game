"""Restore the exact pre-promotion map after packaged aerial regression."""
from pathlib import Path
import json,gzip,copy,re
H=Path(__file__).parent
def norm(x):return json.loads(re.sub(r'0x[0-9A-Fa-f]+','ADDR',json.dumps(x)))
def main(N,s,observe):
 U=N.U;V=N.module('make_navigation_scene');content=N.ROOT/'unreal/SeaplaneVR/Content';file=content/(N.MAP[6:]+'.umap');built=content/(N.MAP[6:]+'_BuiltData.uasset')
 prior=json.loads((H/'production-manifest.json').read_text());backup=H/'JourneyBeforeCoherentWater81.umap.rollback';candidate=H/'JourneyRejectedCoherentWater81.umap.rollback'
 assert not candidate.exists() and not (H/'rollback-manifest.json').exists()
 assert N.sha(file)==prior['map_sha256'] and N.sha(backup)==prior['prior_map_sha256'];assert N.sha(built)==prior['built_data_sha256']
 N.clean_world();candidate.write_bytes(file.read_bytes());assert N.sha(candidate)==prior['map_sha256']
 # Unload the test world before restoring its exact saved source, then reload it.
 assert U.EditorLoadingAndSavingUtils.new_blank_map(False)
 U.SystemLibrary.collect_garbage()
 file.write_bytes(backup.read_bytes());assert N.sha(file)==prior['prior_map_sha256']
 assert U.EditorLoadingAndSavingUtils.load_map(N.MAP)
 expected=json.loads(gzip.decompress((H.with_name('coast-finish-v001')/'production-world.json.gz').read_bytes()));actual=observe();V.C.equal(norm(actual),norm(expected),'Prior AAA75 full world restored');N.clean_world()
 assert N.sha(file)==prior['prior_map_sha256'] and N.sha(built)==prior['built_data_sha256']
 s.update(before=actual,after=copy.deepcopy(actual),map_sha=N.sha(file),field='RESTORE')
 r=dict(result='REJECTED_WATER_PRIOR_MAP_RESTORED',map_sha256=N.sha(file),rejected_map_sha256=N.sha(candidate),built_data_sha256=N.sha(built),actors=len(actual['actors']),reason='New rectangular offshore colour boundary in packaged orbit, absent from prior AAA75 orbit. No launcher promotion.',whole_goal_accepted=False)
 N.write(H/'rollback-manifest.json',r);return r
