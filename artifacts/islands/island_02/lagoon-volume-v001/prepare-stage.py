"""Pin delivered AAA44 before an interior-water investigation."""
from pathlib import Path
import json,subprocess,hashlib,shutil
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;P=H.with_name('lagoon-readability-v001');C=R/'unreal/SeaplaneVR/Content'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip();assert head=='4b11141ffc35c3c2a025769ccc945c7fb03f7b22';saved=read(P/'saved-manifest.json');rows=read(P/'protected-before.json');external=read(P/'baseline.json')['external_files']
for path,digest in saved['new_packages'].items():rows.append(dict(path=(C/path).relative_to(R).as_posix(),sha256=digest,category='exact'))
for row in rows+external:assert sha(R/row['path'])==row['sha256'],row['path']
assert sha(C/'SeaplaneVR/Maps/L_IslandJourney_V1.umap')==saved['map_sha256'];selectors=read(P/'launcher-selection.json')['selectors']
for row in selectors:assert sha(Path(row['config']))==row['after_sha256']
for name,value in [('baseline.json',dict(parent=head,previous_turn='PROGRESS',saved=saved,external_files=external,selectors=selectors)),('protected-before.json',rows)]:assert not (H/name).exists();(H/name).write_text(json.dumps(value,indent=2)+'\n')
shutil.copy2(P/'world-candidate.json.gz',H/'world-baseline.json.gz')
p=R/'scripts/game/new_island_rock_patch_native.py';b=p.read_bytes();anchor=b"    if mode.startswith('LAGOON_READABILITY1_'):";assert b.count(anchor)==1;p.write_bytes(b.replace(anchor,b"    if mode.startswith('LAGOON_VOLUME1_'):\r\n        sub='lagoon-volume-v001';mode=mode.removeprefix('LAGOON_VOLUME1_')\r\n    elif mode.startswith('LAGOON_READABILITY1_'):"))
c=R/'gates/mcp/aaa45-lagoon-volume-native-1';t=(R/'gates/mcp/aaa44-lagoon-readability-native-1/launch.ps1').read_text().replace('aaa44-lagoon-readability-native-1',c.name).replace('scratch/aaa44','scratch/aaa45').replace('9908763daca8b1d3941fda9b6a3c1088ce2f735d',head);(c/'launch.ps1').write_text(t)
print('Pinned',len(rows),'protected and',len(external),'external files. Previous turn PROGRESS.')
