"""Verify all diagnostic records, archive raw native evidence and preserve production."""
from pathlib import Path
import json,hashlib,zipfile,subprocess,math
from PIL import Image
H=Path(__file__).parent;R=H.parents[3];native=Path('D:/SeaplaneVR-Authoring/new-island/art-native')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
b=read(H/'baseline.json');s=b['saved'];captures=read(H/'comparisons.json');assert len(captures['finals'])==4
refined=read(H/'comparisons02.json');assert len(refined['finals'])==2
assert read(H/'close02.json')['result']=='COAST_CONTINUITY_RESTORED_CLOSED'
assert read(H/'close.json')['result']=='COAST_CONTINUITY_RESTORED_CLOSED'
raw=[];frame_count=0;dimensions=set()
for directory in sorted(native.glob('aaa165-*')):
 for p in directory.rglob('*'):
  if p.is_file():raw.append((p,'native/'+p.relative_to(native).as_posix()))
 for p in directory.glob('frame-*.json'):
  q=read(p);pose=q['requested'];assert sha(p.with_suffix('.png'))==q['sha256'];assert max(abs(q['cameraLocation'][k]-v) for k,v in zip(['x','y','z'],pose['camera_cm']))<.02
  assert max(abs((q['cameraRotation'][k]-v+180)%360-180) for k,v in zip(['pitch','yaw','roll'],pose['rotation_deg']))<.001;assert abs(q['cameraFOV']-90)<.001;frame_count+=1
  with Image.open(p.with_suffix('.png')) as im:dimensions.add(im.size)
assert frame_count==24
for q in captures['finals']:assert sha(H/(q['variant']+'-'+q['view']+'.png'))==q['sha256']
for q in refined['finals']:assert sha(H/(q['variant']+'02-'+q['view']+'.png'))==q['sha256']
for gate in ['aaa165-junction-material-native-1','aaa165-junction-material-native-2']:
 for p in (R/'gates/mcp'/gate).rglob('*'):
  if p.is_file():raw.append((p,gate+'/'+p.relative_to(R/'gates/mcp'/gate).as_posix()))
debug=R/'unreal/SeaplaneVR/Saved/ShaderDebugInfo/PCD3D_SM5'
for folder in debug.glob('M_JunctionBlend01_*'):
 for p in folder.rglob('*'):
  if p.is_file():raw.append((p,'failed-shader/'+p.relative_to(debug).as_posix()))
archive=H/'native-evidence.zip';assert not archive.exists();manifest=[]
with zipfile.ZipFile(archive,'x',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
 for p,name in raw:
  digest=sha(p);z.write(p,name,compress_type=zipfile.ZIP_STORED if p.suffix=='.png' else zipfile.ZIP_DEFLATED);assert sha(p)==digest;manifest.append(dict(path=name,sha256=digest,bytes=p.stat().st_size))
with zipfile.ZipFile(archive) as z:
 for row in manifest:
  with z.open(row['path']) as f:assert hashlib.file_digest(f,'sha256').hexdigest()==row['sha256']
(H/'native-evidence-manifest.json').write_text(json.dumps(dict(archive=archive.name,sha256=sha(archive),files=manifest),indent=2)+'\n')
packages={}
for filename in ['candidate.json','candidate02.json']:
 q=read(H/filename);assert q['compile_errors']==[];packages.update(q['packages'])
 for mi in q['instances']:assert mi['parameters']['scalar']['JunctionOriginalBed']==mi['original_bed']
for p,d in {**b['prior_study_packages'],**read(H/'shade-inspection-complete.json')['packages']}.items():assert sha(R/p)==d,p
for p,d in read(H/'candidate02-before-endpoint.json')['packages'].items():assert sha(H/(Path(p).name+'.before-endpoint.rollback'))==d
for p,d in {**b['unrelated'],**s['packages'],**packages}.items():assert sha(R/p)==d,p
assert len(packages)==6
for row in b['external_files']:assert sha(R/row['path'])==row['sha256']
for row in b['selectors']:assert sha(Path(row['config']))==row['after_sha256']
maps=R/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps';assert sha(maps/'L_IslandJourney_V1.umap')==s['map_sha256'];assert sha(maps/'L_IslandJourney_V1_BuiltData.uasset')==s['built_data_sha256']
assert sha(Path(s['source']['source']))==s['source']['sha256']
package_path=Path(s['package']);assert sha(package_path)==s['package_sha256'];package=read(package_path)
for row in package['package_files']:assert sha(Path(row['path']))==row['sha256']
allowed=set(b['unrelated'])|{'.gitattributes','docs/goals/GAME-STATE.md','docs/goals/NEW-ISLAND-PROMPT.md','scripts/game/new_island_rock_patch_native.py'}
changed=set(subprocess.check_output(['git','diff','--name-only'],cwd=R).decode().splitlines());assert changed<=allowed,changed-allowed
r=dict(result='JUNCTION_MATERIAL_EVIDENCE_VERIFIED_PRODUCTION_EXACT',native_frames=frame_count,dimensions=[list(x) for x in dimensions],finals=6,archive_files=len(raw),diagnostic_packages=packages,map_sha256=s['map_sha256'],built_data_sha256=s['built_data_sha256'],source_sha256=s['source']['sha256'],selected_production_packages=24,unrelated=19,external=31,selectors=2,archive_payload_files=51,package_sha256=s['package_sha256'],scope='Versioned combined-material study, helper route and six unassigned assets added. Coarse geometry unchanged. Full canonical world restored/reloaded before normal editor exit. H160 remains production. No production geometry/material change or cook, and no gameplay/performance acceptance.',whole_goal_accepted=False)
(H/'preservation.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({k:v for k,v in r.items() if k not in ['diagnostic_packages','scope']}))
