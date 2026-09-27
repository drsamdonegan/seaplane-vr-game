"""Check all scene direct assets plus adapted material parents/textures in the cooked archive."""
from pathlib import Path
import json,gzip,hashlib
H=Path(__file__).parent;R=H.parents[3];B=R/'gates/journey-package/build-home-island-refresh-2'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
package=read(B/'package.json');assert package['result']=='PASS'
saved=read(H/'production-manifest.json');world=json.loads(gzip.decompress((H/'production-world.json.gz').read_bytes()))
assert len(world['actors'])==625
assert sha(R/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap')==saved['map_sha256']
cooked={Path(x['path']).relative_to(Path(package['cooked_root'])).as_posix():x for x in package['cooked']}
required={'SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap'}
def include(p):
 if isinstance(p,str) and p.startswith('/Game/'):required.add('SeaplaneVR/Content/'+p.split('.')[0][6:]+'.uasset')
used_materials=set()
for a in world['actors'].values():
 for c in a['components'].values():
  include(c.get('mesh'))
  for p in c.get('materials',[]):include(p);used_materials.add(p)
for record in read(H/'home-materials-created.json')+read(H/'home-light-created.json'):
 assert record['compile_errors']==[]
 if record['material'] in used_materials:include(record['parent']);include(record['material'])
graphs=[x['graph'] for x in read(H/'home-surface-sources.json')]+[read(H/'candidate.json')['graph']]
include(read(H/'candidate.json')['parent'])
for graph in graphs:
 for n in graph['nodes']:include(n.get('properties',{}).get('texture'))
for path,digest in saved['packages'].items():
 assert sha(R/path)==digest
 # Preserve the earlier unassigned Rock01 preview, but only selected materials
 # and their parents belong in the game cook. They were included above.
for name in ('M_RivalSurface','M_Tracer','S_Gunshot'):include('/Game/SeaplaneVR/Combat/'+name)
missing=sorted(required-set(cooked));assert not missing,missing
response=(B/'cook-response.txt').read_text(encoding='utf-8-sig').replace('\\','/')
assert all(p in response for p in required)
record=dict(result='INTEGRATED_COOK_DEPENDENCIES_PASS',map_sha256=saved['map_sha256'],package_sha256=sha(B/'package.json'),actors=625,home_plants=4695,cooked_dependencies={p:cooked[p] for p in sorted(required)},whole_goal_accepted=False)
(H/'island-cook-verification.json').write_text(json.dumps(record,indent=2)+'\n');print('Cooked dependencies verified:',len(required))
