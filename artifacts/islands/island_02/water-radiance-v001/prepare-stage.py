from pathlib import Path
import json,hashlib,subprocess
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;P=H.with_name('beach-occlusion-v001');C=R/'unreal/SeaplaneVR/Content'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip()=='5baa6111a1ea07b1ce7161b0e3c759b58186d446'
s=json.loads((P/'saved-manifest.json').read_text());rows=json.loads((P/'protected-before.json').read_text())
for p,h in s['new_packages'].items():rows.append(dict(path=(C/p).relative_to(R).as_posix(),sha256=h,category='exact'))
for row in rows:assert sha(R/row['path'])==row['sha256'],row['path']
assert sha(C/'SeaplaneVR/Maps/L_IslandJourney_V1.umap')==s['map_sha256']
assert sha(C/'SeaplaneVR/Maps/L_IslandJourney_V1_BuiltData.uasset')==s['built_data_sha256']
for p,h in s['tree_derivatives'].items():assert sha(Path(p))==h
assert sha(Path(s['source_file']))==s['source_sha256']
(H/'protected-before.json').write_text(json.dumps(rows,indent=2)+'\n')
(H/'baseline.json').write_text(json.dumps(dict(parent='5baa6111a1ea07b1ce7161b0e3c759b58186d446',previous_turn='PROGRESS',protected_files=len(rows),saved=s),indent=2)+'\n')
control=R/'gates/mcp/aaa42-water-radiance-native-1';old=(R/'gates/mcp/aaa41-beach-occlusion-native-4/launch.ps1').read_text()
old=old.replace('aaa41-beach-occlusion-native-4','aaa42-water-radiance-native-1').replace('109ef9034d0a61f7666126e0ed58cfb80c371df9','5baa6111a1ea07b1ce7161b0e3c759b58186d446')
old=old.replace('try {',"$arcTemp='D:/SeaplaneVR-Authoring/new-island/scratch/aaa42'\nNew-Item -ItemType Directory -Force -Path $arcTemp | Out-Null\n$arcOldTemp=$env:TEMP; $arcOldTmp=$env:TMP\ntry {\n    $env:TEMP=$arcTemp; $env:TMP=$arcTemp",1)
old=old.replace('} finally {','} finally { $env:TEMP=$arcOldTemp; $env:TMP=$arcOldTmp;',1)
(control/'launch.ps1').write_text(old)
p=R/'scripts/game/new_island_rock_patch_native.py';b=p.read_bytes();needle=b"    if mode.startswith('BEACH_OCCLUSION1_'):";assert b.count(needle)==1
p.write_bytes(b.replace(needle,b"    if mode.startswith('WATER_RADIANCE1_'):\r\n        sub='water-radiance-v001';mode=mode.removeprefix('WATER_RADIANCE1_')\r\n    elif mode.startswith('BEACH_OCCLUSION1_'):"))
print('Stage ready; 205 protected files verified; owner launch remains separate')
