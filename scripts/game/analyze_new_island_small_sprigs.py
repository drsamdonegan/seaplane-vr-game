"""Recover full-tree sprig transforms from inspected source UV/topology data."""
from pathlib import Path
import hashlib,json
import numpy as np
BASE=Path('D:/SeaplaneVR-Authoring/new-island/aaa05-small-plants-source-1')
def main():
    inspection=json.loads((BASE/'inspection.json').read_text());arrays={}
    for row in inspection['rows']:
        p=Path(row['arrays']);assert hashlib.sha256(p.read_bytes()).hexdigest()==row['sha256'];arrays[row['name']]=np.load(p)
    full=arrays['tree_small_02_LOD1'];faces=np.flatnonzero(full['material']==1);starts=full['starts'][faces];lengths=full['lengths'][faces]
    loops=np.concatenate([np.arange(s,s+n) for s,n in zip(starts,lengths)]);uv=full['uv'][loops];vi=full['loops'][loops];xyz=full['vertices'][vi]
    templates={}
    for kind in 'abcd':
        a=arrays['tree_small_02_leaves_'+kind+'_LOD1'];points=a['vertices'][a['loops']];design=np.c_[points,np.ones(len(points))]
        templates[kind]=dict(a=a,points=points,design=design,pinv=np.linalg.pinv(design))
    cursor=0;records=[];worst=0.;uv_worst=0.;total=len(uv)
    while cursor<total:
        matches=[]
        for kind,t in templates.items():
            count=len(t['a']['uv'])
            if cursor+count>total:continue
            error=float(np.max(np.abs(uv[cursor:cursor+count]-t['a']['uv'])))
            if error<2e-6:matches.append((kind,count,error))
        if len(matches)!=1:raise RuntimeError(('Expected one complete template UV sequence',cursor,matches,uv[cursor:cursor+4].tolist()))
        kind,count,error=matches[0];t=templates[kind];target=xyz[cursor:cursor+count];matrix=t['pinv']@target
        delta=np.linalg.norm(t['design']@matrix-target,axis=1);maxerror=float(delta.max())
        assert maxerror<1e-4,(kind,cursor,maxerror)
        records.append(dict(kind=kind,matrix=matrix.tolist(),max_error_m=maxerror,loops=count,centroid=target.mean(0).tolist()))
        worst=max(worst,maxerror);uv_worst=max(uv_worst,error);cursor+=count
    result=dict(result='SMALL_SPRIG_TRANSFORMS_RECOVERED',source_inspection_sha256=hashlib.sha256((BASE/'inspection.json').read_bytes()).hexdigest(),
      sprigs=len(records),counts={k:sum(r['kind']==k for r in records) for k in 'abcd'},maximum_coordinate_error_m=worst,maximum_uv_error=uv_worst,
      source_leaf_loops=total,records=records)
    (BASE/'sprig-transforms.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k!='records'},indent=2))
if __name__=='__main__':main()
