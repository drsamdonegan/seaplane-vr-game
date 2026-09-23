"""Archive closed native/source sessions and prove preservation before checkpoint."""
from pathlib import Path
import json,hashlib,zipfile,subprocess
from PIL import Image
H=Path(__file__).parent;R=H.parents[3]
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
b=read(H/'baseline.json');s=b['saved'];owner=read(H/'owners-released.json');assert owner['processes']==[] and owner['listeners']==[]
assert read(H/'source-closed.json')['clean'];source=read(H/'source-manifest.json');export=read(H/'export-manifest.json');native=read(H/'native-import.json'); fresh=read(H/'fresh-proof-24216.json'); assert fresh['result']=='CONTINUITY_SAVED_ASSETS_FRESH_PASS'; native['packages']=fresh['packages']
assert sha(Path(source['source']))==source['sha256'] and source['clean'] and source['protected_objects']==8508
assert sha(Path(export['fbx']))==export['fbx_sha256'] and sha(H/'native-expectations.npz')==export['expectations_sha256']
assert read(H/'native-fidelity.json')['result']=='LOCAL_RENDER_SOURCE_FIDELITY_PASS'
assert read(H/'motion-verification.json')['result']=='MOTION_FRAMES_POSE_HASH_VERIFIED'
assert read(H/'performance-analysis.json')['result']=='ABAB_CSV_PARSED'
assert read(H/'lod0-after-proof.json')['result']=='LOD0_AFTER_REDUCTION_EXACT'
assert read(H/'collision-proof.json')['result']=='AFFECTED_PATCH_AND_ARCH_STATIC_PASS'
assert read(H/'lod-motion-verification.json')['result']=='MOTION_FRAMES_POSE_HASH_VERIFIED'
for row in read(H/'comparisons.json')['finals']+read(H/'lod-comparisons.json')['finals']:
 assert sha(Path(row['file']))==row['sha256']
 assert sha(H/(row['variant']+'-'+row['view']+'.png'))==row['sha256']
 with Image.open(row['file']) as im:assert im.size==(2038,788)
raw=[]
for folder in sorted((R/'gates/mcp').glob('aaa168-*')):
 raw += [(p,'gates/'+p.relative_to(R/'gates/mcp').as_posix()) for p in folder.rglob('*') if p.is_file()]
base=Path('D:/SeaplaneVR-Authoring/new-island/art-native')
for folder in sorted(base.glob('aaa168-*')):
 raw += [(p,'native/'+p.relative_to(base).as_posix()) for p in folder.rglob('*') if p.is_file()]
archive=H/'raw-evidence.zip';assert not archive.exists();manifest=[]
with zipfile.ZipFile(archive,'x',zipfile.ZIP_DEFLATED,compresslevel=3) as z:
 for p,name in sorted(raw,key=lambda x:x[1]):
  digest=sha(p);z.write(p,name);assert sha(p)==digest;manifest.append(dict(path=name,sha256=digest,bytes=p.stat().st_size))
with zipfile.ZipFile(archive) as z:
 for row in manifest:
  with z.open(row['path']) as f:assert hashlib.file_digest(f,'sha256').hexdigest()==row['sha256']
(H/'raw-evidence-manifest.json').write_text(json.dumps(dict(archive=archive.name,sha256=sha(archive),files=manifest),indent=2)+'\n')
for p,d in {**b['unrelated'],**s['packages'],**b['prior_study_packages'],**b['material_study_packages'],**b['local_study_packages'],**native['packages']}.items():assert sha(R/p)==d,p
for row in b['external_files']:assert sha(R/row['path'])==row['sha256']
for row in b['selectors']:assert sha(Path(row['config']))==row['after_sha256']
maps=R/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps';assert sha(maps/'L_IslandJourney_V1.umap')==s['map_sha256'];assert sha(maps/'L_IslandJourney_V1_BuiltData.uasset')==s['built_data_sha256'];assert sha(Path(s['source']['source']))==s['source']['sha256']
package_path=Path(s['package']);assert sha(package_path)==s['package_sha256'];package=read(package_path)
for row in package['package_files']:assert sha(Path(row['path']))==row['sha256']
allowed=set(b['unrelated'])|{'.gitattributes','docs/goals/GAME-STATE.md','docs/goals/NEW-ISLAND-PROMPT.md','scripts/game/new_island_rock_patch_native.py'}
changed=set(subprocess.check_output(['git','diff','--name-only'],cwd=R).decode().splitlines());assert changed<=allowed,changed-allowed
r=dict(result='LOCAL_STUDY_EVIDENCE_VERIFIED_PRODUCTION_EXACT',source_sha256=source['sha256'],fbx_sha256=export['fbx_sha256'],native_packages=len(native['packages']),raw_archive_files=len(raw),map_sha256=s['map_sha256'],built_data_sha256=s['built_data_sha256'],production_source_sha256=s['source']['sha256'],production_packages=len(s['packages']),prior_study_packages=len(b['prior_study_packages'])+len(b['material_study_packages'])+len(b['local_study_packages']),unrelated=len(b['unrelated']),external=len(b['external_files']),selectors=len(b['selectors']),archive_payload_files=len(package['package_files']),package_sha256=s['package_sha256'],scope='Full source/export/native localized material study saved unassigned; six matched stills, six forced-LOD stills, moving camera samples and four timing phases retained. Three LODs saved and fresh reopened; LOD0 arrays exact and static affected collision passes. Visible serrated strip removed. H160 water-facet-1 remains selected; promotion/cook, played flight/taxi/berth/escape, stereo/performance and full AAA acceptance outstanding.',whole_goal_accepted=False)
(H/'preservation.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
