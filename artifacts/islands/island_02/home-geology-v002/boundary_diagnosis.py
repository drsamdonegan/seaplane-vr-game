"""Read-only diagnosis of the original lighting-sector perimeter.

Reports exact endpoints for rebuilding, without changing production assets.
"""
from pathlib import Path
import json,numpy as np
H=Path(__file__).parent;P=H.with_name('home-geology-v001')
def main():
    vs=[];fs=[];offset=0
    for name in json.loads((P/'source-candidate.json').read_text())['original_sectors']:
        d=np.load(P/(name+'-source.npz'));v=d['vertices'].copy();v[:,:2]*=.525
        vs.extend(v);fs.extend(d['faces']+offset);offset+=len(v)
    v=np.array(vs);f=np.array(fs)
    _,ids,inv=np.unique(np.round(v*10000).astype(np.int64),axis=0,return_index=True,return_inverse=True);v=v[ids];f=inv[f]
    area=np.linalg.norm(np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]),axis=1)*.5;f=f[area>1e-8]
    edges=np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]);key=np.sort(edges,axis=1);_,idx,counts=np.unique(key,axis=0,return_index=True,return_counts=True);boundary=edges[idx[counts==1]]
    chart=np.c_[np.arctan2(v[:,1]-105,v[:,0])*250,v[:,2]]
    outgoing={}
    for a,b in boundary:outgoing.setdefault(int(a),[]).append(int(b))
    todo=set(map(tuple,boundary));loops=[]
    while todo:
        start=min(todo);a,b=start;loop=[int(a)]
        while True:
            assert (a,b) in todo;todo.remove((a,b));loop.append(int(b))
            if b==start[0]:break
            choices=[c for c in outgoing.get(int(b),[]) if (b,c) in todo]
            assert choices,(a,b)
            if len(choices)>1:
                before=chart[b]-chart[a]
                def turn(c):
                    after=chart[c]-chart[b];return np.arctan2(before[0]*after[1]-before[1]*after[0],np.dot(before,after))
                c=min(choices,key=turn)
            else:c=choices[0]
            a,b=int(b),int(c)
        loops.append(loop)
    rows=[]
    for loop in loops:
        q=chart[loop];signed=float(np.sum(q[:-1,0]*q[1:,1]-q[1:,0]*q[:-1,1])/2)
        rows.append(dict(vertex_ids=loop,vertices=len(loop),signed_chart_area_m2=signed,bounds_m=[v[loop].min(0).tolist(),v[loop].max(0).tolist()]))
    rows.sort(key=lambda x:abs(x['signed_chart_area_m2']),reverse=True)
    assert sum(len(loop)-1 for loop in loops)==len(boundary)
    report=dict(result='READ_ONLY_ORIGINAL_PERIMETER_DIAGNOSIS',boundary_edges=len(boundary),each_boundary_edge_walked_once=True,forked_outgoing={str(k):n for k,n in outgoing.items() if len(n)>1},loops=rows,interpretation='Directed original boundary circuits; inspect projection and touching fork junctions before treating these as triangulation polygons. Ray samples are not exact mesh boundaries.')
    (H/'boundary-diagnosis.json').write_text(json.dumps(report,indent=2));np.savez_compressed(H/'original-perimeter.npz',vertices=v,faces=f,boundary=boundary,chart=chart)
    print(json.dumps({**report,'loops':[{k:v for k,v in r.items() if k!='vertex_ids'} for r in rows]},indent=2))
if __name__=='__main__':main()
