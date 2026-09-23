"""Archive the native diagnosis/pilot and verify production remains exact."""
from pathlib import Path
import json,hashlib,zipfile,subprocess,shutil,ast
H=Path(__file__).parent;R=H.parents[3];S=Path('D:/SeaplaneVR-Authoring/new-island/art-native')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(p,x):p.write_text(json.dumps(x,indent=2)+'\n')
for p in H.glob('*.py'):ast.parse(p.read_text(),filename=str(p))
b=read(H/'baseline.json');s=b['saved'];q=read(H.with_name('water-normal-diagnosis-v001')/'WaterFacet01.json');settled=read(H/'settled-comparisons.json')
assert settled['result']=='TWELVE_WIDE_CAMERA_VERIFIED_COMPARISONS'
for row in settled['finals']:assert sha(Path(row['file']))==row['sha256']
assert read(H/'settled-close.json')['result']=='WATER_SUN_CANONICAL_CLOSED'
assert read(H/'performance.json')['result']=='COMPLETE_2880_FRAME_ABBA_DATA'
for rel,d in b['unrelated'].items():assert sha(R/rel)==d,rel
for row in b['external_files']:assert sha(R/row['path'])==row['sha256']
for row in b['selectors']:assert sha(Path(row['config']))==row['after_sha256']
for rel,d in {**s['packages'],**q['packages'],**read(H.with_name('water-sun-response-v001')/'WaterSun01.json')['packages']}.items():assert sha(R/rel)==d,rel
maps=R/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps';assert sha(maps/'L_IslandJourney_V1.umap')==s['map_sha256'];assert sha(maps/'L_IslandJourney_V1_BuiltData.uasset')==s['built_data_sha256']
pkg=Path(s['package']);assert sha(pkg)==s['package_sha256'];package=read(pkg)
for row in package['package_files']:assert sha(Path(row['path']))==row['sha256']
allowed=set(b['unrelated'])|{'.gitattributes','docs/goals/GAME-STATE.md','docs/goals/NEW-ISLAND-PROMPT.md','scripts/game/new_island_rock_patch_native.py'}
changed=set(subprocess.check_output(['git','diff','--name-only'],cwd=R).decode().splitlines());assert changed<=allowed,changed-allowed
files=[]
for folder in sorted(S.glob('aaa159-*')):
 for p in folder.rglob('*'):
  if p.is_file():files.append((p,p.relative_to(S).as_posix()))
owners=[]
for folder in sorted((R/'gates/mcp').glob('aaa159-*-native-*')):
 log=folder/'editor.log';assert 'LogExit: Exiting.' in log.read_text(errors='replace'),folder
 owners.append(read(folder/'editor-process.json')['pid'])
 for p in [log,folder/'editor-process.json']:files.append((p,folder.name+'/'+p.name))
assert len(owners)==1,owners
archive=H/'native-evidence.zip';assert not archive.exists()
with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
 for p,name in files:z.write(p,name,compress_type=zipfile.ZIP_STORED if p.suffix=='.png' else zipfile.ZIP_DEFLATED)
with zipfile.ZipFile(archive) as z:
 assert z.testzip() is None
 for p,name in files:
  with z.open(name) as f:assert hashlib.file_digest(f,'sha256').hexdigest()==sha(p)
write(H/'native-evidence-manifest.json',dict(archive_sha256=sha(archive),files={name:sha(p) for p,name in files}))
for row in settled['finals']:shutil.copy2(row['file'],H/(row['variant']+'-'+row['view']+'.png'))
write(H/'preservation.json',dict(result='CURRENT_PRODUCTION_AND_ARCHIVE_EXACT',native_pids_normally_closed=owners,map_sha256=s['map_sha256'],built_data_sha256=s['built_data_sha256'],production_packages=len(s['packages']),unrelated_files=len(b['unrelated']),external_files=len(b['external_files']),selectors=len(b['selectors']),archive_payload_files=len(package['package_files']),unassigned_candidate_packages=q['packages'],scope='WaterFacet01 saved and fresh graph/texture/parameter checked; wide native views and paired GPU qualification. No production scene/controls/geometry/launcher changes or recook. Production delivery remains pending.',whole_goal_accepted=False))
print(json.dumps(dict(raw_files=len(files),archive_bytes=archive.stat().st_size,owners=owners)))
