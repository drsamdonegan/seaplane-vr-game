"""Verify retained island mesh dependencies against the current owned package."""
from pathlib import Path
import gzip,hashlib,json
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game')
H=Path(__file__).parent
BUILD=ROOT/'gates/journey-package/build-new-island-v35-c26-review-1'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
package=read(BUILD/'package.json')
assert package['result']=='PASS' and package['schema']=='journey-development-package-v2'
# finish-build performed the complete inventory check; the immediately following
# owned boot also rechecks it. This helper adds island-specific dependency coverage.
assert sha(ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap')=='cc4247d59d88dc66250384b1c9ede7dadb7f3549a4b2ee64668ca9acf9df6ae1'
world_path=Path('D:/SeaplaneVR-Authoring/new-island/art-native/aaa03-relief10-motion-1/world-before.json.gz')
world=json.loads(gzip.decompress(world_path.read_bytes()))
canopy=[]
for actor in world['actors'].values():
    if 'island_02:canopy_v2' not in actor['tags']:continue
    for c in actor['components'].values():
        if c.get('instance_count',0):canopy.append(dict(label=actor['label'],mesh=c['mesh'],instances=c['instance_count']))
assert len(canopy)==21 and sum(c['instances'] for c in canopy)==822
cooked_root=Path(package['cooked_root'])
cooked={Path(x['path']).relative_to(cooked_root).as_posix():x for x in package['cooked']}
def cooked_name(mesh):return 'SeaplaneVR/Content/'+mesh.split('.')[0].removeprefix('/Game/')+'.uasset'
required={cooked_name(c['mesh']) for c in canopy}
content=ROOT/'unreal/SeaplaneVR/Content'
terrain=list((content/'SeaplaneVR/Islands/Island02/Massing_V35').glob('SM_*.uasset'))
assert len(terrain)==18
required.update('SeaplaneVR/Content/'+p.relative_to(content).as_posix() for p in terrain)
required.add('SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap')
assert required<=set(cooked),sorted(required-set(cooked))
response=(BUILD/'cook-response.txt').read_text(encoding='utf-8-sig').replace('\\','/')
assert all(name in response for name in required)
result=dict(result='CURRENT_ISLAND_COOK_DEPENDENCIES_PASS',package_sha256=sha(BUILD/'package.json'),canonical_map_sha256=sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1.umap'),canopy=canopy,plant_instances=822,prototypes=21,terrain_meshes=18,cooked_dependencies={k:cooked[k] for k in sorted(required)},native_world_evidence=dict(path=str(world_path),sha256=sha(world_path)),scope='Current source bytes, cooked dependency inventory and IoStore response correspondence. Native world evidence is the prior inspected editor state; this is not packaged instance enumeration or played arrival.',whole_game_acceptance=False)
(H/'island-cook-verification.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({k:v for k,v in result.items() if k not in ('canopy','cooked_dependencies','native_world_evidence')}))
