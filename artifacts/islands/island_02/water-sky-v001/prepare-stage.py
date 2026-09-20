"""Pin the delivered AAA48 scene and original art before a local reflection refresh."""
from pathlib import Path
import json,hashlib,subprocess,shutil
H=Path(__file__).parent;R=H.parents[3];P=H.with_name('sky-composition-v001');C=R/'gates/mcp/aaa49-water-sky-native-1'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip();assert head==read(R/'gates/mcp/aaa48-sky-composition-checkpoint/checkpoint-head-verified.json')['head']=='48b95daf03bba496a8886238ff238f11ba22068c';base=read(P/'baseline.json');base.update(saved=read(P/'saved-manifest.json'),selectors=read(P/'launcher-selection.json')['selectors'],parent=head,previous_turn='PROGRESS: RegionalSky01 saved, reopened and delivered with verified package',source_cycles=0,native_cycles=0);rows=read(P/'protected-before.json')
for path,digest in base['saved']['new_packages'].items():rows.append(dict(path='unreal/SeaplaneVR/Content/'+path,sha256=digest,category='exact'))
for row in rows+base['external_files']:assert sha(R/row['path'])==row['sha256'],row['path']
for row in base['selectors']:assert sha(row['config'])==row['after_sha256']
assert sha(R/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap')==base['saved']['map_sha256']
for name,data in [('baseline.json',base),('protected-before.json',rows)]:assert not(H/name).exists();(H/name).write_text(json.dumps(data,indent=2)+'\n')
shutil.copy2(P/'world-candidate.json.gz',H/'world-baseline.json.gz')
t=(R/'gates/mcp/aaa48-sky-composition-native-1/launch.ps1').read_text().replace('aaa48-sky-composition-native-1',C.name).replace('scratch/aaa48','scratch/aaa49').replace('97efd16342df85a5165072b5bdd94f7330b5004b',head);(C/'launch.ps1').write_text(t)
p=R/'scripts/game/new_island_rock_patch_native.py';b=p.read_bytes();anchor=b"    if mode.startswith('SKY_COMPOSITION1_'):";assert b.count(anchor)==1;p.write_bytes(b.replace(anchor,b"    if mode.startswith('WATER_SKY1_'):\n        sub='water-sky-v001';mode=mode.removeprefix('WATER_SKY1_')\n    elif mode.startswith('SKY_COMPOSITION1_'):"))
print('Pinned',len(rows),'protected and',len(base['external_files']),'external files; ready for sole native inspection.')
