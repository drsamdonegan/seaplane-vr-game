"""Locate the visible cliff surface on exact world-space camera rays."""
from pathlib import Path
import json,math,numpy as np
ROOT=Path(__file__).resolve().parents[2]

def main():
    folder=ROOT/'gates/environment-art-next/native/cliff68-render-ownership-1'
    receipt=json.loads((folder/'result.json').read_text());assert receipt['result']=='CLIFF_RENDER_OWNERSHIP_EXPORT_PASS'
    origin=np.array([5575.5,-19000.,295.]);rays=[]
    for pitch in [5,12,18,26,34]:
        for yaw in [5,15,25,35,45,55,65]:
            a,b=np.radians([pitch,yaw]);d=np.array([math.cos(a)*math.cos(b),math.cos(a)*math.sin(b),math.sin(a)])
            rays.append(dict(pitch=pitch,yaw=yaw,direction=d.tolist(),hits=[]))
    for row in receipt['meshes']:
        pose=np.array(row['world_transform']);assert np.array_equal(pose[3:7],[0,0,0,1])
        closest=np.full(len(rays),np.inf)
        for section in row['sections']:
            v=np.fromfile(folder/(section['stem']+'-positions.bin'),dtype='<f4').reshape(-1,3).astype(float)*pose[7:]+pose[:3]
            ids=np.fromfile(folder/(section['stem']+'-indices.bin'),dtype='<u4').reshape(-1,3)
            assert len(v)==section['vertices'] and len(ids)==section['triangles']
            lo,hi=v.min(0),v.max(0)
            for ri,ray in enumerate(rays):
                direction=np.array(ray['direction']);slab=np.stack([(lo-origin)/direction,(hi-origin)/direction]);near=slab.min(0).max();far=slab.max(0).min()
                if far<max(near,0):continue
                for start in range(0,len(ids),100000):
                    tri=v[ids[start:start+100000]];a=tri[:,0];e1=tri[:,1]-a;e2=tri[:,2]-a;h=np.cross(direction,e2);det=np.einsum('ij,ij->i',e1,h)
                    valid=np.abs(det)>1e-9;inv=np.zeros(len(det));inv[valid]=1/det[valid];s=origin-a;u=np.einsum('ij,ij->i',s,h)*inv;q=np.cross(s,e1);w=q@direction*inv;t=np.einsum('ij,ij->i',e2,q)*inv
                    valid&=(u>=-1e-8)&(w>=-1e-8)&(u+w<=1+1e-8)&(t>0)&(t<=50000)
                    if valid.any():closest[ri]=min(closest[ri],t[valid].min())
        for ray,t in zip(rays,closest):
            if np.isfinite(t):ray['hits'].append(dict(actor=row['actor'],label=row['label'],mesh=row['mesh'],distance_cm=float(t),point_cm=(origin+np.array(ray['direction'])*t).tolist()))
    for ray in rays:ray['hits'].sort(key=lambda h:h['distance_cm'])
    result=dict(result='RENDER_RAY_IDENTIFICATION',origin_cm=origin.tolist(),scope='Nearest LOD0 surface among the eleven inspected visible cliff actors. Exact ray angles; not screen-pixel/FOV, gameplay collision or full-world occlusion proof.',rays=rays)
    out=ROOT/'gates/environment-art-next/cliff68-ray-ownership.json';assert not out.exists();out.write_text(json.dumps(result,indent=2)+'\n')
    for ray in rays:
        print(ray['pitch'],ray['yaw'],[(h['actor'].rsplit('_',1)[-1],round(h['distance_cm']/100,2)) for h in ray['hits'][:2]])

if __name__=='__main__':main()
