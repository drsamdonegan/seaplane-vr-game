"""Read-only saved-source survey to focus the next crest inspection; no candidate edit."""
from pathlib import Path
import numpy as np,json,hashlib
H=Path(__file__).parent;manifest=json.loads((H/'source-manifest.json').read_text())
with (H/'candidate.npz').open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==manifest['candidate_sha256']
d=np.load(H/'candidate.npz');v=d['vertices'];f=d['triangles'];roles=d['material_indices'];cent=v[f].mean(1);xy=cent[:,:2]*[1,-1]-[0,161.16];radius=np.linalg.norm(xy,axis=1);angle=np.degrees(np.arctan2(xy[:,1],xy[:,0]))%360
parent_support=np.unique(np.load(H/'root-support-faces.npz')['hit_face_ids']);support=np.isin(d['parent_face_ids'],parent_support);assert support.sum()==len(parent_support)
rows=[]
for lo in range(180,231,5):
    mask=(angle>=lo)&(angle<lo+5)&(cent[:,2]>35)&(radius<110)&(roles==0);ids=np.flatnonzero(mask);t=v[f[ids]].astype(float);areas=np.linalg.norm(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]),axis=1)/2;length=np.max(np.stack([np.linalg.norm(t[:,a]-t[:,b],axis=1) for a,b in [(0,1),(1,2),(2,0)]]),axis=0);sp=np.flatnonzero(mask&support)
    rows.append(dict(angle_degrees=[lo,lo+5],rock_faces_above35m=len(ids),height_bounds_m=[float(cent[ids,2].min()),float(cent[ids,2].max())],radius_bounds_m=[float(radius[ids].min()),float(radius[ids].max())],surface_area_m2=float(areas.sum()),maximum_triangle_edge_m=float(length.max()),faces_with_edge_above050m=int((length>.5).sum()),actual_root_support_faces=len(sp),support_height_bounds_m=[float(cent[sp,2].min()),float(cent[sp,2].max())] if len(sp) else None))
r=dict(result='NEXT_CREST_READ_ONLY_SOURCE_SURVEY',source_sha256=manifest['source_sha256'],candidate_sha256=manifest['candidate_sha256'],source_changed=False,rows=rows,scope='Broad angular/radial/height filter includes shoulders and potentially receding sheets. Not a selected edit domain, first-hit inspection, root-clearance gate or full crest diagnosis. Fresh Blender inspection and actual crest-focused views are required before authoring.',next='Use the visible rounded shoulder above the ledge tree and the adjoining crest as the next reference-led shape target; locate actual sheet/rim material boundary and root support before choosing a connected patch.')
(H/'next-crest-survey.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
