from pathlib import Path
import json,hashlib
H=Path(__file__).parent;R=H.parents[3]
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
b=read(H/'baseline.json');s=b['saved'];packages=dict(s['packages'])
for key in ('prior_study_packages','material_study_packages','local_study_packages','continuity_packages','shader_packages'):packages.update(b[key])
for p,d in {**packages,**b['unrelated']}.items():assert sha(R/p)==d,p
for row in b['external_files']:assert sha(R/row['path'])==row['sha256']
for row in b['selectors']:assert sha(Path(row['config']))==row['after_sha256']
maps=R/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps';assert sha(maps/'L_IslandJourney_V1.umap')==s['map_sha256'] and sha(maps/'L_IslandJourney_V1_BuiltData.uasset')==s['built_data_sha256'];assert sha(Path(s['source']['source']))==s['source']['sha256']
p=Path(s['package']);assert sha(p)==s['package_sha256'];package=read(p)
for row in package['package_files']:assert sha(Path(row['path']))==row['sha256']
r=dict(result='INTEGRATED_PRESERVATION_PASS',packages=packages,unrelated=len(b['unrelated']),external=len(b['external_files']),selectors=len(b['selectors']),previous_payload_files=len(package['package_files']),previous_package_sha256=s['package_sha256'],previous_source_sha256=s['source']['sha256'],map_sha256=s['map_sha256'],built_data_sha256=s['built_data_sha256'],scope='Before the sole map promotion, all current/prior/candidate packages, source, old playable payload, selectors and unrelated files match their saved baselines.')
(H/'preservation-prepromotion.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({k:v for k,v in r.items() if k!='packages'}))
