"""Reuse the reviewed reversible V11 native workflow with a fresh namespace."""
from pathlib import Path
import json,subprocess,ast
R=Path('C:/Users/User/Desktop/seaplane-vr-game');S=Path(__file__).parent;O=S.with_name('cliff-relief-v011')
C=R/'gates/mcp/aaa03-cliff-relief-native-12';D=Path('D:/SeaplaneVR-Authoring/new-island/aaa03-cliff-relief-native-12')
assert not C.exists() and not D.exists();D.mkdir()
subprocess.run(['powershell','-NoProfile','-Command',f"New-Item -ItemType Junction -Path '{C}' -Target '{D}' | Out-Null"],check=True)
def change(t):
    return t.replace('cliff-relief-v011','cliff-relief-v012').replace('relief11','relief12').replace('relief_v11','relief_v12').replace('V11','V12').replace('RELIEF11','RELIEF12').replace('aaa03-cliff-relief-native-11','aaa03-cliff-relief-native-12').replace("previousGoalTurn='4c55e728'","previousGoalTurn='f56a6243'")
for name in ('candidate-native.py','native-pilot.py','runtime-native.py','cost-motion-runner.py','analyze-cost.py'):
    t=change((O/name).read_text()).replace('V12 shorter connected bed fronts','V12 shared angular fracture planes with correlated bedding');ast.parse(t);(S/name).write_text(t)
(S/'native-config.json').write_text(change((O/'native-config.json').read_text()))
OC=C.with_name('aaa03-cliff-relief-native-11')
for name in ('invoke.py','launch.ps1','capture-stills.py','runtime-status.py','describe-editor.py','capture-motion.ps1','check-package-current.py'):
    (C/name).write_text(change((OC/name).read_text()))
(C/'editor-app-describe-input.json').write_bytes((OC/'editor-app-describe-input.json').read_bytes())
print(json.dumps(dict(controller=str(C),source=str(S),camera_match='V11 exactly')))
