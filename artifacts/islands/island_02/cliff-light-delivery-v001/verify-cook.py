"""Verify the current integrated scene's direct assets and authored graph dependencies."""
from pathlib import Path
import json,gzip,hashlib
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent
B=R/'gates/journey-package/build-new-island-cliff-coverage-1'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
package=read(B/'package.json');assert package['result']=='PASS'
saved=read(H/'production-manifest.json');world=json.loads(gzip.decompress((H/'production-world.json.gz').read_bytes()))
assert len(world['actors'])==625
assert sha(R/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap')==saved['map_sha256']
root=Path(package['cooked_root']);cooked={Path(x['path']).relative_to(root).as_posix():x for x in package['cooked']}
required={'SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap'}
def include(p):
 if isinstance(p,str) and p.startswith('/Game/'):
  required.add('SeaplaneVR/Content/'+p.split('.')[0][6:]+'.uasset')
canopy=[];talus=[];shelf=[]
for a in world['actors'].values():
 for c in a['components'].values():
  include(c.get('mesh'))
  for p in c.get('materials',[]):include(p)
  if a['label'].startswith(('Island02_Canopy_','Island02_Understorey02_')) and c.get('instance_count'):canopy.append(dict(label=a['label'],instances=c['instance_count']))
 if 'BeachTalus' in a['label']:talus.append(a['label'])
 if a['label']=='Island02_CoastShelf03_TRIAL':shelf.append(a['label'])
# Every texture referenced by the inspected selected water/leaf material graphs.
water=read(H.with_name('arch-transmission-v001')/'CoherentVolume01.json')
shore=read(H.with_name('lagoon-light-delivery-v001')/'water-manifest.json')
for name,digest in water['packages'].items():
 row=dict(path=name,sha256=digest)
 path=row['path'].split('unreal/SeaplaneVR/Content/',1)[1]
 required.add('SeaplaneVR/Content/'+path)
 assert sha(R/row['path'])==row['sha256'],row['path']
for node in water['graph']['nodes']:include(node.get('properties',{}).get('texture'))
texture_proofs=[read(p) for p in H.with_name('volume-delivery-v001').glob('texture-bindings-*.json')];assert texture_proofs
for proof in texture_proofs:
 assert proof['result']=='ALL_WATER_TEXTURE_BINDINGS_EXACT' and proof['packages']==water['packages']
 for texture in proof['bindings'].values():include(texture)
cliff=read(H/'Coverage01.json');include(cliff['parent']);include(cliff['material']);include(read(H.with_name('reflected-caustics-v001')/'recipe.json')['atlas'])
for path,digest in cliff['packages'].items():
 required.add('SeaplaneVR/Content/'+path.split('unreal/SeaplaneVR/Content/',1)[1]);assert sha(R/path)==digest
for texture in cliff['texture_bindings'].values():include(texture)
for texture in read(H.with_name('reflected-caustics-v001')/'inspection.json')['textures'].values():include(texture)
beach=read(H.with_name('beach-limestone-v001')/'contact-candidate.json')
for row in read(H.with_name('beach-stone-delivery-v001')/'candidate.json')['packages']:
 # ShallowBlend01 replaces this old parent/instance pair. Preserve their bytes,
 # but require the selected replacement graph/textures and complete world below.
 assert sha(R/row['path'])==row['sha256']
 if row['path'].endswith(('/MI_MineralBeachScanned02.uasset','/M_MineralBeachScanned02.uasset')):continue
 required.add('SeaplaneVR/Content/'+row['path'].split('unreal/SeaplaneVR/Content/',1)[1])
graphs=[beach['graph'],cliff['graph'],water['graph'],read(H.with_name('shallow-colour-v001')/'volume-inspection.json')['graph']];include(water['parent']);include(water['material'])
leaf=read(H.with_name('leaf-silhouette-v001')/'edge-prepared.json')
for row in leaf.values():include(row['candidate']);graphs.append(row['graph'])
for graph in graphs:
 for node in graph['nodes']:include(node.get('properties',{}).get('texture'))
for name in ('M_RivalSurface','M_Tracer','S_Gunshot'):include('/Game/SeaplaneVR/Combat/'+name)
include(saved['built_data'])
assert sha(R/'unreal/SeaplaneVR/Content'/(saved['built_data'][6:]+'.uasset'))==saved['built_data_sha256']
assert len(canopy)==24 and sum(x['instances'] for x in canopy)==1757
proof=read(H.with_name('canopy-distance-v001')/'prepared.json');assert len(saved['canopy_meshes'])==18;assert set(saved['canopy_meshes'].values())=={x['candidate'] for x in proof.values()}
assert all('SeaplaneVR/Content/'+x['candidate'].split('.')[0][6:]+'.uasset' in required for x in proof.values())
assert len(shelf)==1 and len(talus)==12
include(shore['texture'])
for path,digest in saved['packages'].items():
 # All selected material packages stay exact.
 required.add('SeaplaneVR/Content/'+path.split('unreal/SeaplaneVR/Content/',1)[1])
 assert sha(R/path)==digest,path
arch=read(H.with_name('arch-shader-v001')/'candidate.json');include(arch['parent'])
for item in arch['instances']:include(item['material'])
arch_proofs=[read(p) for p in H.with_name('arch-delivery-v001').glob('arch-texture-bindings-*.json')];assert arch_proofs
for proof in arch_proofs:
 assert proof['result']=='ALL_ARCH_TEXTURE_BINDINGS_EXACT' and proof['packages']==arch['packages']
 for texture in proof['bindings'].values():include(texture)
blend=read(H.with_name('beach-output-v001')/'ShallowBlend01.json');include(blend['parent']);include(blend['material'])
for texture in blend['texture_bindings'].values():include(texture)
missing=sorted(required-set(cooked));assert not missing,missing
response=(B/'cook-response.txt').read_text(encoding='utf-8-sig').replace('\\','/')
assert all(p in response for p in required)
result=dict(result='INTEGRATED_COOK_DEPENDENCIES_PASS',map_sha256=saved['map_sha256'],package_sha256=sha(B/'package.json'),actors=625,canopy=canopy,shelf=shelf,talus=talus,cooked_dependencies={p:cooked[p] for p in sorted(required)},scope='Current full-world direct mesh/material dependencies, selected leaf/water graph textures and combat startup assets are in the cooked inventory and IoStore response. Full source/cook/archive hashes are verified separately; this is not played arrival.',whole_goal_accepted=False)
(H/'island-cook-verification.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(dict(result=result['result'],dependencies=len(required),actors=625,plants=1757)))
