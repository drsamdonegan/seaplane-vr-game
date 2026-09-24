"""Retain closed native evidence and verify current production plus candidate bytes."""
from pathlib import Path
import json,hashlib,zipfile,subprocess
from PIL import Image
H=Path(__file__).parent;R=H.parents[3];Q=H.with_name('arch-continuity-v001')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
b=read(H/'baseline.json');s=b['saved'];owner=read(H/'owners-released.json');assert owner['processes']==[] and owner['listeners']==[]
q=read(H/'candidate.json');fresh=read(H/'fresh-proof-16708.json');assert fresh['result']=='SAVED_SHADER_FRESH_PASS' and fresh['instances_reopened']==2
assert fresh['packages']==q['packages'] and fresh['signature']==q['signature']
for name,result in [('specialization-proof.json','SPECIALIZATION_DOMAIN_AND_GRAPH_PASS'),('motion-verification.json','MOTION_FRAMES_POSE_HASH_VERIFIED'),('performance-analysis.json','ABAB_CSV_PARSED')]:assert read(H/name)['result']==result
assert not read(H/'compile.json')['errors']
for row in read(H/'comparisons.json')['finals']:
 assert sha(Path(row['file']))==row['sha256']==sha(H/(row['variant']+'-'+row['view']+'.png'))
 with Image.open(row['file']) as im:assert im.size==(2038,788)
source=read(Q/'source-manifest.json');exp=read(Q/'export-manifest.json');assert sha(Path(source['source']))==source['sha256'] and sha(Path(exp['fbx']))==exp['fbx_sha256']
groups=['prior_study_packages','material_study_packages','local_study_packages','continuity_packages']
for group in [b['unrelated'],s['packages'],q['packages']]+[b[k] for k in groups]:
 for p,d in group.items():assert sha(R/p)==d,p
for row in b['external_files']:assert sha(R/row['path'])==row['sha256']
for row in b['selectors']:assert sha(Path(row['config']))==row['after_sha256']
maps=R/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps';assert sha(maps/'L_IslandJourney_V1.umap')==s['map_sha256'];assert sha(maps/'L_IslandJourney_V1_BuiltData.uasset')==s['built_data_sha256'];assert sha(Path(s['source']['source']))==s['source']['sha256']
p=Path(s['package']);assert sha(p)==s['package_sha256'];pkg=read(p)
for row in pkg['package_files']:assert sha(Path(row['path']))==row['sha256']
raw=[]
for folder in sorted((R/'gates/mcp').glob('aaa169-*')):
 if folder.name=='aaa169-checkpoint':continue
 raw += [(p,'gates/'+p.relative_to(R/'gates/mcp').as_posix()) for p in folder.rglob('*') if p.is_file()]
D=Path('D:/SeaplaneVR-Authoring/new-island/art-native')
for folder in sorted(D.glob('aaa169-*')):raw += [(p,'native/'+p.relative_to(D).as_posix()) for p in folder.rglob('*') if p.is_file()]
archive=H/'raw-evidence.zip';assert not archive.exists();manifest=[]
with zipfile.ZipFile(archive,'x',zipfile.ZIP_DEFLATED,compresslevel=3) as z:
 for p,name in sorted(raw,key=lambda x:x[1]):
  digest=sha(p);z.write(p,name);assert sha(p)==digest;manifest.append(dict(path=name,sha256=digest,bytes=p.stat().st_size))
with zipfile.ZipFile(archive) as z:
 for row in manifest:
  with z.open(row['path']) as f:assert hashlib.file_digest(f,'sha256').hexdigest()==row['sha256']
(H/'raw-evidence-manifest.json').write_text(json.dumps(dict(archive=archive.name,sha256=sha(archive),files=manifest),indent=2)+'\n')
allowed=set(b['unrelated'])|{'.gitattributes','docs/goals/GAME-STATE.md','docs/goals/NEW-ISLAND-PROMPT.md','scripts/game/new_island_rock_patch_native.py'};changed=set(subprocess.check_output(['git','diff','--name-only'],cwd=R).decode().splitlines());assert changed<=allowed,changed-allowed
r=dict(result='SHADER_STUDY_VERIFIED_PRODUCTION_EXACT',candidate_packages=len(q['packages']),candidate_signature=q['signature'],prior_study_packages=sum(len(b[k]) for k in groups),raw_archive_files=len(raw),production_packages=len(s['packages']),map_sha256=s['map_sha256'],built_data_sha256=s['built_data_sha256'],production_source_sha256=s['source']['sha256'],candidate_source_sha256=source['sha256'],unrelated=len(b['unrelated']),external=len(b['external_files']),selectors=len(b['selectors']),archive_payload_files=len(pkg['package_files']),package_sha256=s['package_sha256'],scope='Material-only specialization qualified unassigned. H168 source/mesh/LODs/collision unchanged; H160 map and current water-facet-1 remain selected. Next versioned delivery, then remaining art/play/stereo review.',whole_goal_accepted=False)
(H/'preservation.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
