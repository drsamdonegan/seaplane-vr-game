"""Pin the restored AAA48 scene after AAA49, before shoreline inspection."""
from pathlib import Path
import json,hashlib,subprocess,shutil
H=Path(__file__).parent;R=H.parents[3];P=H.with_name('water-sky-v001');C=R/'gates/mcp/aaa50-beach-edge-native-1'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip();assert head==read(R/'gates/mcp/aaa49-water-sky-checkpoint/checkpoint-head-verified.json')['head']
base=read(P/'baseline.json');base.update(parent=head,previous_turn='AAA49 reflection refresh rejected; original AAA48 world restored',source_cycles=0,native_cycles=0);rows=read(P/'protected-before.json')
for path,digest in read(P/'preservation.json')['unassigned_trial_assets'].items():rows.append(dict(path='unreal/SeaplaneVR/Content/'+path,sha256=digest,category='exact'))
for row in rows+base['external_files']:assert sha(R/row['path'])==row['sha256'],row['path']
for row in base['selectors']:assert sha(row['config'])==row['after_sha256']
assert sha(R/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap')==base['saved']['map_sha256']
for name,data in [('baseline.json',base),('protected-before.json',rows)]:assert not(H/name).exists();(H/name).write_text(json.dumps(data,indent=2)+'\n')
shutil.copy2(P/'world-restored.json.gz',H/'world-baseline.json.gz')
t=(R/'gates/mcp/aaa49-water-sky-native-1/launch.ps1').read_text().replace('aaa49-water-sky-native-1',C.name).replace('scratch/aaa49','scratch/aaa50').replace(base['saved'].get('unused','48b95daf03bba496a8886238ff238f11ba22068c'),head);(C/'launch.ps1').write_text(t)
p=R/'scripts/game/new_island_rock_patch_native.py';b=p.read_bytes();anchor=b"    if mode.startswith('WATER_SKY1_'):";assert b.count(anchor)==1;p.write_bytes(b.replace(anchor,b"    if mode.startswith('BEACH_EDGE1_'):\n        sub='beach-edge-v001';mode=mode.removeprefix('BEACH_EDGE1_')\n    elif mode.startswith('WATER_SKY1_'):"))
print('Pinned',len(rows),'protected and',len(base['external_files']),'external files')
