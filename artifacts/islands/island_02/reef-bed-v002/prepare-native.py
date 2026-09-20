from pathlib import Path
import subprocess,ast
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;name='aaa47-reef-bed-native-1';C=R/'gates/mcp'/name;D=Path('D:/SeaplaneVR-Authoring/new-island/controls')/name
assert not C.exists() and not D.exists();D.mkdir();subprocess.run(['powershell','-NoProfile','-Command',f"New-Item -ItemType Junction -Path '{C}' -Target '{D}' | Out-Null"],check=True)
(C/'launch.ps1').write_text((R/'gates/mcp/aaa46-reef-bed-native-1/launch.ps1').read_text().replace('aaa46-reef-bed-native-1',name).replace('scratch/aaa46','scratch/aaa47').replace('397e80b1fd6b68d7f144c2ada4a7dd5957bd742d','cb389ed0ae702b985cb3a796854f404609974b30'))
ast.parse((H/'native-pilot.py').read_text());print('Prepared native inspection owner')
