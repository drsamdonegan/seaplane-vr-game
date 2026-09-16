"""Carry exact qualified depth, shore materials and unchanged approved plant poses."""
from pathlib import Path
import gzip,hashlib,json,shutil
import numpy as np
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;OLD=H.with_name('massing-v034');Q=H.with_name('shoreline-cove-v001');REVIEW=H.with_name('shoreline-cove-v002');P=H.with_name('canopy-v026');PREV=P.with_name('canopy-v025')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(p,v):
    assert not p.exists(),p;p.write_text(json.dumps(v,indent=2)+'\n')
m=read(H/'manifest.json');assert sha(Path(m['source']))==m['source_sha256'];runtime=read(H/'runtime-config.json');atlas=read(Q/'depth-optics/manifest.json');records=[]
for row in m['meshes']:
    name=row['name'];a=np.load(H/(name+'.npz'));b=np.load(Q/'depth-inputs'/(name+'.npz'))
    for key in ('blender_vertices_m','unreal_vertices_cm','triangles'):assert np.array_equal(a[key],b[key]),(name,key)
    records.append(dict(name=name,sha256=sha(H/(name+'.npz')),submerged_triangles=int((a['unreal_vertices_cm'][a['triangles']][:,:,2].min(1)<0).sum())))
depth=read(OLD/'depth-config.json');depth.update(terrain_config='artifacts/islands/island_02/massing-v035/runtime-config.json',source_directory='artifacts/islands/island_02/massing-v035/depth-optics',native_expectations_sha256=sha(H/'native-expectations.json'),stage='QUALIFIED_COMPACT_SHORE_RETENTION_SOURCE')
write(H/'depth-config.json',depth);dest=H/'depth-optics';dest.mkdir(exist_ok=False)
for name in ('depth.npz','T_Island02_Bathymetry.png'):
    shutil.copy2(Q/'depth-optics'/name,dest/name);assert sha(dest/name)==sha(Q/'depth-optics'/name)
write(dest/'authoring-config.json',depth)
atlas.update(recipe_sha256=sha(dest/'authoring-config.json'),author_sha256=sha(Path(__file__)),terrain_source_sha256=m['source_sha256'],native_expectations_sha256=depth['native_expectations_sha256'],inputs=records,qualification_manifest_sha256=sha(Q/'depth-optics/manifest.json'),scope='All18 coordinates and triangles exactly match qualified compact shore optical inputs; PNG and arrays carried byte-for-byte.')
write(dest/'manifest.json',atlas)
write(H/'bathymetry-equivalence.json',dict(result='QUALIFIED_SHORE_COVE_DEPTH_EXACT_ON_V35',source_sha256=m['source_sha256'],qualified_source_sha256=m['qualified_source_sha256'],all18_coordinates_and_triangles_exact=True,image_sha256=atlas['image_sha256'],arrays_sha256=atlas['arrays_sha256'],meshes=records))
prepared=read(Q/'prepared.json');candidate=read(Q/'depth-native-config.json')
water=read(ROOT/'scripts/game/new_island_water_shore.json');water.update(depth)
water.update(candidate_parent=candidate['new_parent'],candidate_material=candidate['new_material'],texture=candidate['new_texture'],graph_signature=prepared['graph_signature'],packages=prepared['packages'],image_sha256=prepared['image_sha256'])
write(H/'water-shore-config.json',water)
water=read(ROOT/'scripts/game/new_island_water.json');water.update(candidate_parent=candidate['new_parent'],candidate_material=candidate['new_material'],stage='QUALIFIED_COMPACT_SHORE_DEPTH_RETAINED')
water['prepared_packages'].update(prepared['packages']);write(H/'water-config.json',water)
mat=read(Q/'material-prepared-v2.json');inspection=read(Q/'material-inspection-v2.json');qualified=json.loads(gzip.decompress((REVIEW/'qualified-world.json.gz').read_bytes()))
shore=dict(scope='all_qualified_shore_roles',terrain_source_sha256=m['source_sha256'],packages={'unreal/SeaplaneVR/Content/'+k:v for k,v in mat['packages'].items()},materials={},bindings=[],qualification='artifacts/islands/island_02/shoreline-cove-v002/qualification.json')
for kind,fact in inspection['facts'].items():
    prefix='/Game/SeaplaneVR/Islands/Island02/ShorelineCoveTransition_V2/'
    shore['materials'][kind]=dict(source=fact['instance'],material=prefix+'MI_'+kind+'.MI_'+kind,parent=prefix+'M_'+kind+'.M_'+kind,graph=dict(before=mat['proofs'][kind]['old_graph'],after=mat['proofs'][kind]['new_graph'],changed_custom_nodes=1))
for row in inspection['rows']:
    name=qualified['actors'][row['actor']]['label'].removeprefix('Island02_')
    assert name in {x['name'] for x in m['meshes']}
    shore['bindings'].append(dict(mesh=name,role=row['role'],kind=row['kind']))
assert len(shore['bindings'])==len({(x['mesh'],x['role']) for x in shore['bindings']})==52
write(H/'shore-transition-config.json',shore)
cp=read(PREV/'authoring-config.json');prior=read(PREV/'manifest.json')
cp.update(revision=26,source_directory='artifacts/islands/island_02/canopy-v026',terrain_config='../../artifacts/islands/island_02/massing-v035/runtime-config.json',terrain_sha256=m['source_sha256'],intent='All822 approved plants, prototype geometry and poses exactly unchanged from c25; complete V35 compact-shore terrain. Qualified86crown overlaps retained, not a spacing PASS.')
cp['reprojection'].update(qualified_source='artifacts/islands/island_02/shoreline-cove-v001/DriftwoodCove_ShorelineCove.blend',qualified_source_sha256=m['qualified_source_sha256'],placements_manifest='artifacts/islands/island_02/canopy-v025/manifest.json',placements_sha256=sha(PREV/'manifest.json'),previous_source_sha256=prior['source_sha256'],changed_placement_ids=[])
write(P/'authoring-config.json',cp)
(P/'DECISIONS.md').write_text('''# C26: unchanged approved plants on the compact shore revision

All 822 plants, 21 prototype geometries, placements, bounds and settings are retained
exactly from c25. The c25 decision concerning 86 overlapping crown pairs still applies;
it is a documented composition decision, not a spacing PASS. Only low-shore geometry
changes in the complete source. Root support and every original protected-prism criterion
are checked again when the complete source saves and reopens. SurfaceV9 ground remains.
''')
names=['new_island_art_pipeline.json','new_island_canopy_placement.py','new_island_lagoon.json','new_island_surfaces.json','new_island_water.json','new_island_shore_transition.json','new_island_water_shore.json']
write(H/'selector-baseline.json',{n:sha(ROOT/'scripts/game'/n) for n in names})
for n in names:(H/(n+'.before')).write_bytes((ROOT/'scripts/game'/n).read_bytes())
print(json.dumps(dict(result='V35_C26_RETENTION_RECIPES_STAGED',source_sha256=m['source_sha256'],matching_depth_exact=True,shore_roles=52,plant_changes=0,selectors_changed=False)))
