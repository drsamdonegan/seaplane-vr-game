"""Carry the complete checked atlas and qualified canopy, leaving selectors unchanged."""
from pathlib import Path
import hashlib,json,shutil,math
import numpy as np
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game');HERE=Path(__file__).parent
OLD=HERE.with_name('massing-v033');Q=HERE.with_name('lagoon-shape-v002');CANOPY=HERE.with_name('canopy-v025')
CONTROL=ROOT/'gates/mcp/aaa02-shape-retention-source-1'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(p,v):
    assert not p.exists(),p
    p.write_text(json.dumps(v,indent=2)+'\n')

m=read(HERE/'manifest.json');runtime=read(HERE/'runtime-config.json');qualified=read(Q/'depth-optics/manifest.json')
assert sha(Path(m['source']))==m['source_sha256']
records=[]
for row in m['meshes']:
    name=row['name'];a=np.load(HERE/(name+'.npz'));b=np.load(Q/'depth-inputs'/(name+'.npz'))
    for key in ('blender_vertices_m','unreal_vertices_cm','triangles'):assert np.array_equal(a[key],b[key]),(name,key)
    records.append(dict(name=name,sha256=sha(HERE/(name+'.npz')),submerged_triangles=int((a['unreal_vertices_cm'][a['triangles']][:,:,2].min(1)<0).sum())))
depth=read(OLD/'depth-config.json');depth.update(terrain_config='artifacts/islands/island_02/massing-v034/runtime-config.json',source_directory='artifacts/islands/island_02/massing-v034/depth-optics',native_expectations_sha256=sha(HERE/'native-expectations.json'),stage='QUALIFIED_LAGOON_SHAPE_RETENTION_SOURCE')
write(HERE/'depth-config.json',depth);dest=HERE/'depth-optics';dest.mkdir(exist_ok=False)
for name in ('depth.npz','T_Island02_Bathymetry.png'):
    shutil.copy2(Q/'depth-optics'/name,dest/name);assert sha(dest/name)==sha(Q/'depth-optics'/name)
write(dest/'authoring-config.json',depth)
atlas=dict(qualified);atlas.update(recipe_sha256=sha(dest/'authoring-config.json'),author_sha256=sha(Path(__file__)),terrain_source_sha256=m['source_sha256'],native_expectations_sha256=depth['native_expectations_sha256'],inputs=records,qualification_manifest_sha256=sha(Q/'depth-optics/manifest.json'),scope='All18 coordinates/triangles equal the regenerated qualified ShapeV2 optical inputs. Carry matching PNG/arrays byte for byte.')
write(dest/'manifest.json',atlas)
write(HERE/'bathymetry-equivalence.json',dict(result='QUALIFIED_SHAPE_DEPTH_EXACT_ON_V34',source_sha256=m['source_sha256'],qualified_source_sha256=m['qualified_source_sha256'],all18_coordinates_and_triangles_exact=True,image_sha256=atlas['image_sha256'],arrays_sha256=atlas['arrays_sha256'],source_optical_comparison_sha256=sha(Q/'bathymetry-comparison.json'),meshes=records))
prepared=read(Q.with_name('lagoon-shape-depth-v001')/'prepared.json');candidate=read(Q.with_name('lagoon-shape-depth-v001')/'config.json')
water=read(ROOT/'scripts/game/new_island_water_shore.json');water.update(depth)
water.update(candidate_parent=candidate['new_parent'],candidate_material=candidate['new_material'],texture=candidate['new_texture'],graph_signature=prepared['graph_signature'],packages=prepared['packages'],image_sha256=prepared['image_sha256'])
write(HERE/'water-shore-config.json',water)
water=read(ROOT/'scripts/game/new_island_water.json');water.update(candidate_parent=candidate['new_parent'],candidate_material=candidate['new_material'],stage='QUALIFIED_LAGOON_SHAPE_DEPTH_RETAINED')
water['prepared_packages'].update(prepared['packages']);write(HERE/'water-config.json',water)
shore=read(ROOT/'scripts/game/new_island_shore_transition.json');shore['terrain_source_sha256']=m['source_sha256'];write(HERE/'shore-transition-config.json',shore)
cp=read(HERE.with_name('canopy-v024')/'authoring-config.json');prior=read(HERE.with_name('canopy-v024')/'manifest.json');plants=read(Q/'plant-manifest.json')
moves=[r['id'] for r in plants['changes']];assert len(moves)==703
spacing=[]
for i,a in enumerate(plants['placements']):
    for b in plants['placements'][i+1:]:
        required=cp['distribution']['spacing_factor']*(a['radius_m']+b['radius_m'])
        distance=math.dist(a['location_m'][:2],b['location_m'][:2])
        if distance+1e-6<required:spacing.append(dict(ids=[a['id'],b['id']],distance_m=distance,scatter_required_m=required,ratio=distance/required))
