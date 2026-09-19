"""Map actual render sections and their boundaries; source arrays are read-only."""
from pathlib import Path
import json,hashlib,numpy as np
H=Path(__file__).parent
all_rows=[]
for slot in (1,3,4):
 r=json.loads((H/('section'+str(slot)+'.json')).read_text())
 for row in r['files'].values():assert hashlib.sha256(Path(row['path']).read_bytes()).hexdigest()==row['sha256']
 v=np.fromfile(r['files']['positions']['path'],np.float32).reshape(-1,3)/100;f=np.fromfile(r['files']['indices']['path'],np.uint32).reshape(-1,3);n=np.fromfile(r['files']['normals']['path'],np.float32).reshape(-1,3)
 # Native FBX local positions use the actual actor-local coordinates; report both signs before selecting the study region.
 row=dict(slot=slot,min=v.min(0).tolist(),max=v.max(0).tolist(),positive_y=int(((v[:,1]>195)&(v[:,1]<240)&(v[:,0]>0)&(v[:,0]<65)).sum()),negative_y=int(((v[:,1]<-195)&(v[:,1]>-240)&(v[:,0]>0)&(v[:,0]<65)).sum()))
 all_rows.append(row)
 np.savez_compressed(H/('section'+str(slot)+'.npz'),vertices_m=v,triangles=f,normals=n)
(H/'section-bounds.json').write_text(json.dumps(all_rows,indent=2));print(json.dumps(all_rows,indent=2))
