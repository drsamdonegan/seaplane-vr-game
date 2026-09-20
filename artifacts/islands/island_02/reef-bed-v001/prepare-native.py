from pathlib import Path
import subprocess,ast
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;P=H.with_name('lagoon-volume-v001')
name='aaa46-reef-bed-native-1';control=R/'gates/mcp'/name;target=Path('D:/SeaplaneVR-Authoring/new-island/controls')/name
assert not control.exists() and not target.exists();target.mkdir(parents=True)
subprocess.run(['powershell','-NoProfile','-Command',f"New-Item -ItemType Junction -Path '{control}' -Target '{target}' | Out-Null"],check=True)
t=(R/'gates/mcp/aaa45-lagoon-volume-native-1/launch.ps1').read_text().replace('aaa45-lagoon-volume-native-1',name).replace('scratch/aaa45','scratch/aaa46').replace('4b11141ffc35c3c2a025769ccc945c7fb03f7b22','397e80b1fd6b68d7f144c2ada4a7dd5957bd742d');(control/'launch.ps1').write_text(t)
for name in ('perf.py','motion.py','capture-motion.py','summarize-perf.py'):
 t=(P/name).read_text().replace('LAGOON_VOLUME1','REEF_BED1').replace('BedBounce01','ReefBed01').replace('three destination seabed material bindings','four destination reef instance tails').replace('Water timing','Reef timing')
 ast.parse(t);assert not (H/name).exists();(H/name).write_text(t)
ast.parse((H/'native-pilot.py').read_text());print('Prepared sole native owner and bounded review helpers')
