"""Host-only regular XY height sampling from native mesh triangles near the berth."""
from pathlib import Path
import gzip,json
import numpy as np
ROOT=Path(__file__).resolve().parents[2];OUT=ROOT/'gates/water-discontinuity';SOURCE=ROOT/'gates/mcp/water-discontinuity-inspect-1/meshes.json.gz'
meshes={r['part']:np.asarray(r['source_triangles'])[:,:,:3] for r in json.loads(gzip.decompress(SOURCE.read_bytes()))}
xs=np.arange(5000,13001,25,dtype=float);ys=np.arange(-19000,-10999,25,dtype=float)
def raster(triangles):
    height=np.full((len(ys),len(xs)),-np.inf);counts=np.zeros_like(height,dtype=int)
    for t in triangles:
        xi=np.flatnonzero((xs>=t[:,0].min()-1e-6)&(xs<=t[:,0].max()+1e-6));yi=np.flatnonzero((ys>=t[:,1].min()-1e-6)&(ys<=t[:,1].max()+1e-6))
        if not len(xi) or not len(yi):continue
        x,y=np.meshgrid(xs[xi],ys[yi]);a,b,c=t;den=(b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1])
        if abs(den)<1e-8:continue
        u=((b[1]-c[1])*(x-c[0])+(c[0]-b[0])*(y-c[1]))/den;v=((c[1]-a[1])*(x-c[0])+(a[0]-c[0])*(y-c[1]))/den;w=1-u-v;inside=(u>=-1e-8)&(v>=-1e-8)&(w>=-1e-8)
        z=u*a[2]+v*b[2]+w*c[2];idx=np.ix_(yi,xi);height[idx]=np.maximum(height[idx],np.where(inside,z,-np.inf));counts[idx]+=inside
    return height,counts
beach,bc=raster(meshes['NavRuntime_SM_NAV_Beach']);floor,fc=raster(meshes['NavRuntime_SM_NAV_LagoonFloor']);overlap=np.isfinite(beach)&np.isfinite(floor);wet=overlap&(beach<0)&(floor<0);delta=beach[wet]-floor[wet]
np.savez_compressed(OUT/'substrate-grid.npz',xs=xs,ys=ys,beach=beach,floor=floor,beach_counts=bc,floor_counts=fc)
result=dict(result='SAMPLED',grid_step_cm=25,grid_size=[len(ys),len(xs)],domain_cm=[[5000,-19000],[13000,-11000]],overlap_samples=int(overlap.sum()),submerged_overlap_samples=int(wet.sum()),height_difference_beach_minus_floor_cm_quantiles={str(q):float(np.quantile(delta,q)) for q in [0,.01,.1,.5,.9,.99,1]},within_distance_cm={str(d):int((abs(delta)<d).sum()) for d in [.001,.02,1,10,100]},beach_above_floor=int((delta>0).sum()),beach_below_floor=int((delta<0).sum()),scope='Regular point samples in current native LOD0 geometry; not continuous intersection, rendered depth, selected LOD or runtime collision proof.')
(OUT/'substrate-grid.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
