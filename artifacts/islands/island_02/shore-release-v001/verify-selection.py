"""Check the only external mutation after the complete preservation audit."""
from pathlib import Path
import json,hashlib,shutil
H=Path(__file__).parent;R=H.parents[3]
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
proof=H/'preservation.json';prior=H/'preservation-before-selection.json';assert not prior.exists();p=read(proof);assert p['result']=='INTEGRATED_PRESERVATION_PASS';shutil.copy2(proof,prior)
selected=read(H/'launcher-selection.json');rows=[]
for row in selected['selectors']:
 config=Path(row['config']);assert sha(config)==row['after_sha256'];assert read(config)['packaged_build']==row['selected_package'];rows.append(dict(path=str(config),sha256=sha(config),package=read(config)['packaged_build']))
assert len(rows)==2
saved=read(H/'production-manifest.json');assert sha(R/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap')==saved['map_sha256']
for name,digest in saved['packages'].items():assert sha(R/name)==digest
for name,digest in read(H/'baseline.json')['unrelated'].items():assert sha(R/name)==digest
p.update(selected_new_package=True,selected_existing_package_preserved=False,previous_archive_retained=True,post_selection=dict(prior_audit=prior.name,prior_audit_sha256=sha(prior),selectors=rows,scope='Fresh affected/source/external checks and linked historical preservation audit preceded selection. Afterwards only two launcher files were externally changed; both rechecked, plus current map, all24 selected packages and nineteen unrelated files.'))
proof.write_text(json.dumps(p,indent=2)+'\n');print('Selected launchers and final affected files verified.')
