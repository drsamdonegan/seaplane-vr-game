"""Check distinct UV chart boundary separation at a declared lightmap resolution."""
from pathlib import Path
import argparse, json, hashlib
import numpy as np

def main(source,out,resolution=2048,pixels=4,uv_channel='uv2'):
    d=np.load(source);uv=d[uv_channel].reshape(-1,3,2).astype(float);verts=d['loops'].reshape(-1,3)
    parent=list(range(len(uv)))
    def root(a):
        while parent[a]!=a:parent[a]=parent[parent[a]];a=parent[a]
        return a
    edge_map={}
    for i in range(len(uv)):
        for j,k in ((0,1),(1,2),(2,0)):
            endpoints=sorted(((int(verts[i,j]),*uv[i,j]),(int(verts[i,k]),*uv[i,k])))
            key=tuple(endpoints)
            edge_map.setdefault(key,[]).append((i,j,k))
    for entries in edge_map.values():
        for entry in entries[1:]:parent[root(entry[0])]=root(entries[0][0])
    boundary=[entries[0] for entries in edge_map.values() if len(entries)==1]
    a=np.array([uv[i,j] for i,j,k in boundary]);b=np.array([uv[i,k] for i,j,k in boundary])
    chart=np.array([root(i) for i,j,k in boundary]);gap=pixels/resolution
    bins={};low=np.floor((np.minimum(a,b)-gap)*128).astype(int);high=np.floor((np.maximum(a,b)+gap)*128).astype(int)
    for i,(lo,hi) in enumerate(zip(low,high)):
        for x in range(lo[0],hi[0]+1):
            for y in range(lo[1],hi[1]+1):bins.setdefault((x,y),[]).append(i)
    codes=[];n=len(a)
    for ids in bins.values():
        v=np.array(ids,dtype=np.int64);i,j=np.triu_indices(len(v),1);keep=chart[v[i]]!=chart[v[j]]
        codes.append(v[i[keep]]*n+v[j[keep]])
    pairs=np.unique(np.concatenate(codes));minimum=gap;violations=0
    def cross(x,y):return x[:,0]*y[:,1]-x[:,1]*y[:,0]
    def distance(p,s,t):
        v=t-s;u=np.clip(np.sum((p-s)*v,axis=1)/np.maximum(np.sum(v*v,axis=1),1e-30),0,1)
        return np.linalg.norm(p-(s+u[:,None]*v),axis=1)
    for start in range(0,len(pairs),40000):
        c=pairs[start:start+40000];i=c//n;j=c%n
        p,q,r,s=a[i],b[i],a[j],b[j]
        dist=np.minimum.reduce((distance(p,r,s),distance(q,r,s),distance(r,p,q),distance(s,p,q)))
        x1=cross(q-p,r-p);x2=cross(q-p,s-p);x3=cross(s-r,p-r);x4=cross(s-r,q-r)
        crossing=(x1*x2<0)&(x3*x4<0);dist[crossing]=0
        minimum=min(minimum,float(dist.min(initial=gap)));violations+=int(np.sum(dist<gap-1e-7))
    report=dict(status='PASS' if violations==0 else 'FAIL',source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
                resolution=resolution,required_padding_pixels=pixels,charts=len({root(i) for i in range(len(uv))}),
                boundary_edges=n,candidate_boundary_pairs=len(pairs),violating_boundary_pairs=violations,
                minimum_separation_pixels_capped_at_requirement=minimum*resolution,
                method='Exact shared mesh vertex plus UV endpoints define charts. Expanded bbox bins include all boundary pairs within the required gap; point-segment distances and segment crossings test distinct charts. Tolerance 1e-7 UV.')
    out.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('source',type=Path);p.add_argument('out',type=Path);a=p.parse_args();main(a.source,a.out)
