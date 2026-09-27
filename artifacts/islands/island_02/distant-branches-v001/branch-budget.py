"""Read-only positional bound for replacing tiny cones by an existing face."""
from pathlib import Path
import numpy as np,json
H=Path(__file__).parent

def closest(p,t):
    # Convex triangle: either its orthogonal interior projection or an edge point.
    a,b,c=t;u=b-a;v=c-a;n=np.cross(u,v);nn=n@n
    q=p-n*((p-a)@n/nn);g=np.array([[u@u,u@v],[u@v,v@v]])
    s=np.linalg.solve(g,np.array([(q-a)@u,(q-a)@v]))
    if s.min()>=0 and s.sum()<=1:return q
    candidates=[]
    for x,y in [(a,b),(b,c),(c,a)]:
        d=y-x;candidates.append(x+d*np.clip((p-x)@d/(d@d),0,1))
    return min(candidates,key=lambda x:np.linalg.norm(x-p))

def main():
    a=dict(np.load(H/'original-far.npz'));groups=json.loads((H/'welded-components.json').read_text());rows=[]
    for group in groups:
        if group['triangles']!=3 or group['vertices']!=4:continue
        ids=group['source_face_indices'];points=a['vertices_cm'][np.unique(a['faces'][ids])].astype(float);options=[]
        for fi in ids:
            triangle=a['vertices_cm'][a['faces'][fi]].astype(float)
            maximum=max(float(np.linalg.norm(p-closest(p,triangle))) for p in points)
            options.append((maximum,fi))
        maximum,fi=min(options);rows.append(dict(component=group['id'],source_faces=ids,retained_face=fi,max_surface_error_m=maximum))
    plan=json.loads((H.with_name('cliff-light-even-v001')/'home-canopy-plan.json').read_text())
    scales=np.array([i['scale'] for g in plan['groups'] for i in g['instances']])
    result=dict(result='DISTANT_BRANCH_POSITIONAL_BUDGET',simple_cones=len(rows),surface_error_m_percentiles={str(p):float(np.percentile([r['max_surface_error_m'] for r in rows],p)) for p in [0,25,50,75,90,100]},eligible_by_limit_mm={str(mm):sum(r['max_surface_error_m']<=mm/1000 for r in rows) for mm in [2,3,4,5,6,8]},home_instance_max_scale=float(scales.max()),home_max_anisotropy=float(np.max(scales.max(1)/scales.min(1))),proof='Candidate surface is one original triangle, so candidate-to-original positional error is zero. Distance to a convex triangle is convex; its maximum on each original triangle is bounded by its three vertices. Maximum vertex distance therefore bounds the complete original surface. Opposite winding does not alter the surface set. This does not bound UV, normals, wind displacement or pixels in arbitrary views.')
    (H/'branch-face-options.json').write_text(json.dumps(rows,indent=2)+'\n');(H/'branch-budget.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
if __name__=='__main__':main()
