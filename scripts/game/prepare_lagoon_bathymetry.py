"""Rasterize inspected native seabed height into a linear, square-root depth map."""
from pathlib import Path
import gzip,hashlib,json
import numpy as np
from scipy.ndimage import gaussian_filter
from PIL import Image

ROOT=Path(__file__).resolve().parents[2]
def main():
    source=Path('D:/SeaplaneVR-Authoring/environment-gates/native/lagoon-depth-boundary-inspect-1/seabed.json.gz')
    dest=ROOT/'artifacts/environment/continuation/lagoon-bathymetry-v1';dest.mkdir(exist_ok=False)
    size=1024;bounds=np.array([[-40000.,-46000.],[40000.,30000.]])
    z=np.full((size,size),-4500.);coverage=np.zeros((size,size),bool)
    rows=json.loads(gzip.decompress(source.read_bytes()))
    for row in rows:
        for section in row['sections']:
            verts=np.asarray(section['vertices_cm']);tri=verts[np.asarray(section['indices']).reshape(-1,3)]
            xy=(tri[:,:,:2]-bounds[0])/(bounds[1]-bounds[0])*size-.5
            for t,p in zip(tri,xy):
                low=np.maximum(0,np.ceil(p.min(0)).astype(int));high=np.minimum(size-1,np.floor(p.max(0)).astype(int))
                if np.any(low>high):continue
                x,y=np.meshgrid(np.arange(low[0],high[0]+1),np.arange(low[1],high[1]+1))
                v0=p[1]-p[0];v1=p[2]-p[0];den=v0[0]*v1[1]-v0[1]*v1[0]
                if abs(den)<1e-9:continue
                dx=x-p[0,0];dy=y-p[0,1]
                u=(dx*v1[1]-dy*v1[0])/den;v=(v0[0]*dy-v0[1]*dx)/den
                inside=(u>=-1e-8)&(v>=-1e-8)&(u+v<=1+1e-8)
                height=t[0,2]+u*(t[1,2]-t[0,2])+v*(t[2,2]-t[0,2])
                region=z[low[1]:high[1]+1,low[0]:high[0]+1]
                np.maximum(region,np.where(inside,height,-np.inf),out=region)
                coverage[low[1]:high[1]+1,low[0]:high[0]+1]|=inside
    depth=np.clip(-z,0,5000);filtered=gaussian_filter(depth,1.,mode='nearest')
    encoded=np.rint(np.sqrt(filtered/5000)*255).astype(np.uint8)
    image=dest/'T_LagoonBathymetry.png';Image.fromarray(encoded).save(image)
    np.savez_compressed(dest/'native-depth.npz',depth_cm=depth,filtered_depth_cm=filtered,coverage=coverage)
    manifest=dict(source=str(source),source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),image_sha256=hashlib.sha256(image.read_bytes()).hexdigest(),size=size,bounds_cm=bounds.tolist(),encoding='linear R8; depth_cm = R * R * 5000',filter_sigma_pixels=1.,coverage_fraction=float(coverage.mean()),owners=[r['actor'] for r in rows],scope='Highest native opaque bed surface from four inspected owners. Water geometry, collision and physical provider unchanged. Outside atlas uses original scene depth.')
    (dest/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf-8');print(json.dumps(manifest))
if __name__=='__main__':main()
