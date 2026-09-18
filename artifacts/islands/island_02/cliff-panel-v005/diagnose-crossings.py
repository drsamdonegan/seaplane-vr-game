from pathlib import Path
import numpy as np,json
H=Path(__file__).parent
def cross(a,b):
    hits=[];e1,e2=b[1]-b[0],b[2]-b[0]
    for k in range(3):
        start=a[k];direction=a[(k+1)%3]-start;h=np.cross(direction,e2);det=e1@h
        if abs(det)<1e-16:continue
        s=start-b[0];u=(s@h)/det;q=np.cross(s,e1);w=(direction@q)/det;t=(e2@q)/det
        if 1e-5<t<1-1e-5 and min(u,w,1-u-w)>1e-8:hits.append((start+t*direction).tolist())
    return hits
def run():
    d=np.load(H/'candidate.npz');v=d['vertices'];ref=d['reference_vertices'];f=d['triangles'];pairs=json.loads((H/'geometry-check.json').read_text())['proper_crossings'];q=json.loads((H/'config.json').read_text());parent=np.load(H.parent/q['parent_source'].split('/')[0]/'candidate.npz');rows=[]
    for i,j in pairs:
        p,qf=int(d['parent_faces'][i]),int(d['parent_faces'][j]);a=parent['vertices'][parent['triangles'][p]].astype(float);b=parent['vertices'][parent['triangles'][qf]].astype(float)
        rows.append(dict(faces=[i,j],source_faces=[p,qf],source_shared_vertices=np.intersect1d(parent['triangles'][p],parent['triangles'][qf]).tolist(),centroids=[v[f[k]].mean(0).tolist() for k in (i,j)],intersection_points=cross(v[f[i]].astype(float),v[f[j]].astype(float))+cross(v[f[j]].astype(float),v[f[i]].astype(float)),reference_intersections=cross(ref[f[i]].astype(float),ref[f[j]].astype(float))+cross(ref[f[j]].astype(float),ref[f[i]].astype(float)),source_intersections=cross(a,b)+cross(b,a),current_vertices=[v[f[k]].tolist() for k in (i,j)],reference_vertices=[ref[f[k]].tolist() for k in (i,j)]))
    r=dict(result='PANEL_CROSSINGS_DIAGNOSED',rows=rows,reference_pair_hits=sum(bool(x['reference_intersections']) for x in rows),source_pair_hits=sum(bool(x['source_intersections']) for x in rows));(H/'crossing-diagnosis.json').write_text(json.dumps(r,indent=2)+'\n');return {k:v for k,v in r.items() if k!='rows'}|dict(first_rows=rows[:2])
if __name__=='__main__':print(json.dumps(run(),indent=2))
