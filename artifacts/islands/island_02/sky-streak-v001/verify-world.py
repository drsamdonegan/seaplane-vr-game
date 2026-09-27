"""Verify the archived native observations contain exactly one sky-binding change."""
from pathlib import Path
import json,gzip,hashlib
H=Path(__file__).parent;R=H.parents[3]
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
a=json.loads(gzip.decompress((H/'world-before.json.gz').read_bytes()))
b=json.loads(gzip.decompress((H/'production-world.json.gz').read_bytes()))
inspection=read(H/'inspection.json');material=read(H/'candidate.json')['material'];found=0
for actor in a['actors'].values():
 if inspection['sky'] in actor['components']:
  row=actor['components'][inspection['sky']]
  for field in ('materials','override_materials'):
   assert row[field]==[inspection['material']];row[field]=[material]
  found+=1
assert found==1 and a==b and len(b['actors'])==625
saved=read(H/'production-manifest.json')
assert saved['result']=='SKY_SEAM_SAVED_REOPENED'
assert sha(R/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap')==saved['map_sha256']
assert sha(R/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1_BuiltData.uasset')==saved['built_data_sha256']=='148e438ff455bf0e38e27abe7cba44cdf4364ba0e2d22675b210fd6b03b11589'
for path,digest in saved['packages'].items():assert sha(R/path)==digest
for row in read(H/'external-preserved.json')['files']:assert sha(R/row['path'])==row['sha256'],row['path']
receipt=dict(result='SAVED_WORLD_SKY_ONLY_PASS',actors=625,material_bindings_changed=1,all_other_observed_fields_exact=True,external_files_preserved=len(read(H/'external-preserved.json')['files']),map_sha256=saved['map_sha256'])
(H/'world-change-verification.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))
