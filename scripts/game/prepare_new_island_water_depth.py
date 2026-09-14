"""Derive an optical depth atlas from source arrays verified against native import expectations."""
from pathlib import Path
import hashlib,json
import numpy as np
from PIL import Image
ROOT=Path(__file__).resolve().parents[2]
CONFIG=ROOT/'scripts/game/new_island_water_depth.json'

def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()

def filtered_depth(depth,sigma):
    radius=int(4*sigma+.5);offset=np.arange(-radius,radius+1)
    weights=np.exp(-.5*(offset/sigma)**2);weights/=weights.sum()
    padded=np.pad(depth,((0,0),(radius,radius)),mode='edge')
    horizontal=sum(w*padded[:,i:i+depth.shape[1]] for i,w in enumerate(weights))
    padded=np.pad(horizontal,((radius,radius),(0,0)),mode='edge')
    return sum(w*padded[i:i+depth.shape[0],:] for i,w in enumerate(weights))

def main(config=CONFIG):
    config=Path(config)
    p=json.loads(config.read_text());terrain=json.loads((ROOT/p['terrain_config']).read_text())
    source=ROOT/terrain['source_directory'];manifest=json.loads((source/'manifest.json').read_text())
    assert sha(Path(manifest['source']))==manifest['source_sha256']
    expectation=source/'native-expectations.json';proof=json.loads(expectation.read_text())
    assert sha(expectation)==p.get('native_expectations_sha256','2b829200d986c1968fa19c9c755b6758321f56c6932e463a7a234b042960cbb5')
    dest=ROOT/p['source_directory'];dest.mkdir(exist_ok=False)
    size=p['size'];bounds=np.asarray(p['bounds_local_cm'],float)
    z=np.full((size,size),-float(p['uncovered_depth_cm']));coverage=np.zeros((size,size),bool)
    rows=[]
    for mesh in manifest['meshes']:
        path=source/(mesh['name']+'.npz');check=proof[mesh['name']]
        assert sha(path)==check['source_array_sha256']
        d=np.load(path);verts=d['unreal_vertices_cm'].astype(float);indices=d['triangles']
        assert np.array_equal(verts,np.asarray(check['vertices_cm'])) and len(indices)==check['triangles']
        tri=verts[indices];tri=tri[tri[:,:,2].min(1)<0]
        xy=(tri[:,:,:2]-bounds[0])/(bounds[1]-bounds[0])*size-.5
        for t,uv in zip(tri,xy):
            a=uv[1]-uv[0];b=uv[2]-uv[0];den=a[0]*b[1]-a[1]*b[0]
            if abs(den)<1e-9:continue
            low=np.maximum(0,np.ceil(uv.min(0)).astype(int));high=np.minimum(size-1,np.floor(uv.max(0)).astype(int))
            if np.any(low>high):continue
            x,y=np.meshgrid(np.arange(low[0],high[0]+1),np.arange(low[1],high[1]+1))
            dx=x-uv[0,0];dy=y-uv[0,1];u=(dx*b[1]-dy*b[0])/den;v=(a[0]*dy-a[1]*dx)/den
            height=t[0,2]+u*(t[1,2]-t[0,2])+v*(t[2,2]-t[0,2])
            inside=(u>=-1e-8)&(v>=-1e-8)&(u+v<=1+1e-8)&(height<=0)
            region=z[low[1]:high[1]+1,low[0]:high[0]+1]
            np.maximum(region,np.where(inside,height,-np.inf),out=region)
            coverage[low[1]:high[1]+1,low[0]:high[0]+1]|=inside
        rows.append(dict(name=mesh['name'],sha256=sha(path),submerged_triangles=len(tri)))
    depth=np.clip(-z,0,p['maximum_depth_cm']);filtered=filtered_depth(depth,p['filter_sigma_pixels'])
    encoded=np.rint(np.sqrt(filtered/p['maximum_depth_cm'])*255).astype(np.uint8)
    image=dest/'T_Island02_Bathymetry.png';Image.fromarray(encoded).save(image)
    np.savez_compressed(dest/'depth.npz',depth_cm=depth,filtered_depth_cm=filtered,coverage=coverage)
    (dest/'authoring-config.json').write_bytes(config.read_bytes())
    m=dict(result='ISLAND02_DEPTH_SOURCE_PASS',recipe_sha256=sha(config),author_sha256=sha(Path(__file__)),
           terrain_source_sha256=manifest['source_sha256'],native_expectations_sha256=sha(expectation),inputs=rows,
           image_sha256=sha(image),arrays_sha256=sha(dest/'depth.npz'),size=size,bounds_local_cm=bounds.tolist(),
           world_transform=terrain['world_transform'],encoding='linear R8 sqrt(depth_cm/5000)',coverage_fraction=float(coverage.mean()),
           scope='Highest source triangle strictly at/below physical Z0. Arch roof excluded; original deep-ocean floor supplies uncovered45m. Optical data only; no geometry or physics mutation.')
    (dest/'manifest.json').write_text(json.dumps(m,indent=2)+'\n');print(json.dumps({k:v for k,v in m.items() if k!='inputs'}))

if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser();parser.add_argument('--config',type=Path,default=CONFIG)
    main(parser.parse_args().config)
