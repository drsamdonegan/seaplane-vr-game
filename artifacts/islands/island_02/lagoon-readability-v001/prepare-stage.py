"""Prepare the reference-led water readability stage without scene mutations."""
from pathlib import Path
import json,hashlib,subprocess,shutil
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;P=H.with_name('beach-tufts-v002');C=R/'unreal/SeaplaneVR/Content'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip();assert head=='9908763daca8b1d3941fda9b6a3c1088ce2f735d'
saved=read(P/'saved-manifest.json');rows=read(P/'protected-before.json')
for path,digest in saved['new_packages'].items():rows.append(dict(path=(C/path).relative_to(R).as_posix(),sha256=digest,category='exact'))
external=read(P/'baseline.json')['external']['preserve_external_files']
for row in rows+external:assert sha(R/row['path'])==row['sha256'],row['path']
assert sha(C/'SeaplaneVR/Maps/L_IslandJourney_V1.umap')==saved['map_sha256']
selectors=read(P/'launcher-selection.json')['selectors']
for row in selectors:assert sha(Path(row['config']))==row['after_sha256']
(H/'baseline.json').write_text(json.dumps(dict(parent=head,previous_turn='PROGRESS',saved=saved,external_files=external,selectors=selectors,goal_status='active per get_goal 20 September continuation'),indent=2)+'\n')
(H/'protected-before.json').write_text(json.dumps(rows,indent=2)+'\n');shutil.copy2(P/'world-candidate.json.gz',H/'world-baseline.json.gz')
control=R/'gates/mcp/aaa44-lagoon-readability-native-1';launch=(R/'gates/mcp/aaa43-beach-tufts-native-2/launch.ps1').read_text().replace('aaa43-beach-tufts-native-2',control.name).replace('scratch/aaa43','scratch/aaa44').replace('5baa6111a1ea07b1ce7161b0e3c759b58186d446',head);(control/'launch.ps1').write_text(launch)
p=R/'scripts/game/new_island_rock_patch_native.py';b=p.read_bytes();anchor=b"    if mode.startswith('BEACH_TUFTS2_'):";assert b.count(anchor)==1
p.write_bytes(b.replace(anchor,b"    if mode.startswith('LAGOON_READABILITY1_'):\r\n        sub='lagoon-readability-v001';mode=mode.removeprefix('LAGOON_READABILITY1_')\r\n    elif mode.startswith('BEACH_TUFTS2_'):"))
print('Prepared',len(rows),'protected files;',len(external),'external files; native launch is separate')
