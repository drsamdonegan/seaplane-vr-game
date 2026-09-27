"""Read-only numerical ray references for the changed static coast, no flight."""
from pathlib import Path
import numpy as np,json
H=Path(__file__).parent
def main():
    d=np.load(H/'faired-geometry.npz');v=d['vertices'].astype(np.float32).astype(float);f=d['triangles'];t=v[f];e1=t[:,1]-t[:,0];e2=t[:,2]-t[:,0];out=[]
    def native(p):return [float(p[0]*100),float(-p[1]*100-9025),float(p[2]*100)]
    for a in [.05,.14,.28,.42,.58,.71]:
        radial=np.array([np.cos(a),np.sin(a),0.]);direction=radial
        for z in [8.,24.]:
            start=np.array([0,52.5,z])+40*radial;end=np.array([0,52.5,z])+175*radial;p=np.cross(np.broadcast_to(direction,e2.shape),e2);det=(e1*p).sum(1);valid=np.abs(det)>1e-12;inv=np.zeros(len(det));inv[valid]=1/det[valid]
            s=start-t[:,0];u=(s*p).sum(1)*inv;q=np.cross(s,e1);w=(q*direction).sum(1)*inv;distance=(q*e2).sum(1)*inv
            hit=valid&(u>=0)&(w>=0)&(u+w<=1)&(distance>=0)&(distance<=135);assert hit.any(),(a,z)
            closest=distance[hit].min();point=start+direction*closest
            out.append(dict(angle_rad=a,height_m=z,start_cm=native(start),end_cm=native(end),expected_cm=native(point)))
    (H/'contact-rays.json').write_text(json.dumps(out,indent=2));print('Prepared',len(out),'static rays for each collider')
if __name__=='__main__':main()
