"""Full triangle UV overlap and directional density checks, not a visual bake pass."""
from pathlib import Path
import json, hashlib
import numpy as np

ROOT=Path(__file__).resolve().parents[2]
SOURCE=ROOT/'artifacts/environment/cliff-lightmap-uv-v2/comparison.npz'
OUT=ROOT/'gates/cliff-lightmap-uv'

def overlaps(a,b):
    edges=np.concatenate((np.roll(a,-1,axis=1)-a,np.roll(b,-1,axis=1)-b),axis=1)
    axes=np.stack((-edges[:,:,1],edges[:,:,0]),axis=2)
    lengths=np.linalg.norm(axes,axis=2)
    axes=axes/np.maximum(lengths[:,:,None],1e-30)
    pa=np.einsum('nvc,nac->nav',a,axes);pb=np.einsum('nvc,nac->nav',b,axes)
    interior=np.minimum(pa.max(2),pb.max(2))-np.maximum(pa.min(2),pb.min(2))
    return np.all((interior>1e-9)|(lengths<1e-15),axis=1)

def check(uv,points):
    n=len(uv);bins={};lo=np.floor(uv.min(1)*128).astype(int);hi=np.floor(uv.max(1)*128).astype(int)
    for i,(a,b) in enumerate(zip(lo,hi)):
        for x in range(a[0],b[0]+1):
            for y in range(a[1],b[1]+1):bins.setdefault((x,y),[]).append(i)
    codes=[]
    for ids in bins.values():
        if len(ids)<2:continue
        v=np.array(ids,dtype=np.int64);a,b=np.triu_indices(len(v),1);codes.append(v[a]*n+v[b])
    candidates=np.unique(np.concatenate(codes));bad=[]
    for start in range(0,len(candidates),40000):
        c=candidates[start:start+40000];a=c//n;b=c%n
        hit=overlaps(uv[a],uv[b]);bad.extend(np.stack((a[hit],b[hit]),axis=1).tolist())
    e1=points[:,1]-points[:,0];e2=points[:,2]-points[:,0]
    length=np.linalg.norm(e1,axis=1);axis=e1/length[:,None]
    x=np.sum(e2*axis,axis=1);y=np.linalg.norm(e2-x[:,None]*axis,axis=1)
    du=uv[:,1]-uv[:,0];dv=uv[:,2]-uv[:,0]
    valid=(length>1e-12)&(y>1e-12)
    jac=np.stack((du[valid]/length[valid,None],(dv[valid]-du[valid]*x[valid,None]/length[valid,None])/y[valid,None]),axis=2)
    singular=np.linalg.svd(jac,compute_uv=False)
    density=np.sqrt(singular[:,0]*singular[:,1]);area=length[valid]*y[valid]/2
    order=np.argsort(density);cdf=np.cumsum(area[order])
    return dict(triangles=n,candidate_pairs=len(candidates),overlapping_pairs=len(bad),first_overlap_pairs=bad[:20],all_overlap_pairs=bad,
                minimum_area_density_at_4096=float(density.min()*4096),
                minimum_directional_density_at_4096=float(singular[:,1].min()*4096),
                area_p05_density_at_4096=float(density[order][np.searchsorted(cdf,cdf[-1]*.05)]*4096),
                maximum_anisotropy=float((singular[:,0]/singular[:,1]).max()),
                collapsed_uv_faces=int(np.sum(singular[:,1]<=1e-14)),
                within_unit_square=bool((uv>=0).all() and (uv<=1).all()),
                padding_verified=False)

def main():
    t=np.array([[[0.,0.],[1.,0.],[0.,1.]]])
    assert overlaps(t,t+.1)[0] and not overlaps(t,t+2)[0]
    assert not overlaps(t,np.array([[[1.,0.],[1.,1.],[0.,1.]]]))[0]
    d=np.load(SOURCE);p=d['vertices'][d['loops'].reshape(-1,3)].astype(float)
    rows={key:check(d[key].reshape(-1,3,2).astype(float),p) for key in ('uv1','uv2')}
    report=dict(status='ANALYZED_NOT_NATIVE_ACCEPTED',method='All bbox-bin candidate pairs; convex SAT with normalized-axis interior tolerance 1e-9. Directional density from 3D-to-UV Jacobian singular values.',
                controls_pass=True,source_sha256=hashlib.sha256(SOURCE.read_bytes()).hexdigest(),layouts=rows)
    (OUT/'layout-verification.json').write_text(json.dumps(report,indent=2)+'\n')
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.collections import PolyCollection
    fig,axes=plt.subplots(1,2,figsize=(12,6))
    for ax,key,title in zip(axes,('uv1','uv2'),('Original UV1','Repacked UV2 derivative')):
        uv=d[key].reshape(-1,3,2)
        ax.add_collection(PolyCollection(uv,facecolors='#5bb8ca',edgecolors='none'))
        ax.set(xlim=(0,1),ylim=(0,1),title=title,aspect='equal')
    fig.tight_layout();fig.savefig(OUT/'layouts.png',dpi=160);plt.close(fig)
    print(json.dumps(report))

if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser();parser.add_argument('--source',type=Path);parser.add_argument('--out',type=Path)
    args=parser.parse_args()
    if args.source:SOURCE=args.source.resolve()
    if args.out:OUT=args.out.resolve();OUT.mkdir(parents=True,exist_ok=True)
    main()
