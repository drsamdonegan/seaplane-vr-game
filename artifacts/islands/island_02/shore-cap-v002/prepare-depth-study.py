"""Read-only optical data for the complete, native-checked shore-cap preview.

No Blender geometry, native assets, canonical selectors or saved map are changed.
Assemble 16 exact retained arrays plus the two verified candidate arrays, then run
the existing optical rasterizer unchanged. This is not canonical integration.
"""
from pathlib import Path
import hashlib, importlib.util, json, runpy, shutil
import numpy as np
from PIL import Image

ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game')
HERE=ROOT/'artifacts/islands/island_02/shore-cap-v002'
OLD=ROOT/'artifacts/islands/island_02/massing-v031'
DATA=Path('D:/SeaplaneVR-Authoring/new-island')
PIN='10c1e2a8e480c4591fdd9b5a962789e357fcf440017ee847dde168c425d7760f'

def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def write(p,v):p.write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8')

def main():
    source=HERE/'DriftwoodCove_ShoreCap.blend';assert sha(source)==PIN
    export=read(HERE/'export-manifest.json');assert export['source_sha256']==PIN
    geometry=read(HERE/'geometry-review.json');assert geometry['source_sha256']==PIN
    assert geometry['all18_mesh_inventory_and_other16_geometry_exact']
    assert all(not r['proper_intersections'] for r in geometry['records'])
    native=read(DATA/'art-native/aaa04-cap-check-1/result.json')
    assert native['result']=='SHORE_CAP_CHECK_PASS_UNSAVED'
    imported=read(DATA/'art-native/aaa04-cap-import-1/result.json')
    assert imported['author_sha256']==sha(HERE/'native-pilot.py')
    assert imported['result']=='SHORE_CAP_IMPORTED_UNBOUND'
    assert read(DATA/'art-native/aaa04-cap-restore-1/result.json')['result']=='SHORE_CAP_EXACT_WORLD_RESTORED'
    oldproof=read(OLD/'native-expectations.json')
    newproof=read(HERE/'native-expectations.json');assert sha(HERE/'native-expectations.json')==export['expectations_sha256']
    rows=read(OLD/'manifest.json')['meshes'];assert len(rows)==18 and len(newproof)==2
    inputs=HERE/'depth-inputs-v2';inputs.mkdir(exist_ok=False)
    proof={};origins=[]
    for row in rows:
        name=row['name'];changed=name in newproof;folder=HERE if changed else OLD
        p=folder/(name+'.npz');d=np.load(p)
        vertices=(d['blender_vertices_m']*np.array([100,-100,100],np.float32)) if changed else d['unreal_vertices_cm']
        triangles=d['triangles']
        expected=(newproof if changed else oldproof)[name]
        assert np.array_equal(vertices,np.asarray(expected['vertices_cm']))
        if changed:
            receipt=next(r for r in imported['geometry'] if r['name']==name)
            assert receipt['maximum_coordinate_error_cm']==0 and receipt['triangles']==len(triangles)
            exported=next(r for r in export['meshes'] if r['name']==name)
            fingerprint=runpy.run_path(str(HERE.parent/'shore-contact-v001/topology.py'))['fingerprint']([(vertices,triangles)])
            assert fingerprint['unoriented_triangle_positions_sha256']==exported['triangle_positions_sha256']
            np.savez_compressed(inputs/p.name,unreal_vertices_cm=vertices,triangles=triangles)
        else:assert sha(p)==expected['source_array_sha256'] and len(triangles)==expected['triangles']
        if not changed:
            shutil.copy2(p,inputs/p.name);assert sha(inputs/p.name)==sha(p)
        proof[name]=dict(vertices_cm=vertices.tolist(),triangles=len(triangles),source_array_sha256=sha(inputs/p.name))
        origins.append(dict(name=name,array=p.relative_to(ROOT).as_posix(),sha256=sha(p),assembled_sha256=sha(inputs/p.name),candidate=changed))
    write(inputs/'native-expectations.json',proof)
    write(inputs/'manifest.json',dict(source=str(source),source_sha256=PIN,meshes=[dict(name=r['name']) for r in rows],scope='Read-only complete preview array assembly; not canonical source export',origins=origins))
    terrain=read(OLD/'runtime-config.json');terrain['source_directory']=inputs.relative_to(ROOT).as_posix()
    terrain['stage']='READ_ONLY_SHORE_CAP_DEPTH_INPUTS'
    write(HERE/'depth-terrain-config.json',terrain)
    original=read(OLD/'bathymetry-equivalence/authoring-config.json')
    keys=('feature_id','size','bounds_local_cm','maximum_depth_cm','uncovered_depth_cm','filter_sigma_pixels','border_blend_uv','minimum_ray_cosine')
    config={k:original[k] for k in keys}
    config.update(stage='UNIMPORTED_SHORE_CAP_DEPTH_STUDY',terrain_config=(HERE/'depth-terrain-config.json').relative_to(ROOT).as_posix(),source_directory=(HERE/'depth-optics').relative_to(ROOT).as_posix(),native_expectations_sha256=sha(inputs/'native-expectations.json'))
    write(HERE/'depth-config.json',config)
    raster=ROOT/'scripts/game/prepare_new_island_water_depth.py'
    spec=importlib.util.spec_from_file_location('retained_optical_rasterizer',raster)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    module.main(HERE/'depth-config.json')
    before=np.load(OLD/'bathymetry-equivalence/depth.npz');after=np.load(HERE/'depth-optics/depth.npz')
    comparisons=[]
    for key in ('depth_cm','filtered_depth_cm','coverage'):
        a=before[key];b=after[key];mask=a!=b;y,x=np.nonzero(mask)
        comparisons.append(dict(array=key,differing_values=int(mask.sum()),maximum_difference=float(np.max(np.abs(a.astype(float)-b.astype(float)))),pixel_bounds_xy=None if not len(x) else [[int(x.min()),int(y.min())],[int(x.max()),int(y.max())]]))
    old_image=OLD/'bathymetry-equivalence/T_Island02_Bathymetry.png'
    new_image=HERE/'depth-optics/T_Island02_Bathymetry.png'
    a=np.asarray(Image.open(old_image));b=np.asarray(Image.open(new_image));assert a.shape==b.shape==(1024,1024)
    summary=dict(result='SHORE_CAP_COMPLETE_OPTICAL_DEPTH_COMPARISON',source_sha256=PIN,rasterizer_sha256=sha(raster),inputs=origins,arrays=comparisons,previous_image_sha256=sha(old_image),candidate_image_sha256=sha(new_image),encoded_pixels_changed=int(np.count_nonzero(a!=b)),native_water_mutations=False,retained=False,scope='Actual 1024px derived depth differs where the connected shoreline was lowered. This proves the old atlas is stale for the candidate; it does not isolate the visible pale strip or prove new optics visually acceptable. Native texture-only comparison remains required.')
    write(HERE/'depth-comparison.json',summary)
    print(json.dumps({k:v for k,v in summary.items() if k!='inputs'}))

if __name__=='__main__':main()
