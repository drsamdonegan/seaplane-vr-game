from pathlib import Path
import numpy as np,json,hashlib
H=Path(__file__).parent;R=H.parents[3]
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
d=np.load(H/'depth-atlas.npz');old=np.load(H.with_name('bed-apron-v001')/'depth-atlas.npz');q=json.loads((R/'scripts/game/new_island_water_shore.json').read_text());n=q['size'];bounds=np.array(q['bounds_local_cm']);x,y=np.meshgrid(*(bounds[0,i]+(np.arange(n)+.5)*(bounds[1,i]-bounds[0,i])/n for i in (0,1)))
interior=(x*x+(y-16116)**2)<6000**2;corridor=(abs(x)<1200)&(y>=-2000)&(y<11000);rows={}
for label,mask in [('lagoon_core_radius60m',interior),('central_passage_width24m',corridor)]:
 rows[label]=dict(pixels=int(mask.sum()),raw_exact=bool(np.array_equal(d['depth_cm'][mask],old['depth_cm'][mask])),filtered_exact=bool(np.array_equal(d['filtered_depth_cm'][mask],old['filtered_depth_cm'][mask])))
 assert rows[label]['raw_exact'] and rows[label]['filtered_exact'],rows[label]
unchanged=~d['changed'];assert np.array_equal(d['depth_cm'][unchanged],old['depth_cm'][unchanged]);assert (d['depth_cm']<=old['depth_cm']).all();assert np.isfinite(d['filtered_depth_cm']).all()
out=dict(result='SHELF03_DEPTH_PRESERVATION_PASS',samples=rows,source_sha256=sha(H.with_name('coast-fracture-v001')/'native-expectations.npz'),changed_pixels=int(d['changed'].sum()),unchanged_raw_pixels_exact=True,scope='Depth data and filtering only. Not full new optics, moving aircraft collision, runtime texture sampling or final art acceptance.');(H/'atlas-verification.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
