"""Inspect material roles intersecting the submerged entrance region."""
from pathlib import Path
import numpy as np,json
H=Path(__file__).parent;d=np.load(H.with_name('shoreline-form-v001')/'native-expectations.npz');t=d['vertices_cm'][d['triangles']]/100;mi=d['material_indices'];mask=(t[:,:,1].min(1)<110)&(t[:,:,1].max(1)>35)&(t[:,:,2].min(1)<0)&(t[:,:,2].max(1)>-25);rows=[]
for k in range(5):
 q=t[mask&(mi==k)];rows.append(dict(slot=k,faces=len(q),bounds=[q.min((0,1)).tolist(),q.max((0,1)).tolist()] if len(q) else None))
(H/'source-material-regions.json').write_text(json.dumps(rows,indent=2)+'\n');print(json.dumps(rows))
