"""Pin verified AAA50 before investigating the physical shoreline."""
from pathlib import Path
import json,hashlib,subprocess,shutil
H=Path(__file__).parent;R=H.parents[3];P=H.with_name('beach-edge-v001');C=R/'gates/mcp/aaa51-shoreline-form-native-1'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip();assert head==read(R/'gates/mcp/aaa50-beach-edge-checkpoint/checkpoint-head-verified.json')['head']
base=read(P/'baseline.json');base.update(parent=head,previous_turn='AAA50 MineralBeach02 saved/reopened/packaged and delivered: PROGRESS',saved=read(P/'saved-manifest.json'),selectors=read(P/'launcher-selection.json')['selectors'],source_cycles=0,native_cycles=0)
rows=read(P/'protected-before.json')
for path,digest in base['saved']['new_packages'].items():rows.append(dict(path='unreal/SeaplaneVR/Content/'+path,sha256=digest,category='exact'))
assert len(rows)==239 and len(base['external_files'])==31
for row in rows+base['external_files']:assert sha(R/row['path'])==row['sha256'],row['path']
for row in base['selectors']:assert sha(row['config'])==row['after_sha256']
assert sha(R/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap')==base['saved']['map_sha256']
for name,data in [('baseline.json',base),('protected-before.json',rows)]:assert not (H/name).exists();(H/name).write_text(json.dumps(data,indent=2)+'\n')
shutil.copy2(P/'world-candidate.json.gz',H/'world-baseline.json.gz')
t=(R/'gates/mcp/aaa50-beach-edge-native-1/launch.ps1').read_text().replace('aaa50-beach-edge-native-1',C.name).replace('scratch/aaa50','scratch/aaa51').replace('701584721ab80166bfd116723e338d94c1442903',head);(C/'launch.ps1').write_text(t)
p=R/'scripts/game/new_island_rock_patch_native.py';b=p.read_bytes();anchor=b"    if mode.startswith('BEACH_EDGE1_'):";assert b.count(anchor)==1
p.write_bytes(b.replace(anchor,b"    if mode.startswith('SHORELINE_FORM1_'):\n        sub='shoreline-form-v001';mode=mode.removeprefix('SHORELINE_FORM1_')\n    elif mode.startswith('BEACH_EDGE1_'):"))
print('Pinned 239 protected / 31 external files; prior goal turn classified PROGRESS')
