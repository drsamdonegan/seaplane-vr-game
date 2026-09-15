from pathlib import Path
import numpy as np,json,bpy
from mathutils import Vector
from mathutils.geometry import intersect_ray_tri
H=Path(__file__).parent
def run():
    review=json.loads((H/'geometry-review.json').read_text());records=[]
    for row in review['records']:
        if not row['proper_intersections']:continue
        d=np.load(H/(row['name']+'.npz'));v=d['before_vertices'];f=d['triangles'];xy=v[:,:2]*[1,-1]-[0,161.16];theta=np.arctan2(xy[:,1],xy[:,0]);caps=np.zeros(len(f),bool)
        for col in (0,144):
            at=abs(np.arctan2(np.sin(theta-theta[col*232]),np.cos(theta-theta[col*232])))<1e-6;caps|=np.all(at[f],axis=1)
        vec=[Vector(p) for p in v];basehits=0;counts={'cap_cap':0,'cap_exterior':0,'exterior_exterior':0}
        def crosses(i,j):
            tri=[vec[int(x)] for x in f[j]]
            for k in range(3):
                start=vec[int(f[i,k])];end=vec[int(f[i,(k+1)%3])];direction=end-start
                if direction.length_squared<1e-16:continue
                p=intersect_ray_tri(*tri,direction,start,True)
                if p is not None and 1e-5<(p-start).dot(direction)/direction.length_squared<1-1e-5:return True
            return False
        for i,j in row['proper_intersections']:
            count=int(caps[i])+int(caps[j]);counts[['exterior_exterior','cap_exterior','cap_cap'][count]]+=1
            if crosses(i,j) or crosses(j,i):basehits+=1
        records.append(dict(name=row['name'],pairs=len(row['proper_intersections']),pair_classes=counts,same_pairs_crossing_before=basehits,cap_face_count=int(caps.sum())))
    result=dict(result='CROSSING_FACES_CLASSIFIED',records=records)
    (H/'crossing-diagnosis.json').write_text(json.dumps(result,indent=2)+'\n');return result
