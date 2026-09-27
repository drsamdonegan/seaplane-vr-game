"""Independent source geometry samples for static native collision qualification."""
from pathlib import Path
import gzip,json
import numpy as np
from scipy.spatial.transform import Rotation
H=Path(__file__).parent;P=H.with_name('home-canopy-composition-v002')
proof=json.loads((H/'source-final.json').read_text());proposal=json.loads((H/proof['proposal_file']).read_text())
rows=[]
for rock in proposal['rocks']:
    d=json.loads(gzip.decompress((P/('outcrop-mesh-%02d.json.gz'%rock['asset_index'])).read_bytes()))['sections'][0]
    p=rock['native_transform'];v=Rotation.from_quat(p[3:7]).apply(np.array(d['vertices'])*p[7:])+p[:3]
    t=v[np.array(d['triangles']).reshape(-1,3)];a=t[:,0];u=t[:,1]-a;w=t[:,2]-a
    normal=np.cross(u,w);area2=np.linalg.norm(normal,axis=1);normal/=np.maximum(area2[:,None],1e-12)
    centres=t.mean(1);ids=np.flatnonzero((normal[:,2]>.5)&(area2>50))
    assert len(ids)>20
    # Exclude near-degenerate source slivers below25cm2; these are removed by
    # native collision welding and do not define a stable surface probe.
    # Keep the physical2cm comparison tolerance unchanged.
    # Deterministic farthest-point coverage across upward-facing surface centres.
    chosen=[int(ids[np.argmax(centres[ids,2])])]
    for _ in range(19):
        dist=np.min(np.sum((centres[ids,None,:2]-centres[chosen][None,:,:2])**2,axis=2),axis=1)
        chosen.append(int(ids[np.argmax(dist)]))
    det=u[:,0]*w[:,1]-u[:,1]*w[:,0]
    for index in chosen:
        xy=centres[index,:2];q=xy-a[:,:2];safe=np.where(abs(det)>1e-9,det,np.nan)
        b=(q[:,0]*w[:,1]-q[:,1]*w[:,0])/safe;c=(u[:,0]*q[:,1]-u[:,1]*q[:,0])/safe
        inside=(b>=-1e-8)&(c>=-1e-8)&(b+c<=1+1e-8)
        z=a[:,2]+b*u[:,2]+c*w[:,2];assert inside.any()
        top=float(z[inside].max());rows.append(dict(rock=rock['name'],expected_cm=[*map(float,xy),top],source_triangle=index))
(H/'rock-contact-rays.json').write_text(json.dumps(rows,indent=2))
print(json.dumps(dict(rocks=len(proposal['rocks']),rays=len(rows))))
