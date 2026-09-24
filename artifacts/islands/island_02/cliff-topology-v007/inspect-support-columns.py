"""Read-only diagnosis of smooth support columns visible in source clays."""
from pathlib import Path
import numpy as np,json
H=Path(__file__).parent
d=np.load(H/'inspection.npz');f=d['triangles'];chart=d['chart'];support=np.load(H/'root-support-faces.npz');hit_ids=support['hit_face_ids'];gap=np.load(H/'selection-first-contact.npz')['radial_gap'];eligible=np.isfinite(gap)&(abs(gap)<5);faces=np.unique(hit_ids);faces=faces[eligible[faces]]
samples=np.load(H.with_name('cliff-cage-v068')/'footprint-samples.npz');ids=samples['plant_ids'];records=[]
for plant in np.unique(ids[np.isin(hit_ids,faces)]):
    selected=np.unique(hit_ids[(ids==plant)&np.isin(hit_ids,faces)]);p=chart[f[selected]].reshape(-1,2)
    records.append(dict(plant_id=int(plant),support_faces=len(selected),angle_bounds_degrees=np.degrees(p[:,0]/66).reshape(-1).take([np.argmin(p[:,0]),np.argmax(p[:,0])]).tolist(),height_bounds_m=[float(p[:,1].min()),float(p[:,1].max())],expanded_column_from_z_m=float(p[:,1].min()-1.5),expanded_arc_bounds_m=[float(p[:,0].min()-1.5),float(p[:,0].max()+1.5)]))
r=dict(result='PROTECTED_UPPER_COLUMNS_DIAGNOSED_READ_ONLY',selected_support_faces=len(faces),plants=len(records),records=records,scope='These actual support fans were excluded, with upper columns joined to the rim. This identifies a possible cause of smooth strips; it does not authorize changing roots or prove that each column is necessary for a simple chart.')
(H/'support-column-diagnostic.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
