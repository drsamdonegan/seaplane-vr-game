"""Independent float64 intersections for the failed external05/06 cap contact."""
from pathlib import Path
import numpy as np,json,hashlib,runpy
H=Path(__file__).parent;S=H.with_name('massing-v035')
def run():
    data=json.loads((H/'source-contact-rays.json').read_text())
    ray=next(r for r in data['rays'] if r['label']=='lower63-SM_Island02_Sector_05-lower-0')
    a=np.array(ray['start_m'])*[1,-1,1];b=np.array(ray['end_m'])*[1,-1,1];direction=b-a
    records=[];sources=[]
    for p in sorted(S.glob('SM_Island02_*.npz')):
        path=H/p.name if (H/p.name).exists() else p;d=np.load(path);v=d['blender_vertices_m'].astype(float);f=d['triangles'];tri=v[f]
        ids=np.flatnonzero(np.all(tri.max(1)>=np.minimum(a,b)-1e-9,axis=1)&np.all(tri.min(1)<=np.maximum(a,b)+1e-9,axis=1))
        x=tri[ids];e1=x[:,1]-x[:,0];e2=x[:,2]-x[:,0];cross=np.cross(direction,e2);det=np.einsum('ij,ij->i',e1,cross);valid=abs(det)>1e-14;inv=np.zeros(len(det));inv[valid]=1/det[valid]
        tvec=a-x[:,0];u=np.einsum('ij,ij->i',tvec,cross)*inv;q=np.cross(tvec,e1);w=np.einsum('j,ij->i',direction,q)*inv;t=np.einsum('ij,ij->i',e2,q)*inv
        valid&=(u>=-1e-9)&(w>=-1e-9)&(u+w<=1+1e-9)&(t>=0)&(t<=1)
        for k in np.flatnonzero(valid):
            point=a+t[k]*direction;records.append(dict(mesh=p.stem,face=int(ids[k]),parameter=float(t[k]),distance_m=float(t[k]*np.linalg.norm(direction)),hit_m=(point*[1,-1,1]).tolist(),barycentric=[float(1-u[k]-w[k]),float(u[k]),float(w[k])],triangle_blender_m=x[k].tolist()))
        sources.append(dict(mesh=p.stem,path=str(path),sha256=hashlib.sha256(path.read_bytes()).hexdigest()))
    records.sort(key=lambda r:r['parameter'])
    out=dict(result='EXTERNAL_CAP_FIRST_HIT_DIAGNOSIS',ray=ray,intersections=records,sources=sources,scope='Independent float64 segment intersections against all18 exact source triangle arrays; no native-derived expected actor and no acceptance threshold changed.')
    target=H/'contact-interface-proof.json';assert not target.exists();target.write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(dict(result=out['result'],intersections=records)))
if __name__=='__main__':run()
