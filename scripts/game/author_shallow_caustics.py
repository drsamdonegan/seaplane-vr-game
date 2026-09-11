"""Periodic refracted-ray density atlas for sheltered shallow-water light."""
from pathlib import Path
import hashlib,json,math
import numpy as np
from scipy.ndimage import gaussian_filter
from PIL import Image
ROOT=Path(__file__).resolve().parents[2]

def main():
    p=json.loads((ROOT/'scripts/game/shallow_caustics.json').read_text());cfg=p['texture']
    out=ROOT/p['source'];assert not out.exists();out.mkdir(parents=True)
    n=cfg['ray_grid'];size=cfg['interior_pixels'];cell=cfg['cell_pixels'];cols=cfg['columns'];frames=cfg['frames'];pad=(cell-size)//2
    y,x=np.mgrid[0:n,0:n].astype(np.float64);x=(x+.5)/n;y=(y+.5)/n
    def frame(t):
        dx=np.zeros_like(x);dy=np.zeros_like(y)
        for kx,ky,amplitude,frequency,phase in cfg['waves']:
            warp=cfg.get('phase_warp',0)
            a=math.tau*(x+2*y-t)+phase;b=math.tau*(-2*x+y+2*t)+phase*.7
            angle=math.tau*(kx*x+ky*y-frequency*t)+phase+warp*(np.sin(a)+.65*np.sin(b))
            v=np.cos(angle)*amplitude*math.tau/cfg['tile_cm']
            dx+=v*(kx+warp*(np.cos(a)-1.3*np.cos(b)))
            dy+=v*(ky+warp*(2*np.cos(a)+.65*np.cos(b)))
        focus=cfg['focal_depth_cm']*(1-1/cfg['refractive_index'])/cfg['tile_cm']
        # Paraxial refraction from the water-surface normal; wrap the periodic domain.
        u=((x-focus*dx)%1)*size-.5;v=((y-focus*dy)%1)*size-.5
        ix=np.floor(u).astype(np.int32);iy=np.floor(v).astype(np.int32);fx=u-ix;fy=v-iy
        density=np.zeros(size*size)
        for ox,oy,w in [(0,0,(1-fx)*(1-fy)),(1,0,fx*(1-fy)),(0,1,(1-fx)*fy),(1,1,fx*fy)]:
            ids=(((iy+oy)%size)*size+(ix+ox)%size).ravel()
            density+=np.bincount(ids,weights=w.ravel(),minlength=size*size)
        density=gaussian_filter(density.reshape(size,size)/(n/size)**2,cfg['filter_sigma_pixels'],mode='wrap')
        assert abs(float(density.mean())-1)<1e-10
        return np.rint(np.clip(density/cfg['density_encode_max'],0,1)*255).astype(np.uint8),density
    atlas=np.zeros((cell*(frames//cols),cell*cols),dtype=np.uint8);stats=[];first=None
    for i in range(frames):
        image,density=frame(i/frames)
        if i==0:first=image
        tile=np.pad(image,((pad,pad),(pad,pad)),mode='wrap');cx=(i%cols)*cell;cy=(i//cols)*cell;atlas[cy:cy+cell,cx:cx+cell]=tile
        stats.append(dict(frame=i,mean_density=float(density.mean()),maximum_density=float(density.max()),fraction_clipped=float((density>=cfg['density_encode_max']).mean())))
    endpoint,_=frame(1);assert np.array_equal(first,endpoint),'Exact quantized cyclic endpoint'
    path=out/'T_ShallowCausticsAtlas.png';Image.fromarray(atlas).save(path)
    Image.fromarray(first).save(out/'frame-000.png')
    proof=dict(generator='scripts/game/author_shallow_caustics.py',configuration=cfg,dimensions=list(atlas.shape[::-1]),sha256=hashlib.sha256(path.read_bytes()).hexdigest(),frames=stats,loop_endpoint_identical=True,provenance='Original deterministic numerical refraction-density source authored for this project; no third-party image input.',scope=p['intent'])
    (out/'manifest.json').write_text(json.dumps(proof,indent=2)+'\n');print(dict(path=str(path),sha256=proof['sha256'],loop_endpoint_identical=True))
if __name__=='__main__':main()
