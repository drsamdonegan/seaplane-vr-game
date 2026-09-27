from pathlib import Path
import json,numpy as np
H=Path(__file__).parent;P=H.with_name('home-lagoon-geology-v002')
d=np.load(H/'Beach02A/geometry.npz');v=(d['vertices'].astype(np.float32)*100).astype(float);f=d['triangles']
collapsed=int((np.linalg.norm(np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]),axis=1)==0).sum())
assert collapsed==0,collapsed
(H/'precision-inspection.json').write_text(json.dumps(dict(collapsed_triangles_at_native_centimetre_precision=collapsed)),encoding='utf-8')
(H/'render.py').write_text((P/'render.py').read_text().replace('HomeLagoonFourWalls.blend','HomeLagoonBeach.blend'),encoding='utf-8')
(H/'views.json').write_bytes((P/'views.json').read_bytes())
(H/'export.py').write_text((P/'export.py').read_text().replace('HomeLagoonFourWalls.blend','HomeLagoonBeach.blend').replace("'HomeLagoon_'+key+'_02'","'HomeLagoon_'+key+'_03'"),encoding='utf-8')
code=(P/'backing.py').read_text().replace('HomeLagoonFourWalls.blend','HomeLagoonBeach.blend').replace('HomeLagoonBacking_02','HomeLagoonBacking_03').replace('if z<=2.5:continue','if z<=2.5 or z>=40:continue')
# Keep only the active front-replacement study and its BVH helper.
start=code.index('def inspect():');end=code.index('def author():')
code=code[:start]+code[end:]
(H/'backing.py').write_text(code,encoding='utf-8')
print('Review scripts prepared; zero collapsed centimetre triangles.')
