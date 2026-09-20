"""Bind the current retained island meshes/materials to the new package's cooked inventory."""
from pathlib import Path
import gzip,json,hashlib,sys
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;BUILD=R/'gates/journey-package'/('build-'+(sys.argv[1] if len(sys.argv)>1 else 'new-island-water-mouth-1'));MANIFEST=sys.argv[2] if len(sys.argv)>2 else 'saved-manifest.json';OUTPUT=sys.argv[3] if len(sys.argv)>3 else 'island-cook-verification.json'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
package=read(BUILD/'package.json');assert package['result']=='PASS' and package['schema']=='journey-development-package-v2';promotion=read(H/MANIFEST);assert sha(R/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap')==promotion['map_sha256'];world=json.loads(gzip.decompress((H/'world-candidate.json.gz').read_bytes()));assert len(world['actors'])==594
cooked_root=Path(package['cooked_root']);cooked={Path(x['path']).relative_to(cooked_root).as_posix():x for x in package['cooked']};required={'SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap'};canopy=[];camp=[];labels=[]
def include(path):
 if isinstance(path,str) and path.startswith('/Game/'):required.add('SeaplaneVR/Content/'+path.split('.')[0][6:]+'.uasset')
for actor in world['actors'].values():
 if not(actor['label'].startswith('Island02_') or actor['label'] in ('GEN_Sea','SkyDome')):continue
 labels.append(actor['label'])
 for c in actor['components'].values():
  include(c.get('mesh'))
  for m in c.get('materials',[]):include(m)
  if actor['label'].startswith('Island02_Canopy_') and c.get('instance_count'):canopy.append(dict(label=actor['label'],mesh=c['mesh'],instances=c['instance_count']))
  if actor['label'].startswith('Island02_Camp_') and c.get('mesh'):camp.append(c['mesh'])
for row in read(H.with_name('leaf-shade-v001')/'surface-fields-verified.json')['lights'].values():include(row.get('light_function_material'))
water=read(H.with_name('water-mouth-v001')/'water-manifest.json');include(water['texture']);include(promotion['parent']);include('/Game/SeaplaneVR/Islands/Island02/FoliageNormals_V1Trial/T_LagoonReflection10');include('/Game/SeaplaneVR/Islands/Island02/LeafShade_V1Trial/T_BoughOcclusion01')
include('/Game/SeaplaneVR/Environment/CliffMaterialFinish_V4/T_Limestone_Base');include('/Game/SeaplaneVR/Environment/CliffMaterialFinish_V4/T_Limestone_Normal')
for path in read(H.with_name('leaf-polish-v001')/'coverage-proof.json')['textures'].values():include(path)
include('/Game/SeaplaneVR/Islands/Island02/GrassCoverage_V1Trial/T_BeachGrassAlpha01')
for row in read(H.with_name('lagoon-volume-v001')/'bounce-prepared.json')['proof'].values():
 if 'M_BedBounce01_0.' in row['parent']:continue
 include(row['parent'])
 for node in row['graph']['nodes']:include(node.get('properties',{}).get('texture'))
for node in read(H.with_name('beach-occlusion-v001')/'stone-prepared.json')['graph']['nodes']:include(node.get('properties',{}).get('texture'))
include(read(H.with_name('beach-occlusion-v001')/'prepared.json')['texture'])
for name in ('M_RivalSurface','M_Tracer','S_Gunshot'):include('/Game/SeaplaneVR/Combat/'+name)
include(promotion['parent'])
assert promotion['signature']==read(H/'candidate.json')['signature']
for node in read(H/'candidate.json')['graph']['nodes']:include(node.get('properties',{}).get('texture'))
sky=read(H.with_name('sky-composition-v001')/'material-prepared.json');include(sky['parent']);include(sky['texture'])
for node in sky['graph']['nodes']:include(node.get('properties',{}).get('texture'))
beach=read(H.with_name('beach-edge-v001')/'prepared2.json');include(beach['parent'])
for node in beach['graph']['nodes']:include(node.get('properties',{}).get('texture'))
for row in beach['textures'].values():include(row['path'])
include(water['texture']);include(promotion['material'])
for row in read(H.with_name('jetty-surface-v001')/'prepared3.json')['proof'].values():
 for node in row['graph']['nodes']:include(node.get('properties',{}).get('texture'))
for row in read(H.with_name('canopy-finish-v001')/'prepared.json')['proof'].values():
 for node in row['graph']['nodes']:include(node.get('properties',{}).get('texture'))
for row in read(H.with_name('jetty-surface-v001')/'prepared3.json')['textures'].values():include(row['path'])
include(promotion['parent']);include('/Game/SeaplaneVR/Islands/Island02/WaterBand_V1Trial/T_Entrance01')
include('/Game/SeaplaneVR/Islands/Island02/BedApron_V1Trial/SM_Island02_EntranceApron01');include('/Game/SeaplaneVR/Islands/Island02/BedApron_V1Trial/T_EntranceApron01_Bathymetry')
promotion['built_data']='/Game/SeaplaneVR/Maps/L_IslandJourney_V1_BuiltData'
if 'built_data' in promotion:
 include(promotion['built_data']);assert sha(R/'unreal/SeaplaneVR/Content'/(promotion['built_data'][6:]+'.uasset'))==promotion['built_data_sha256']
assert len(canopy)==21 and sum(c['instances'] for c in canopy)==1162 and len(camp)==3
assert required<=set(cooked),sorted(required-set(cooked));response=(BUILD/'cook-response.txt').read_text(encoding='utf-8-sig').replace('\\','/');assert all(name in response for name in required)
result=dict(result='CURRENT_COVE_COOK_DEPENDENCIES_PASS',package_sha256=sha(BUILD/'package.json'),canonical_map_sha256=promotion['map_sha256'],canopy=canopy,plant_instances=1162,prototypes=21,camp_meshes=camp,actors_covered=labels,cooked_dependencies={k:cooked[k] for k in sorted(required)},native_world_sha256=sha(H/'world-candidate.json.gz'),scope='Exact reviewed production source, direct island meshes/materials and caustic material present in current cooked inventory and IoStore response. Not packaged instance enumeration or played arrival.',whole_goal_accepted=False)
(H/OUTPUT).write_text(json.dumps(result,indent=2));print(json.dumps({k:v for k,v in result.items() if k not in ['canopy','camp_meshes','actors_covered','cooked_dependencies']}))
