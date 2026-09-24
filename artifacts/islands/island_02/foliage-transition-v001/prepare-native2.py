from pathlib import Path
import json
H=Path(__file__).parent
cfg=dict(folder='guarded-40mm/pilot-A01',name='SM_Island02_Transition02_Crown_A01',directory='/Game/SeaplaneVR/Islands/Island02/FoliageTransition_V2Trial')
(H/'active-pilot.json').write_text(json.dumps(cfg,indent=2)+'\n')
s=(H/'import-pilot.py').read_text();s=s.replace("name='SM_Island02_Transition01_Crown_A01';folder=H/'pilot-A01'", "cfg=json.loads((H/'active-pilot.json').read_text());name=cfg['name'];folder=H/cfg['folder']")
s=s.replace("dest='/Game/SeaplaneVR/Islands/Island02/FoliageTransition_V1Trial/'+name", "dest=cfg['directory']+'/'+name")
(H/'import-pilot.py').write_text(s)
s=(H/'native-pilot.py').read_text();s=s.replace("H/'pilot-A01/native-import.json'", "H/json.loads((H/'active-pilot.json').read_text())['folder']/'native-import.json'").replace("H/'pilot-A01/native-verification.json'", "H/json.loads((H/'active-pilot.json').read_text())['folder']/'native-verification.json'")
(H/'native-pilot.py').write_text(s)
print('Native helper now addresses guarded pilot only; previous captured helpers retained in raw evidence.')
