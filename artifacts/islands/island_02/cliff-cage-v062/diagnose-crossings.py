"""Read-only measurements of the rejected interpolation trial."""
from pathlib import Path
import numpy as np,json
H=Path(__file__).parent
def run():
    r=json.loads((H/'cubic-geometry.json').read_text());tri=[];baseline=[];offset=0;ends=[]
    for sector in ['04','05']:
        d=np.load(H/('cubic-SM_Island02_Sector_'+sector+'.npz'));tri.append(d['vertices'][d['triangles']]);baseline.append(d['reference_vertices'][d['triangles']]);offset+=len(d['triangles']);ends.append(offset)
    p=np.concatenate(tri).astype(float);b=np.concatenate(baseline).astype(float);rows=[]
    for a,c in r['proper_intersections']:
        ids=[a,c];s=p[ids];ref=b[ids];e=np.stack([s[:,1]-s[:,0],s[:,2]-s[:,1],s[:,0]-s[:,2]],axis=1);length=np.linalg.norm(e,axis=2);area=np.linalg.norm(np.cross(s[:,1]-s[:,0],s[:,2]-s[:,0]),axis=1)*.5;projected=abs(np.cross(s[:,1]-s[:,0],s[:,2]-s[:,0])[:,0])*.5
        rows.append(dict(faces=ids,sectors=['04' if k<ends[0] else '05' for k in ids],center_yz=[-float(s[:,:,1].mean()),float(s[:,:,2].mean())],area_m2=area.tolist(),yz_area_m2=projected.tolist(),longest_edge_m=length.max(1).tolist(),minimum_altitude_m=(2*area/length.max(1)).tolist(),max_delta_x_m=float(abs(s[:,:,0]-ref[:,:,0]).max())))
    # Connected clusters in metric Y/Z; identifies spatial repair scope, not a gate.
    centers=np.array([x['center_yz'] for x in rows]);parent=list(range(len(rows)))
    def root(i):
        while parent[i]!=i:i=parent[i]
        return i
    for i in range(len(rows)):
        for j in range(i):
            if np.linalg.norm(centers[i]-centers[j])<.75:parent[root(i)]=root(j)
    clusters={}
    for i,row in enumerate(rows):clusters.setdefault(root(i),[]).append(row)
    report=dict(result='REJECTED62_CROSSING_DIAGNOSIS',pairs=len(rows),records=rows,clusters=[dict(count=len(rr),center_yz=np.mean([x['center_yz'] for x in rr],axis=0).tolist(),bounds_yz=[np.min([x['center_yz'] for x in rr],axis=0).tolist(),np.max([x['center_yz'] for x in rr],axis=0).tolist()],minimum_altitude_m=min(min(x['minimum_altitude_m']) for x in rr)) for rr in clusters.values()])
    (H/'cubic-crossing-diagnosis.json').write_text(json.dumps(report,indent=2)+'\n');return {k:v for k,v in report.items() if k!='records'}
if __name__=='__main__':print(json.dumps(run(),indent=2))
