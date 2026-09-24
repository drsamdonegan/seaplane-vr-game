"""Regenerate the optical atlas from complete V32, then compare qualified source data."""
from pathlib import Path
import hashlib,json,runpy,numpy as np
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game');HERE=ROOT/'artifacts/islands/island_02/massing-v032'
Q=HERE.parent/'shore-cap-v002/depth-optics'
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
p=json.loads((Q/'authoring-config.json').read_text())
p.update(terrain_config='artifacts/islands/island_02/massing-v032/runtime-config.json',source_directory='artifacts/islands/island_02/massing-v032/depth-optics',native_expectations_sha256=sha(HERE/'native-expectations.json'),stage='QUALIFIED_SHORE_DEPTH_RETENTION_SOURCE')
config=HERE/'depth-config.json';assert not config.exists()
config.write_text(json.dumps(p,indent=2)+'\n')
runpy.run_path(str(ROOT/'scripts/game/prepare_new_island_water_depth.py'))['main'](config)
before=np.load(Q/'depth.npz');after=np.load(HERE/'depth-optics/depth.npz');assert set(before.files)==set(after.files)
rows=[]
for name in before.files:
    a=before[name];b=after[name];assert np.array_equal(a,b),name
    rows.append(dict(array=name,exact=True,differing_values=0))
assert sha(Q/'T_Island02_Bathymetry.png')==sha(HERE/'depth-optics/T_Island02_Bathymetry.png')
result=dict(result='QUALIFIED_SHORE_DEPTH_EXACT_ON_V32',source_sha256=json.loads((HERE/'manifest.json').read_text())['source_sha256'],arrays=rows,image_sha256=sha(Q/'T_Island02_Bathymetry.png'),qualified_manifest_sha256=sha(Q/'manifest.json'),candidate_manifest_sha256=sha(HERE/'depth-optics/manifest.json'),reason='Full18 source raster regenerated with unchanged sampling and encoding, identical raw depth, filtered depth, coverage and PNG to the reviewed ShoreDepth_V1 input.')
(HERE/'bathymetry-equivalence.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result))
