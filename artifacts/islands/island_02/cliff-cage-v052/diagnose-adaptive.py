from pathlib import Path
import numpy as np,json
H=Path(__file__).parent
report=json.loads((H/'adaptive-v2-geometry.json').read_text());out=[]
def crossing(a,b):
    hits=[]
    e1,e2=b[1]-b[0],b[2]-b[0]
    for i in range(3):
        p=a[i];d=a[(i+1)%3]-p;h=np.cross(d,e2);det=e1@h
        if abs(det)<1e-16:continue
        s=p-b[0];u=(s@h)/det;q=np.cross(s,e1);w=(d@q)/det;t=(e2@q)/det
        if 1e-5<t<1-1e-5 and min(u,w,1-u-w)>1e-8:
            hits.append(dict(t=float(t),bary=[float(u),float(w),float(1-u-w)],point=(p+d*t).tolist(),det=float(det)))
    return hits
for record in report['records']:
    n=np.load(H/('adaptive-'+record['name']+'.npz'));v=n['vertices'].astype(float);r=n['reference_vertices'].astype(float);f=n['triangles'];parents=n['source_faces'];cap=int(n['source_cap_start']);xyz=v[f];areas=np.linalg.norm(np.cross(xyz[:,1]-xyz[:,0],xyz[:,2]-xyz[:,0]),axis=1)*.5
    pairs=[]
    for i,j in record['proper_intersections']:
        precise=crossing(xyz[i],xyz[j])+crossing(xyz[j],xyz[i])
        baseline=crossing(r[f[i]],r[f[j]])+crossing(r[f[j]],r[f[i]])
        pairs.append(dict(faces=[i,j],parents=parents[[i,j]].tolist(),cap=(parents[[i,j]]>=cap).tolist(),areas=areas[[i,j]].tolist(),centre=xyz[[i,j]].mean((0,1)).tolist(),precise=precise,reference=baseline))
    zeros=[]
    for i in np.flatnonzero(areas<=1e-10):zeros.append(dict(face=int(i),parent=int(parents[i]),vertices=xyz[i].tolist(),reference=r[f[i]].tolist(),weight=n['deformation_weight'][f[i]].tolist()))
    out.append(dict(name=record['name'],reported_hits=len(pairs),precise_hits=sum(bool(p['precise']) for p in pairs),baseline_hits=sum(bool(p['reference']) for p in pairs),zero_area=len(zeros),pairs=pairs,zeros=zeros))
(H/'adaptive-diagnosis.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps([{k:v for k,v in x.items() if k not in ['pairs','zeros']} for x in out],indent=2))
for x in out:
 print(x['name'],json.dumps(x['pairs'][:2],indent=2),json.dumps(x['zeros'][:2],indent=2))
