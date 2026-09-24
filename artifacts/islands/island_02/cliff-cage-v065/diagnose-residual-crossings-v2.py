"""Read-only attribution of the25 residual crossings after precision conditioning."""
from pathlib import Path
import numpy as np,json
H=Path(__file__).parent
d=np.load(H/'conditioned-union.npz');v=d['vertices'];ref=d['reference_vertices'];f=d['triangles'];parents=d['source_faces'];ranges=json.loads((H/'source-face-ranges.json').read_text())['records'];by={r['name']:r for r in ranges}
report=json.loads((H/'conditioned-geometry-review.json').read_text());original=np.load(H/'original-union.npz');ov=original['vertices'];of=original['triangles'];rows=[]
def crosses(a,b):
    points=[];e1,e2=b[1]-b[0],b[2]-b[0]
    for k in range(3):
        direction=a[(k+1)%3]-a[k];h=np.cross(direction,e2);det=e1@h
        if abs(det)<1e-16:continue
        s=a[k]-b[0];u=(s@h)/det;q=np.cross(s,e1);w=(direction@q)/det;t=(e2@q)/det
        if 1e-5<t<1-1e-5 and min(u,w,1-u-w)>1e-8:points.append((a[k]+t*direction).tolist())
    return points
for unit in report['units']:
    if not unit['proper_intersections']:continue
    indices=[]
    for name in unit['names']:
        r=by[name];indices.append(np.flatnonzero((parents>=r['source_face_start'])&(parents<r['source_face_start']+r['source_face_count'])))
    indices=np.concatenate(indices);ff=f[indices];pp=parents[indices]
    for aa,bb in unit['proper_intersections']:
        a=ff[aa];b=ff[bb];p1=int(pp[aa]);p2=int(pp[bb]);fresh=v.astype(np.float32)
        new64=crosses(v[a],v[b])+crosses(v[b],v[a]);new32=crosses(fresh[a].astype(float),fresh[b].astype(float))+crosses(fresh[b].astype(float),fresh[a].astype(float));base64=crosses(ref[a],ref[b])+crosses(ref[b],ref[a]);base32=crosses(ref[a].astype(np.float32).astype(float),ref[b].astype(np.float32).astype(float))+crosses(ref[b].astype(np.float32).astype(float),ref[a].astype(np.float32).astype(float))
        sources=[]
        for p in [p1,p2]:
            r=next(r for r in ranges if r['source_face_start']<=p<r['source_face_start']+r['source_face_count']);sources.append(dict(name=r['name'],face=p-r['source_face_start']))
        rows.append(dict(unit=unit['names'],output_faces=[aa,bb],source_faces=sources,original_parents_share_vertices=np.intersect1d(of[p1],of[p2]).tolist(),same_source_parent=p1==p2,original_parent_proper_crossings=crosses(ov[of[p1]],ov[of[p2]])+crosses(ov[of[p2]],ov[of[p1]]),conditioned_reference_float64_hits=base64,conditioned_reference_float32_hits=base32,deformed_float64_hits=new64,deformed_float32_hits=new32,maximum_y_displacement_m=float(abs(v[np.r_[a,b],1]-ref[np.r_[a,b],1]).max()),minimum_reference_edge_m=float(min(np.linalg.norm(np.roll(ref[a],1,axis=0)-ref[a],axis=1).min(),np.linalg.norm(np.roll(ref[b],1,axis=0)-ref[b],axis=1).min()))))
out=dict(result='RESIDUAL_VOLUME65_CROSSING_ATTRIBUTION',count=len(rows),rows=rows,float64_deformed_pairs=sum(bool(r['deformed_float64_hits']) for r in rows),float64_reference_pairs=sum(bool(r['conditioned_reference_float64_hits']) for r in rows),original_parent_pairs=sum(bool(r['original_parent_proper_crossings']) for r in rows),pairs_with_shared_original_parent_vertices=sum(bool(r['original_parents_share_vertices']) for r in rows),scope='No exclusions changed; the candidate remains rejected until repaired and the unchanged screen passes.')
(H/'residual-crossing-diagnosis-v2.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({k:x for k,x in out.items() if k!='rows'}));print(json.dumps([dict(source=r['source_faces'],point=r['deformed_float32_hits'],dy=r['maximum_y_displacement_m'],double=bool(r['deformed_float64_hits']),original=bool(r['original_parent_proper_crossings'])) for r in rows],indent=2))
