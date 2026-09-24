"""Save the reviewed complete candidate, retain exact rollback, then reopen and verify."""
from pathlib import Path
import json,gzip,copy,runpy
def run(N,s,H,out,observe,verify):
 U=N.U;P=H.with_name('camp-detail-v003');read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
 assert s['selected']=='BeachRemesh01' and not s.get('motion',{}).get('active') and not (H/'production-manifest.json').exists()
 assert read(H/'visual-review.json')['decision']=='retain_working_revision'
 assert read(H/'berth-BeachRemesh01.json')['result']=='EDITOR_BERTH_ENVELOPE_CLEAR'
 assert read(H/'cost-summary.json')['result']=='BEACH_REMESH1_MONO_ABAB_COST_RECORDED'
 assert read(H/'preservation.json')['result']=='INTEGRATED_PRESERVATION_PASS'
 runpy.run_path(str(H/'candidate-native.py'))['scope'](N,s,H,observe());verify()
 file=N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap';backup=H/'JourneyBeforeBeachRemesh.umap.rollback';assert not backup.exists();backup.write_bytes(file.read_bytes());assert N.sha(backup)==read(P/'production-manifest.json')['map_sha256']
 level=U.get_editor_subsystem(U.LevelEditorSubsystem);assert level.save_current_level();s['map_sha']=N.sha(file);assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);verify();N.clean_world()
 (H/'production-world.json.gz').write_bytes(gzip.compress(json.dumps(observe()).encode(),mtime=0));packages={}
 for folder in ('BeachRemesh_V1Trial','BeachRemeshWater_V1Trial'):
  for f in (N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Islands/Island02'/folder).glob('*.uasset'):packages[f.relative_to(N.ROOT).as_posix()]=N.sha(f)
 assert len(packages)==9
 built=N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1_BuiltData.uasset';assert N.sha(built)==read(P/'production-manifest.json')['built_data_sha256']
 r=dict(result='BEACH_REMESH1_PRODUCTION_SAVED_REOPENED',map=N.MAP,map_sha256=s['map_sha'],built_data_sha256=N.sha(built),built_data='/Game/SeaplaneVR/Maps/L_IslandJourney_V1_BuiltData',actors=625,mesh=read(H/'native-import.json')['mesh'],water=read(H/'water-manifest.json')['material'],packages=packages,source=read(H/'source-manifest.json'),package_pending=True,whole_goal_accepted=False)
 N.write(H/'production-manifest.json',r);s.update(before=copy.deepcopy(s['after']),selected='Original',saved=True);return r
