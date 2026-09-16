from pathlib import Path
import json,subprocess,ast
R=Path('C:/Users/User/Desktop/seaplane-vr-game');S=Path(__file__).parent;O=S.with_name('cliff-relief-v014')
C=R/'gates/mcp/aaa03-cliff-relief-native-15';D=Path('D:/SeaplaneVR-Authoring/new-island/aaa03-cliff-relief-native-15')
assert not C.exists() and not D.exists();D.mkdir()
subprocess.run(['powershell','-NoProfile','-Command',f"New-Item -ItemType Junction -Path '{C}' -Target '{D}' | Out-Null"],check=True)
def change(t):
    return t.replace('cliff-relief-v014','cliff-relief-v015').replace('relief14','relief15').replace('relief_v14','relief_v15').replace('V14','V15').replace('RELIEF14','RELIEF15').replace('aaa03-cliff-relief-native-14','aaa03-cliff-relief-native-15').replace("previousGoalTurn='ea8ed6e5'","previousGoalTurn='dbe19fe2'").replace('physical-depth ledges and shared fracture planes','finite exposed ledges and shared fracture faces')
for name in ('candidate-native.py','native-pilot.py','runtime-native.py','cost-motion-runner.py','analyze-cost.py'):
    t=change((O/name).read_text());ast.parse(t);(S/name).write_text(t)
(S/'native-config.json').write_text(change((O/'native-config.json').read_text()))
OC=C.with_name('aaa03-cliff-relief-native-14')
for name in ('invoke.py','launch.ps1','capture-stills.py','runtime-status.py','describe-editor.py','editor-app-describe-input.json','capture-motion.ps1','check-package-current.py'):(C/name).write_text(change((OC/name).read_text()))
p=C/'launch.ps1';t=p.read_text();a=t.index('$depthProcess=Start-Process');b=t.index('@{editor=',a)
line=t[a:b].strip()
t=t[:a]+'''$depthCache='D:/SeaplaneVR-Builds/new-island-v35-c26-review-1/cache'
if (-not (Test-Path -LiteralPath $depthCache -PathType Container)) { throw 'Expected reusable D cache is absent' }
$depthOldCache=[Environment]::GetEnvironmentVariable('UE-LocalDataCachePath','Process')
try {
    [Environment]::SetEnvironmentVariable('UE-LocalDataCachePath',$depthCache,'Process')
    '''+line+'''
} finally { [Environment]::SetEnvironmentVariable('UE-LocalDataCachePath',$depthOldCache,'Process') }
'''+t[b:];p.write_text(t)
p=R/'scripts/game/new_island_rock_patch_native.py';t=p.read_bytes();anchor=b"    if mode.startswith('RELIEF14_'):";assert anchor in t and b"RELIEF15_" not in t
p.write_bytes(t.replace(anchor,b"    if mode.startswith('RELIEF15_'):\n        sub='cliff-relief-v015';mode=mode.removeprefix('RELIEF15_')\n"+anchor))
print(json.dumps(dict(result='FINITE_LEDGE_NATIVE_CONTROLLER_PREPARED',controller=str(C),source=str(S),process_only_cache='D:/SeaplaneVR-Builds/new-island-v35-c26-review-1/cache')))