write(CANOPY/'spacing-diagnostic.json',dict(result='QUALIFIED_CROWN_OVERLAP_MEASURED',pairs=spacing,minimum_ratio=min(r['ratio'] for r in spacing),qualified_source_sha256=plants['source_sha256']))
cp.update(revision=25,source_directory='artifacts/islands/island_02/canopy-v025',terrain_config='../../artifacts/islands/island_02/massing-v034/runtime-config.json',terrain_sha256=m['source_sha256'],intent='All822 approved natural plants with exact qualified asymmetric lagoon poses and fuller small-tree crowns. Complete V34 terrain; original prototype geometry/materials preserved.')
cp['reprojection'].update(qualified_source='artifacts/islands/island_02/lagoon-shape-v002/DriftwoodCove_LagoonShape.blend',qualified_source_sha256=m['qualified_source_sha256'],placements_manifest='artifacts/islands/island_02/lagoon-shape-v002/plant-manifest.json',placements_sha256=sha(Q/'plant-manifest.json'),previous_source_sha256=prior['source_sha256'],changed_placement_ids=moves)
cp['qualified_crown_overlap']=dict(decision='artifacts/islands/island_02/canopy-v025/DECISIONS.md',pairs_below_original_scatter_metric=len(spacing),diagnostic_sha256=sha(CANOPY/'spacing-diagnostic.json'),qualified_visual_review_sha256=sha(Q/'visual-review.json'))
write(CANOPY/'authoring-config.json',cp)
(CANOPY/'DECISIONS.md').write_text(f'''# C25 — preserve the qualified overlapping canopy

The original scatter rule (centre distance >=0.59 times the sum of crown radii) is a
distribution heuristic, not a gameplay collision clearance. Applying it to the already
qualified ShapeV2 composition would reject intentional crown overlap. The reference
photos4,5,7 and compact photo4 show joined canopy masses and irregular openings; they are
not to scale, so physical plant spacing cannot be measured from those pixels.

The exact qualified source changes703poses, retains119 and widens the589 small-tree
crowns1.28x and raises them1.12x. The diagnostic measures{len(spacing)} pairs below the
original scatter rule; minimum measured ratio is{min(r['ratio'] for r in spacing):.9f}.
This is explicitly reported as a scatter exception, not a spacing PASS. No replacement
numeric threshold is invented. Qualified native aerial/waterline comparisons establish
the desired dense canopy; preserve that exact layout in c25.

Root support, root sink, minimum normal/height, maximum relief and protected gameplay
prisms retain their original criteria. All822 are rechecked. Native instance bounds,
routes and actual moving/performance review remain required. Forest ground exploration
is outside the current goal. This decision does not establish final AAA approval.
''')
names=['new_island_art_pipeline.json','new_island_canopy_placement.py','new_island_lagoon.json','new_island_surfaces.json','new_island_water.json','new_island_shore_transition.json','new_island_water_shore.json']
write(HERE/'selector-baseline.json',{n:sha(ROOT/'scripts/game'/n) for n in names})
for n in names:(HERE/(n+'.before')).write_bytes((ROOT/'scripts/game'/n).read_bytes())
pid=read(CONTROL/'blender-mcp-process.json')['pid']
write(CONTROL/'close-input.json',dict(tool='execute_blender_code',arguments=dict(code="import bpy,os,json,hashlib; from pathlib import Path; d=Path('C:/Users/User/Desktop/seaplane-vr-game/artifacts/islands/island_02/canopy-v025'); m=json.loads((d/'manifest.json').read_text()); p=Path(m['source']); assert os.getpid()=="+str(pid)+" and not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==p.resolve() and hashlib.sha256(p.read_bytes()).hexdigest()==m['source_sha256']; result=dict(result='CLEAN_QUALIFIED_SOURCE_CLOSE',pid=os.getpid(),source=bpy.data.filepath,dirty=bpy.data.is_dirty,objects=len(bpy.data.objects)); from bl_ext.user_default.mcp import mcp_to_blender_server; mcp_to_blender_server.stop()")))
print(json.dumps(dict(result='V34_C25_RETENTION_RECIPES_STAGED',source_sha256=m['source_sha256'],matching_optical_data_exact=True,crown_overlap_pairs=len(spacing),active_selectors_changed=False)))
