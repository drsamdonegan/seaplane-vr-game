"""Carry checked optical data and approved plant placement into the exact snapshot."""
from pathlib import Path
import hashlib,json,shutil
import numpy as np
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game');HERE=Path(__file__).parent
OLD=HERE.parent/'massing-v032';Q=HERE.parent/'inner-face-v003';CANOPY=HERE.parent/'canopy-v024'
CONTROL=ROOT/'gates/mcp/aaa02-inner-retention-source-1'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(p,v):
    assert not p.exists(),p
    p.write_text(json.dumps(v,indent=2)+'\n')

m=read(HERE/'manifest.json');runtime=read(HERE/'runtime-config.json');qualified=read(Q/'depth-optics/manifest.json')
assert sha(Path(m['source']))==m['source_sha256']
assert read(Q/'bathymetry-equivalence.json')['result']=='INNER_FACE_V3_COMPLETE_DEPTH_EXACT_TO_V32'
records=[]
for row in m['meshes']:
    name=row['name'];a=np.load(HERE/(name+'.npz'));b=np.load(Q/'depth-inputs-v2'/(name+'.npz'))
    for key in ('blender_vertices_m','unreal_vertices_cm','triangles'):assert np.array_equal(a[key],b[key]),(name,key)
    records.append(dict(name=name,sha256=sha(HERE/(name+'.npz')),submerged_triangles=int((a['unreal_vertices_cm'][a['triangles']][:,:,2].min(1)<0).sum())))
depth=read(OLD/'depth-config.json');depth.update(terrain_config='artifacts/islands/island_02/massing-v033/runtime-config.json',source_directory='artifacts/islands/island_02/massing-v033/depth-optics',native_expectations_sha256=sha(HERE/'native-expectations.json'),stage='QUALIFIED_INNER_FRAGMENT_RETENTION_SOURCE')
write(HERE/'depth-config.json',depth);dest=HERE/'depth-optics';dest.mkdir(exist_ok=False)
for name in ('depth.npz','T_Island02_Bathymetry.png'):
    shutil.copy2(Q/'depth-optics'/name,dest/name);assert sha(dest/name)==sha(Q/'depth-optics'/name)
write(dest/'authoring-config.json',depth)
atlas=dict(qualified);atlas.update(recipe_sha256=sha(dest/'authoring-config.json'),author_sha256=sha(Path(__file__)),terrain_source_sha256=m['source_sha256'],native_expectations_sha256=depth['native_expectations_sha256'],inputs=records,
    qualification_manifest_sha256=sha(Q/'depth-optics/manifest.json'),scope='Exact complete18-mesh geometry comparison to the fully regenerated InnerFaceV3 optical input. Same coordinates/triangles and raster recipe; qualified PNG and arrays carried byte-for-byte into this canonical source.')
write(dest/'manifest.json',atlas)
write(HERE/'bathymetry-equivalence.json',dict(result='QUALIFIED_INNER_DEPTH_EXACT_ON_V33',source_sha256=m['source_sha256'],qualified_source_sha256=m['qualified_source_sha256'],all18_coordinates_and_triangles_exact=True,image_sha256=atlas['image_sha256'],arrays_sha256=atlas['arrays_sha256'],source_optical_equivalence_sha256=sha(Q/'bathymetry-equivalence.json'),meshes=records))
water=read(ROOT/'scripts/game/new_island_water_shore.json');water.update(depth);write(HERE/'water-shore-config.json',water)
shore=read(ROOT/'scripts/game/new_island_shore_transition.json');shore['terrain_source_sha256']=m['source_sha256'];write(HERE/'shore-transition-config.json',shore)
cp=read(HERE.parent/'canopy-v023/authoring-config.json');plants=read(HERE.parent/'canopy-v023/manifest.json')
cp.update(revision=24,source_directory='artifacts/islands/island_02/canopy-v024',terrain_config='../../artifacts/islands/island_02/massing-v033/runtime-config.json',terrain_sha256=m['source_sha256'],intent='All822 approved natural plants and exact placements retained with qualified interrupted inner limestone and corrected cap normals in complete V33 terrain.')
cp['reprojection'].update(qualified_source='artifacts/islands/island_02/inner-face-v003/DriftwoodCove_InnerFace.blend',qualified_source_sha256=m['qualified_source_sha256'],placements_manifest='artifacts/islands/island_02/canopy-v023/manifest.json',placements_sha256=sha(HERE.parent/'canopy-v023/manifest.json'),previous_source_sha256=plants['source_sha256'])
write(CANOPY/'authoring-config.json',cp)
names=['new_island_art_pipeline.json','new_island_canopy_placement.py','new_island_lagoon.json','new_island_surfaces.json','new_island_water.json','new_island_shore_transition.json','new_island_water_shore.json']
write(HERE/'selector-baseline.json',{n:sha(ROOT/'scripts/game'/n) for n in names})
for n in names:(HERE/(n+'.before')).write_bytes((ROOT/'scripts/game'/n).read_bytes())
write(CONTROL/'close-input.json',dict(tool='execute_blender_code',arguments=dict(code="import bpy,os,json,hashlib; from pathlib import Path; d=Path('C:/Users/User/Desktop/seaplane-vr-game/artifacts/islands/island_02/canopy-v024'); m=json.loads((d/'manifest.json').read_text()); p=Path(m['source']); assert os.getpid()==3776 and not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==p.resolve() and hashlib.sha256(p.read_bytes()).hexdigest()==m['source_sha256']; result=dict(result='CLEAN_QUALIFIED_SOURCE_CLOSE',pid=os.getpid(),source=bpy.data.filepath,dirty=bpy.data.is_dirty,objects=len(bpy.data.objects)); from bl_ext.user_default.mcp import mcp_to_blender_server; mcp_to_blender_server.stop()")))
print(json.dumps(dict(result='V33_RETENTION_RECIPES_STAGED',source_sha256=m['source_sha256'],exact_qualified_optical_data=True,active_selectors_changed=False)))
