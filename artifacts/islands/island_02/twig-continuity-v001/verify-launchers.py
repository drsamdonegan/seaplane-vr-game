"""Persist the real dry-run output; these launchers print but do not write in DryRun mode."""
from pathlib import Path
import subprocess,json
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;P=Path('C:/Users/User/Desktop/seaplane-vr-playtest');ps='C:/Users/User/.cache/codex-runtimes/codex-primary-runtime/dependencies/native/powershell/pwsh.exe'
rows=[]
for name,root in [('main',R),('playtest',P)]:
 output=R/'gates/mcp/aaa34-twig-continuity-package-1'/('launcher-'+name)
 assert not output.exists()
 command=[ps,'-NoProfile','-File',str(root/'tools/psvr2/Launch-PSVR2.ps1'),'-DryRun','-RunDirectory',str(output)]
 p=subprocess.run(command,capture_output=True,text=True,encoding='utf-8',check=True)
 result=json.loads(p.stdout.lstrip('\ufeff'));assert Path(result['packaged_build'])==Path('D:/SeaplaneVR-Builds/new-island-twig-continuity-1/archive/Windows') and not result['busy_processes']
 rows.append(dict(name=name,command=command,exit_code=p.returncode,stdout=p.stdout,stderr=p.stderr,parsed=result))
record=dict(result='BOTH_CURRENT_LAUNCHER_DRY_RUNS_PASS',rows=rows,scope='Read-only launch selection/profile validation. No game or headset session launched.')
(H/'launcher-dry-runs.json').write_text(json.dumps(record,indent=2)+'\n')
print(record['result'])
