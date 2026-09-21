"""Save one reviewed water binding in the existing canonical map, preserving rollback."""
from pathlib import Path
import json,gzip,copy,re
H=Path(__file__).parent
def norm(x):return json.loads(re.sub(r'0x[0-9A-Fa-f]+','ADDR',json.dumps(x)))
def main(N,s,observe):
 U=N.U;V=N.module('make_navigation_scene');W=N.module('new_island_water_native');content=N.ROOT/'unreal/SeaplaneVR/Content';destination=N.MAP;file=content/(destination[6:]+'.umap');built=content/(destination[6:]+'_BuiltData.uasset')
 assert s['field']=='CoherentShallows18' and not (H/'production-manifest.json').exists()
 expected=copy.deepcopy(s['before']);component=s['targets']['water'];actor=U.find_object(None,component).get_owner().get_path_name();row=expected['actors'][actor]['components'][component];candidate=json.loads((H.with_name('shallow-transmission-v001')/'fields-manifest.json').read_text())['candidates']['CoherentShallows18']
 for key in ('materials','override_materials'):row[key]=[candidate['material']]
 V.C.equal(norm(s['after']),norm(expected),'Only reviewed water material binding differs from AAA75')
 sig,graph=W.graph_proof(N,U.load_asset(candidate['parent']));assert sig==candidate['signature'];V.C.equal(graph,candidate['graph'],'Selected graph exact before save')
 for source,name in [(file,'JourneyBeforeCoherentWater81.umap.rollback'),(built,'BuiltDataBeforeCoherentWater81.uasset.rollback')]:
  target=H/name;assert not target.exists();target.write_bytes(source.read_bytes());assert N.sha(target)==N.sha(source)
 prior=N.sha(file);built_hash=N.sha(built);c=U.find_object(None,component);c.get_owner().modify();c.modify();c.set_material(0,U.load_asset(candidate['material']));world=U.get_editor_subsystem(U.UnrealEditorSubsystem).get_editor_world()
 assert U.EditorLoadingAndSavingUtils.save_map(world,destination)
 assert U.EditorLoadingAndSavingUtils.load_map(destination)
 actual=observe();V.C.equal(norm(actual),norm(expected),'Saved/reopened607actor world differs only in water binding');assert len(actual['actors'])==607;assert N.sha(built)==built_hash;N.clean_world()
 s.update(before=actual,after=copy.deepcopy(actual),map_sha=N.sha(file),promoted=True)
 (H/'production-world.json.gz').write_bytes(gzip.compress(json.dumps(actual).encode(),mtime=0))
 result=dict(result='COHERENT_WATER_PRODUCTION_SAVED_REOPENED',map=destination,map_sha256=N.sha(file),prior_map_sha256=prior,built_data=destination+'_BuiltData',built_data_sha256=built_hash,actors=607,water='CoherentShallows18',changed_component=component,whole_goal_accepted=False,scope='Same-map save of one reviewed binding; BuiltData bytes preserved. Fresh owner and packaged reflection/startup review remain required.')
 N.write(H/'production-manifest.json',result);return result
