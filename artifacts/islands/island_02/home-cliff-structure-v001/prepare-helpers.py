from pathlib import Path
import json
H=Path(__file__).absolute().parent;B=H.with_name('home-coast-buttresses-v001')
s=(B/'connected-source.py').read_text().replace('HomeCoastConnected03.blend','HomeCliffStructure01.blend').replace("NAMES={'coast':('HomeRimJoin_Coast_02','SM_HomeCoastConnected03'),'upper':('SM_HomeWoodedRelief02','SM_HomeUpperConnected03')}","NAMES={'upper':('SM_HomeWoodedRelief02','SM_HomeCliffStructure01')}")
s=s.replace('connected-','section-').replace('H228_connected_scope','H229_section_scope').replace('CONNECTED','SECTION')
(H/'section-source.py').write_text(s)
bindings=json.loads((H/'bindings.json').read_text());(H/'section-bindings.json').write_text(json.dumps([b for b in bindings if b['key']=='upper'],indent=2))
assert not (H/'diagnosis-native.py').exists();(H/'diagnosis-native.py').write_bytes((H/'native-pilot.py').read_bytes())
s=(B/'connected-native.py').read_text().replace('_aaa228_connected_cliff','_aaa229_section_cliff').replace('/HomeCoastConnected_V1','/HomeCliffStructure_V1').replace('connected-','section-').replace("len(bindings)==6","len(bindings)==3").replace("['coast','upper']","['upper']").replace("len(s['candidates'])==2","len(s['candidates'])==1").replace('changed_bindings=6','changed_bindings=3').replace('CONNECTED','SECTION')
(H/'native-pilot.py').write_text(s)
