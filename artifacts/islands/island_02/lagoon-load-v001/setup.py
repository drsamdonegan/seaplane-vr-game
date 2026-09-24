from pathlib import Path
import json,subprocess
H=Path(__file__).parent;P=H.with_name('lagoon-surface-v001');R=H.parents[3]
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
b=read(P/'baseline.json');b['parent']=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip();b['previous_goal_turn']='PROGRESS: AAA93 authored calmer water and isolated a repeatable fresh-render failure; no production promotion.'
(H/'baseline.json').write_text(json.dumps(b,indent=2)+'\n',encoding='utf-8')
(H/'candidate.json').write_bytes((P/'candidate.json').read_bytes());(H/'views.json').write_bytes((P/'views.json').read_bytes())
pres=(P/'verify-preservation.py').read_text(encoding='utf-8').replace("'aaa92-woodland-checkpoint/head-verified.json')","'aaa92-woodland-checkpoint/head-verified.json','aaa93-lagoon-checkpoint/head-verified.json')")
(H/'verify-preservation.py').write_text(pres,encoding='utf-8')
launch=(P/'reopen-owned.ps1').read_text(encoding='utf-8').replace("'aaa93-lagoon-fresh-1'","'aaa94-lagoon-load-1'").replace('^aaa93-lagoon-fresh-[0-9]+$','^aaa94-lagoon-load-[0-9]+$').replace("$ownerPath = Join-Path $root 'gates\\mcp\\aaa93-lagoon-surface-1\\editor-process.json'","$ownerPath = Join-Path $root 'gates\\mcp\\aaa94-lagoon-load-1\\editor-process.json'").replace('$previous = Get-Content -LiteralPath $ownerPath -Raw | ConvertFrom-Json',"$previousPath = if (Test-Path -LiteralPath $ownerPath) { $ownerPath } else { Join-Path $root 'gates\\mcp\\aaa93-lagoon-surface-1\\editor-process.json' }\n$previous = Get-Content -LiteralPath $previousPath -Raw | ConvertFrom-Json")
(H/'launch-owned.ps1').write_text(launch,encoding='utf-8')
print('AAA94_SETUP_READY')
