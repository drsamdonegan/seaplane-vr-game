"""Conservative sampled surface distances between old and newly triangulated parts."""
from pathlib import Path
from collections import defaultdict
import gzip,json
import numpy as np
from scipy.spatial import cKDTree
ROOT=Path(__file__).resolve().parents[2]
def distances(points,triangles):
    a,b,c=triangles[:,0],triangles[:,1],triangles[:,2];ab=b-a;ac=c-a;n=np.cross(ab,ac);n2=(n*n).sum(1)
    q=points[:,None,:];ap=q-a;plane=(ap*n).sum(2);project=q-plane[:,:,None]*n/np.maximum(n2,1e-30)[None,:,None];d=project-a
    aa=(ab*ab).sum(1);cc=(ac*ac).sum(1);bb=(ab*ac).sum(1);da=(d*ab).sum(2);dc=(d*ac).sum(2);den=aa*cc-bb*bb
    u=(cc*da-bb*dc)/np.maximum(den,1e-30);v=(aa*dc-bb*da)/np.maximum(den,1e-30)
    inside=(u>=-1e-9)&(v>=-1e-9)&(u+v<=1+1e-9)&(den>1e-20)
    result=np.where(inside,plane*plane/np.maximum(n2,1e-30),np.inf)
    for x,y in [(a,b),(b,c),(c,a)]:
        edge=y-x;t=np.clip(((q-x)*edge).sum(2)/np.maximum((edge*edge).sum(1),1e-30),0,1);closest=x+t[:,:,None]*edge;result=np.minimum(result,((q-closest)**2).sum(2))
    return np.sqrt(result.min(1))
def sample_direction(points,first,second):
    lookup={tuple(sorted(t)) for t in second};adj=defaultdict(set)
    for index,face in enumerate(second):
        for v in face:adj[int(v)].add(index)
    bary=np.array([[i/6,j/6,1-(i+j)/6] for i in range(7) for j in range(7-i)])
    worst=0;count=0;sum_distance=0
    for face in first:
        if tuple(sorted(face)) in lookup:continue
        candidates=sorted(set.union(*(adj[int(v)] for v in face)));samples=bary@points[face];d=distances(samples,points[second[candidates]])
        # Different cap fans can overlap triangles with no shared corner. Where
        # adjacency gives a loose bound, search every target triangle exactly.
        distant=np.flatnonzero(d>.02)
        if len(distant):d[distant]=distances(samples[distant],points[second])
        worst=max(worst,float(d.max()));count+=len(d);sum_distance+=float(d.sum())
    return dict(max_distance_upper_bound_cm=worst,samples=count,mean_sample_distance_upper_bound_cm=sum_distance/max(count,1),samples_per_changed_triangle=len(bary))
def main():
    old=json.loads(gzip.decompress((ROOT/'gates/mcp/aircraft-exterior-inspect-1/meshes.json.gz').read_bytes()));rows=[]
    for row in old:
        a=np.load(ROOT/'artifacts/aircraft/exterior-finish-v1'/('SM_S21_Exterior_'+row['part']+'.npz'));points=a['xyz']*[1,-1,1];u,ids=np.unique(points,axis=0,return_inverse=True);faces=ids[a['faces']]
        xyz=np.asarray(row['source_triangles'])[:,:,:3];d,oldids=cKDTree(u).query(xyz.reshape(-1,3));assert d.max()==0;oldfaces=oldids.reshape(-1,3)
        fresh=sample_direction(u,faces,oldfaces);reverse=sample_direction(u,oldfaces,faces)
        areas=lambda f:np.linalg.norm(np.cross(u[f[:,1]]-u[f[:,0]],u[f[:,2]]-u[f[:,0]]),axis=1).sum()/2
        rows.append(dict(part=row['part'],new_to_old=fresh,old_to_new=reverse,area_relative_change=float(abs(areas(faces)-areas(oldfaces))/areas(oldfaces)),vertex_positions_exact=True))
    out=ROOT/'gates/aircraft-exterior/retriangulation-measurement-2.json';assert not out.exists();out.write_text(json.dumps(dict(parts=rows,scope='28 barycentric samples per changed triangle in both directions; adjacent target triangles, falling back to all target triangles where the first bound exceeds 0.02 cm. This is sampled surface evidence, not a continuous Hausdorff bound.'),indent=2)+'\n');print(json.dumps(rows))
if __name__=='__main__':main()
