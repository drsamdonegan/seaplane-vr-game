"""Select the saved and visually reviewed wooded-relief Journey package."""
from pathlib import Path
import json,hashlib,os
H=Path(__file__).parent;R=H.parents[3]
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert read(H/'runtime-verification.json')['result']=='PACKAGED_SCENERY_CAPTURED'
review=read(H/'visual-review.json');assert review['native_accepted_for_delivery'] and not review['packaged_review_pending'] and len(review['packaged_views_reviewed'])==6
for row in review['packaged_views_reviewed']:assert sha(H/row['file'])==row['sha256']
assert read(H/'cook-verification.json')['result']=='CURRENT_SCENERY_COOKED'
bp=R/'gates/journey-package/build-home-wooded-relief-2/package.json';package=read(bp);assert package['result']=='PASS'
for row in [package['build_process'],package['cook_response'],package['staged_inventory']]:assert sha(Path(row['path']))==row['sha256']
saved=read(H/'saved-manifest.json');assert sha(R/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap')==saved['map_sha256']
source=read(H/'source-manifest.json');assert sha(Path(source['source']))==source['sha256'] and sha(H/source['dressing_file'])==source['dressing_proposal_sha256']
for path,digest in saved['packages'].items():assert sha(R/path)==digest
for path,digest in read(H/'protected-current.json').items():assert sha(R/path)==digest,path
assert sha(R/'scripts/game/new_island_rock_patch_native.py')==read(H/'before.json')['dispatcher_sha256']
rows=[]
for folder in ['seaplane-vr-game','seaplane-vr-playtest']:
 path=Path('C:/Users/User/Desktop')/folder/'tools/psvr2/.local/machine.json';before=read(path);assert 'home-rocky-crown-1' in before['packaged_build']
 rows.append(dict(file=str(path),before=before,after=dict(before,packaged_build=package['archive'])))
for row in rows:
 path=Path(row['file']);tmp=path.with_suffix('.json.aaa227.tmp');assert not tmp.exists();tmp.write_text(json.dumps(row['after'],indent=2)+'\n',encoding='utf-8');os.replace(tmp,path);row['sha256']=sha(path)
(H/'delivery.json').write_text(json.dumps(dict(result='H227_WOODED_RELIEF_BUILD_SELECTED',archive=package['archive'],package_sha256=sha(bp),selectors=rows,map_sha256=saved['map_sha256'],source_sha256=source['sha256'],repair_workshop_launchers_unchanged=True,whole_goal_accepted=False),indent=2)+'\n',encoding='utf-8')
print(package['archive'])
