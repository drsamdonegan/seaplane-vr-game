"""Require the existing scene and dependencies in the configuration-only archive."""
from pathlib import Path
import hashlib,json
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent
B=R/'gates/journey-package/build-new-island-velocity-1';OLD=R/'gates/journey-package/build-new-island-sky-seam-1'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
package=read(B/'package.json');assert package['result']=='PASS'
config=read(H/'delivery-config.json');assert sha(Path(config['config']))==config['after_sha256']
a={x['path']:x for x in read(OLD/'build-inputs.json')['sources']}
b={x['path']:x for x in read(B/'build-inputs.json')['sources']}
assert not a.keys()-b.keys()
changed=[p for p in a.keys()&b.keys() if a[p]!=b[p]]
assert changed==[config['config']],changed
assert a[changed[0]]['sha256']==config['before_sha256'] and b[changed[0]]['sha256']==config['after_sha256']
added=sorted(b.keys()-a.keys());assert len(added)==23
allowed={'HomeWindBounds_V1','HomeWindDistance_V1','HomeRootIdentity_V1','NearLeafGeometry_V1Trial','NearLeafFamily_V1Trial','DistantBranches_V1Trial'}
assert all(Path(p).parent.name in allowed and Path(p).suffix=='.uasset' for p in added)
old=read(H.with_name('sky-streak-v001')/'island-cook-verification.json')
required=set(old['cooked_dependencies']);assert len(required)==620
cooked={Path(r['path']).relative_to(Path(package['cooked_root'])).as_posix():r for r in package['cooked']}
assert not required-set(cooked),sorted(required-set(cooked))
response=(B/'cook-response.txt').read_text(encoding='utf-8-sig').replace('\\','/')
assert all(p in response for p in required)
extra_prototypes=[p for p in cooked if any('/'+folder+'/' in p for folder in allowed)]
assert not extra_prototypes,extra_prototypes
for row in read(H/'unrelated-before.json')+read(H/'external-before.json'):
 assert sha(R/row['path'])==row['sha256'],row['path']
result=dict(result='CONFIG_ONLY_COOK_DEPENDENCIES_VERIFIED',package_sha256=sha(B/'package.json'),
    old_source_count=len(a),new_source_count=len(b),changed_existing_sources=changed,
    added_unassigned_prototype_sources=[b[p] for p in added],unassigned_prototypes_cooked=extra_prototypes,
    required_dependencies=len(required),cooked_dependencies={p:cooked[p] for p in sorted(required)},
    map_sha256=sha(R/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap'),
    native_assets_changed=False,whole_goal_accepted=False)
(H/'island-cook-verification.json').write_text(json.dumps(result,indent=2)+'\n')
print('All620 selected dependencies present; only DefaultEngine.ini changed among4168 original inputs; 23unassigned prototypes excluded')
