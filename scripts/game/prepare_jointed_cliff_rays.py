"""CPU-only independent double-sided intersections for a Blender-authored face."""
from pathlib import Path
import hashlib,json,math
import numpy as np
ROOT=Path(__file__).resolve().parents[2]

def main(revision,source_directory=None,name='SM_ContinuousCliff_02B',output=None):
    source=ROOT/(source_directory or f'artifacts/environment/continuous-cliff-v{revision}/native-export')
    data=np.load(source/'source.npz')
    vertices=data['vertices'].astype(float)*[70,-70,100]+[0,-5700,0]
    triangles=vertices[data['faces']];a=triangles[:,0];e1=triangles[:,1]-a;e2=triangles[:,2]-a
    rays=[]
    for angle in np.linspace(-2,44,20):
        direction=np.array([math.cos(math.radians(angle)),-math.sin(math.radians(angle)),0])
        h=np.cross(direction,e2);det=np.einsum('ij,ij->i',e1,h)
        inv=np.divide(1,det,out=np.zeros_like(det),where=np.abs(det)>1e-10)
        for z in [.5,1,2,3,6,12,20,28,35]:
            start=np.array([0,-12700,z*100])+5000*direction;end=start+15000*direction
            s=start-a;u=np.einsum('ij,ij->i',s,h)*inv;q=np.cross(s,e1)
            v=q@direction*inv;t=np.einsum('ij,ij->i',e2,q)*inv
            valid=(np.abs(det)>1e-10)&(u>=0)&(v>=0)&(u+v<=1)&(t>=0)&(t<=15000)
            point=start+direction*t[valid].min() if valid.any() else None
            rays.append(dict(angle=float(angle),height_m=z,start=start.tolist(),end=end.tolist(),blocking_hit=bool(valid.any()),point_cm=point.tolist() if point is not None else None))
    out=ROOT/(output or f'gates/cliff-continuous/collision-rays{revision}.json');assert not out.exists()
    out.write_text(json.dumps(dict(fbx_sha256=hashlib.sha256((source/(name+'.fbx')).read_bytes()).hexdigest(),scope='Independent compact source triangle intersections, including 0.5/1/2/3m cliff-foot samples.',rays=rays),indent=2)+'\n')
    print(dict(rays=len(rays),hits=sum(r['blocking_hit'] for r in rays)))

if __name__=='__main__':
    import sys
    main(int(sys.argv[1]))
