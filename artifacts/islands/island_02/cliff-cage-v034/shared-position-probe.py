"""Diagnose every duplicate reference position with differing render coordinates."""
from pathlib import Path
import numpy as np,json
H=Path(__file__).parent;P=H.with_name('massing-v035');seen={};conflicts=[]
for path in sorted(P.glob('SM_Island02_*.npz')):
    actual=H/path.name if (H/path.name).exists() else path
    with np.load(actual) as d:v=d['blender_vertices_m'];ref=d['before_vertices'] if 'before_vertices' in d else v;f=d['triangles']
    used=np.zeros(len(v),bool);used[np.unique(f)]=True
    for i,(old,now) in enumerate(zip(ref,v)):
        key=old.astype(np.float64).tobytes();row=dict(mesh=path.stem,vertex=i,used=bool(used[i]),position=now.tolist())
        if key in seen:
            first=seen[key]
            if first['position']!=row['position']:conflicts.append(dict(first=first,second=row,reference=old.tolist(),distance_m=float(np.linalg.norm(np.array(first['position'])-now))))
            if row['used'] and not first['used']:seen[key]=row
        else:seen[key]=row
r=dict(result='DUPLICATE_REFERENCE_DIAGNOSIS',conflicts=conflicts,both_used=sum(x['first']['used'] and x['second']['used'] for x in conflicts),count=len(conflicts),maximum_distance_m=max((x['distance_m'] for x in conflicts),default=0))
(H/'shared-position-probe.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(dict(r,conflicts=conflicts[:8]),indent=2))
