from pathlib import Path
import numpy as np,json,hashlib
H=Path(__file__).parent;R=Path('C:/Users/User/Desktop/seaplane-vr-game');P=H/'guarded-40mm/pilot-A01';W=H/'four-lod/pilot-A01';a=json.loads((P/'export-1/manifest.json').read_text());b=json.loads((W/'export-1/manifest.json').read_text());assert len(a['rows'])==5 and len(b['rows'])==4;prior=json.loads((H/'guarded-40mm/source-verification.json').read_text());assert prior['final_triangle_geometry_flips']==prior['final_triangle_uv_flips']==0
def load(row):
 p=R/row['arrays'];assert hashlib.sha256(p.read_bytes()).hexdigest()==row['arrays_sha256'];return np.load(p)
for i in range(4):
 old=load(a['rows'][i]);new=load(b['rows'][i]);assert all(np.array_equal(old[k],new[k]) for k in old.files)
old=load(a['rows'][3]);last=load(a['rows'][4]);assert all(np.array_equal(old[k],last[k]) for k in old.files)
r=dict(result='FOUR_LOD_SOURCE_VERIFIED',four_retained_models_exact=True,removed_fifth_model_identical_to_fourth=True,geometry_and_uv_flips=0,leaf_components_retained=prior['leaf_components_retained'],source_sha256=b['blend_sha256']);(W/'source-verification.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
