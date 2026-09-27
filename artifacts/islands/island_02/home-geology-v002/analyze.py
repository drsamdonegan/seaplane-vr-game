"""Read the existing coastal mesh perimeter before rebuilding the wall topology."""
from pathlib import Path
import numpy as np,json
H=Path(__file__).parent;OLD=H.with_name('home-geology-v001')
pieces=[];tri=[];offset=0
for name in json.loads((OLD/'source-candidate.json').read_text())['original_sectors']:
    d=np.load(OLD/(name+'-source.npz'));v=d['vertices'].copy();v[:,:2]*=.525
    pieces.append(v);tri.append(d['faces']+offset);offset+=len(v)
v=np.concatenate(pieces);f=np.concatenate(tri);key=np.round(v*10000).astype(np.int64)
_,ids,remap=np.unique(key,axis=0,return_index=True,return_inverse=True);v=v[ids];f=remap[f]
area=np.linalg.norm(np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]),axis=1)*.5
f=f[area>1e-8]
e=np.sort(np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]),axis=1);e,c=np.unique(e,axis=0,return_counts=True);edge=e[c==1];assert c.max()==2
adj={}
for a,b in edge:adj.setdefault(int(a),[]).append(int(b));adj.setdefault(int(b),[]).append(int(a))
assert all(len(a)==2 for a in adj.values()),[(k,v[k].tolist(),a) for k,a in adj.items() if len(a)!=2][:10]
loops=[];todo=set(adj)
while todo:
    start=min(todo);loop=[start];prior=None;cur=start
    while True:
        nxt=next(n for n in adj[cur] if n!=prior)
        if nxt==start:break
        loop.append(nxt);prior,cur=cur,nxt
    todo-=set(loop);loops.append(loop)
rows=[]
for loop in loops:
    p=v[loop];a=np.arctan2(p[:,1]-105,p[:,0]);rows.append(dict(vertices=len(loop),bounds=[p.min(0).tolist(),p.max(0).tolist()],angle_range=[float(a.min()),float(a.max())],z_quantiles=np.quantile(p[:,2],[0,.1,.25,.5,.75,.9,1]).tolist()))
print(rows)
np.savez_compressed(H/'original-analysis.npz',vertices=v,faces=f,boundary=edge,**{'loop_'+str(i):x for i,x in enumerate(loops)});(H/'perimeter-analysis.json').write_text(json.dumps(rows,indent=2))
