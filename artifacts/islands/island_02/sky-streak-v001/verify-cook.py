"""Preserve all previous selected dependencies and require the corrected sky pair."""
from pathlib import Path
import json,hashlib,gzip
H=Path(__file__).parent;R=H.parents[3];B=R/'gates/journey-package/build-new-island-sky-seam-1'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
package=read(B/'package.json');assert package['result']=='PASS';saved=read(H/'production-manifest.json')
assert saved['result']=='SKY_SEAM_SAVED_REOPENED'
assert sha(R/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap')==saved['map_sha256']
old=read(H.with_name('cliff-light-even-v001')/'island-cook-verification.json')
required=set(old['cooked_dependencies'])
required.discard('SeaplaneVR/Content/SeaplaneVR/Islands/Island02/SkyComposition_V1Trial/MI_RegionalSky01.uasset')
for p,d in saved['packages'].items():assert sha(R/p)==d;required.add(p.removeprefix('unreal/'))
cooked={Path(r['path']).relative_to(Path(package['cooked_root'])).as_posix():r for r in package['cooked']}
missing=sorted(required-set(cooked));assert not missing,missing
response=(B/'cook-response.txt').read_text(encoding='utf-8-sig').replace('\\','/');assert all(p in response for p in required)
world=json.loads(gzip.decompress((H/'production-world.json.gz').read_bytes()));assert len(world['actors'])==625
receipt=dict(result='INTEGRATED_COOK_DEPENDENCIES_PASS',map_sha256=saved['map_sha256'],package_sha256=sha(B/'package.json'),cooked_dependencies={p:cooked[p] for p in sorted(required)},actors=625,whole_goal_accepted=False)
(H/'island-cook-verification.json').write_text(json.dumps(receipt,indent=2)+'\n');print(len(required),'required cooked dependencies verified')
