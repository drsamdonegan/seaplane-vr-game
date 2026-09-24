"""Read-only orientation for the visible back-beach contact strip; no source edits."""
from pathlib import Path
import numpy as np,json
H=Path(__file__).parent;file=H.with_name('shore-finish-v001')/'native-expectations.npz';d=np.load(file);v=d['vertices_cm']/100;f=d['triangles'];m=d['material_indices'];p=v[f];centre=p.mean(1)
mask=(centre[:,0]>-36)&(centre[:,0]<-12)&(centre[:,1]>226)&(centre[:,1]<241)&(centre[:,2]>.7)&(centre[:,2]<4)
ids=np.flatnonzero(mask);tri=p[ids];cross=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]);areas=np.linalg.norm(cross,axis=1)/2
# Native coordinate reflection reverses handedness; magnitude is used for steepness.
nz=np.abs(cross[:,2])/np.maximum(2*areas,1e-9);rows=[]
for material in sorted(set(m[ids].tolist())):
 chosen=m[ids]==material;steep=chosen&(nz<.6)
 rows.append(dict(material=material,triangles=int(chosen.sum()),steep_triangles=int(steep.sum()),steep_area_m2=float(areas[steep].sum()),steep_face_ids=ids[steep].tolist(),normal_z_quantiles=np.quantile(nz[chosen],[0,.1,.5,.9,1]).tolist()))
report=dict(result='READ_ONLY_BACK_BEACH_CONTACT_SURVEY',source_archive=str(file),current_source_sha256='90f27c6cd901ce309cb46ff909b2a3337c49d741dcc56409474f16a3dfb2f63d',bounds_local_m=[[-36,226,.7],[-12,241,4]],rows=rows,scope='Source region behind the inspected close camera. Candidate faces for next material/contact diagnosis; not a proven defect attribution or an edit request to all listed faces.')
(H/'next-contact-survey.json').write_text(json.dumps(report,indent=2));print(json.dumps([{k:v for k,v in r.items() if k!='steep_face_ids'} for r in rows]))
