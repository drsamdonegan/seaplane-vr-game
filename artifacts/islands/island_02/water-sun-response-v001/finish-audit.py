"""Retain the rejected diagnostic and verify production preservation."""
from pathlib import Path
import json,hashlib,zipfile,shutil,subprocess,ast
H=Path(__file__).parent;R=H.parents[3];native=Path('D:/SeaplaneVR-Authoring/new-island/art-native')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(p,x):p.write_text(json.dumps(x,indent=2)+'\n')
for p in H.glob('*.py'):ast.parse(p.read_text(),filename=str(p))
b=read(H/'baseline.json');s=b['saved'];q=read(H/'WaterSun01.json')
for p,d in b['unrelated'].items():assert sha(R/p)==d,p
for row in b['external_files']:assert sha(R/row['path'])==row['sha256'],row['path']
for row in b['selectors']:assert sha(Path(row['config']))==row['after_sha256']
for p,d in s['packages'].items():assert sha(R/p)==d,p
for p,d in q['packages'].items():assert sha(R/p)==d,p
maps=R/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps'
assert sha(maps/'L_IslandJourney_V1.umap')==s['map_sha256'];assert sha(maps/'L_IslandJourney_V1_BuiltData.uasset')==s['built_data_sha256']
package_path=Path(s['package']);assert sha(package_path)==s['package_sha256'];package=read(package_path)
for row in package['package_files']:assert sha(Path(row['path']))==row['sha256']
assert q['texture_bindings']==read(H.with_name('reflection-delivery-v001')/'texture-bindings-3456.json')['bindings']
assert read(native/'aaa157-close-production-1/result.json')['result']=='WATER_SUN_CANONICAL_CLOSED'
log=R/'gates/mcp/aaa157-water-sun-native-1/editor.log';assert 'LogExit: Exiting.' in log.read_text(errors='replace')
allowed=set(b['unrelated'])|{'.gitattributes','docs/goals/GAME-STATE.md','docs/goals/NEW-ISLAND-PROMPT.md','scripts/game/new_island_rock_patch_native.py'}
changed=set(subprocess.check_output(['git','diff','--name-only'],cwd=R).decode().splitlines());assert changed<=allowed,changed-allowed
files=[]
for folder in sorted(native.glob('aaa157-*')):
 for p in folder.rglob('*'):
  if p.is_file():files.append((p,p.relative_to(native).as_posix()))
for p in [log,log.with_name('editor-process.json')]:files.append((p,'native-owner/'+p.name))
archive=H/'native-evidence.zip';assert not archive.exists()
with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
 for p,name in files:z.write(p,name,compress_type=zipfile.ZIP_STORED if p.suffix=='.png' else zipfile.ZIP_DEFLATED)
with zipfile.ZipFile(archive) as z:
 assert z.testzip() is None
 for p,name in files:
  with z.open(name) as f:assert hashlib.file_digest(f,'sha256').hexdigest()==sha(p)
write(H/'native-evidence-manifest.json',dict(archive_sha256=sha(archive),files={name:sha(p) for p,name in files}))
images={}
for folder in native.glob('aaa157-*'):
 for p in folder.glob('*.png'):
  target=H/(folder.name+'--'+p.name);shutil.copy2(p,target);images[target.name]=sha(target)
assert len(images)==8
write(H/'visual-review.json',dict(result='WATER_SUN01_REJECTED',opened_native_images=images,finding='Original sunlight-facing mirror patch has no direct glint. Candidate restores an aligned bright lobe but it is a smooth saturated white patch, not the desired scattered moving facets. Off-axis and float views retain broad reflection/caustic appearance. Restored production float view opened.',comparison_limit='Matched cameras, separate capture times; moving water and cliff-caustic phases differ. No pixel-difference or temporal-performance claim.',next='Inspect actual normal chain and spatial/mip variation before another sun candidate. Separate filtering/normal-footprint effects from lighting response; do not sweep sun strength or change accepted reflection/opacity.',whole_goal_accepted=False))
write(H/'preservation.json',dict(result='CURRENT_PRODUCTION_AND_ARCHIVE_EXACT',map_sha256=s['map_sha256'],built_data_sha256=s['built_data_sha256'],selected_packages=len(s['packages']),unrelated_files=len(b['unrelated']),external_files=len(b['external_files']),selectors=len(b['selectors']),archive_payload_files=len(package['package_files']),rejected_saved_candidate_packages=q['packages'],scope='Canonical625world restored and normally closed. Candidate compiled/saved but rejected and unassigned; no fresh qualification, performance run, promotion or package. Current playable remains reflection-filter-1.',whole_goal_accepted=False))
print(json.dumps(dict(result='REJECTED_TRIAL_PRESERVED_PRODUCTION_EXACT',raw_files=len(files),images=len(images),archive_bytes=archive.stat().st_size)))
