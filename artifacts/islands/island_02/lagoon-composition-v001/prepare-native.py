"""Create the fresh bounded native comparison helper; never applies the preview."""
from pathlib import Path
import json
HERE=Path(__file__).parent
s=(HERE.parent/'inner-face-v003/native-pilot.py').read_text()
s=s.replace("STATE='_island02_inner_face_v3'","STATE='_island02_lagoon_composition_v1'")
s=s.replace("    if mode=='JOIN':\n        import runpy\n        return runpy.run_path(str(Path(__file__).parent/'inspect-native-join.py'))['main'](N,run_id)\n",'')
s=s.replace("'VIEW_BEACH')","'VIEW_BEACH','VIEW_WIDE')").replace("'VIEW_BEACH':'beach_to_water'","'VIEW_BEACH':'beach_to_water','VIEW_WIDE':'whole_lagoon'")
s=s.replace("len(rows)==2","len(rows)==12").replace('mesh_changes=2','mesh_changes=12').replace('Only two declared','Only twelve declared')
s=s.replace('DriftwoodCove_InnerFace.blend','DriftwoodCove_LagoonComposition.blend').replace('INNER_FACE','LAGOON_COMPOSITION')
s=s.replace('Preview two inner cliff sections with faceted masses and unequal beds.','Preview the main lagoon wall as continuous fractured limestone and unequal bedding.')
(HERE/'native-pilot.py').write_text(s)
q=json.loads((HERE.parent/'inner-face-v003/native-config.json').read_text())
q.update(expected_map_sha256='8d20a618bda986aaa59fc121f7bc777ee2ab7151d3bc89c159e43918ada608f8',terrain='artifacts/islands/island_02/massing-v033/runtime-config.json',native_directory='/Game/SeaplaneVR/Islands/Island02/LagoonComposition_V1')
q['camera_overrides']['whole_lagoon']=dict(position=[0,113,3.2],target=[0,232,27])
(HERE/'native-config.json').write_text(json.dumps(q,indent=2)+'\n')
print('Prepared twelve-mesh preview with matched close, flank, aerial and whole-lagoon views')
