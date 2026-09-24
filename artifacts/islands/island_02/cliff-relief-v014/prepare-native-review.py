from pathlib import Path
import json,subprocess,ast
R=Path('C:/Users/User/Desktop/seaplane-vr-game');S=Path(__file__).parent;O=S.with_name('cliff-relief-v012');C=R/'gates/mcp/aaa03-cliff-relief-native-14';D=Path('D:/SeaplaneVR-Authoring/new-island/aaa03-cliff-relief-native-14')
assert not C.exists() and not D.exists();D.mkdir()
subprocess.run(['powershell','-NoProfile','-Command',f"New-Item -ItemType Junction -Path '{C}' -Target '{D}' | Out-Null"],check=True)
def change(t):
    return t.replace('cliff-relief-v012','cliff-relief-v014').replace('relief12','relief14').replace('relief_v12','relief_v14').replace('V12','V14').replace('RELIEF12','RELIEF14').replace('aaa03-cliff-relief-native-12','aaa03-cliff-relief-native-14').replace("previousGoalTurn='f56a6243'","previousGoalTurn='ea8ed6e5'").replace('shared angular fracture planes with correlated bedding','physical-depth ledges and shared fracture planes')
for name in ('candidate-native.py','native-pilot.py','runtime-native.py','cost-motion-runner.py','analyze-cost.py'):
    t=change((O/name).read_text());ast.parse(t);(S/name).write_text(t)
(S/'native-config.json').write_text(change((O/'native-config.json').read_text()))
OC=C.with_name('aaa03-cliff-relief-native-12')
for name in ('invoke.py','launch.ps1','capture-stills.py','runtime-status.py','describe-editor.py','editor-app-describe-input.json','capture-motion.ps1','check-package-current.py'):
    (C/name).write_text(change((OC/name).read_text()))
print(json.dumps(dict(controller=str(C),source=str(S))))
