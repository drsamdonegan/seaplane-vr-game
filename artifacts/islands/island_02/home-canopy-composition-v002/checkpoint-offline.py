"""Record a reproducible offline checkpoint; never represent it as applied art."""
from pathlib import Path
import ast,json,hashlib,subprocess
H=Path(__file__).parent;R=H.parents[3]
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
for p in H.glob('*.py'):ast.parse(p.read_text(encoding='utf-8'))
plan=read(H/'canopy-proposal02.json');before=read(H/'before.json');assert not plan['source_authored'] and not plan['native_applied']
assert sum(len(g['after']) for g in plan['groups'])==3203 and len(plan['removed'])==567
assert sha(R/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap')==before['map_sha256']
assert sha(H/'world-baseline.json.gz')==before['world_sha256']==plan['world_sha256']
assert not (H/'source-manifest.json').exists() and not (H/'dispatcher-before.py').exists()
for g in plan['groups']:
 for index,p in zip(g['retained_source_indices'],g['after']):assert p[:7]==g['before'][index][:7]
plants=sum(n['instances'] for r in read(H/'understory-survey.json')['rows'] for n in r['areas'].values());assert plants==201
proc=json.loads(subprocess.check_output(['powershell','-NoProfile','-Command',"@(Get-CimInstance Win32_Process | Where-Object {$_.Name -match '^(blender|UnrealEditor|SeaplaneVR|dotnet)'} | Select-Object ProcessId,Name,CreationDate,CommandLine) | ConvertTo-Json -Depth 3"],text=True) or '[]')
if isinstance(proc,dict):proc=[proc]
r=dict(result='OFFLINE_COMPOSITION_EVIDENCE_CHECKPOINT',map_unchanged_sha256=before['map_sha256'],world_sha256=before['world_sha256'],trees_before=3770,trees_proposed=3203,removed_proposed=567,existing_lower_plants=plants,source_authored=False,native_applied=False,packaged=False,native_owner='Aircraft repair prototype, explicit release pending',observed_processes=proc,visual_evidence_reviewed=['canopy-survey.png','composition-plan.png','canopy-proposal02-plan.png'],syntax_only=True,whole_goal_complete=False,flight_tests=False)
(H/'offline-checkpoint.json').write_text(json.dumps(r,indent=2));print(json.dumps(r))
