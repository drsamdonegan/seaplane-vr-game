"""Classify failed finite-crossing pairs against their retained-source counterparts."""
from pathlib import Path
import bpy,numpy as np,json
from mathutils import Vector
from mathutils.geometry import intersect_ray_tri
OUT=Path(__file__).parent
def run():
    assert not bpy.data.is_dirty
    report=json.loads((OUT/'geometry-review.json').read_text());rows=[]
    for rec in report['records']:
        d=np.load(OUT/(rec['name']+'.npz'));f=d['triangles'];v=d['before_vertices'];vec=[Vector(x) for x in v]
        def crosses(i,j):
            tri=[vec[int(x)] for x in f[j]]
            for k in range(3):
                start=vec[int(f[i,k])];end=vec[int(f[i,(k+1)%3])];direction=end-start
                if direction.length_squared<1e-16:continue
                point=intersect_ray_tri(*tri,direction,start,True)
                if point is not None and 1e-5<(point-start).dot(direction)/direction.length_squared<1-1e-5:return True
            return False
        inherited=[];new=[]
        for i,j in rec['proper_intersections']:
            (inherited if crosses(i,j) or crosses(j,i) else new).append([i,j])
        rows.append(dict(name=rec['name'],candidate_pairs=len(rec['proper_intersections']),inherited_pairs=inherited,new_pairs=new))
    result=dict(result='CROSSING_BASELINE_CLASSIFICATION_ONLY',records=rows,qualification=False)
    (OUT/'crossing-classification.json').write_text(json.dumps(result,indent=2)+'\n')
    return dict(result=result['result'],counts=[dict(name=r['name'],inherited=len(r['inherited_pairs']),new=len(r['new_pairs'])) for r in rows])
