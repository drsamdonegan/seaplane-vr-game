"""Read-only edge measurements on the provisional adaptive chart."""
from pathlib import Path
import numpy as np,json
H=Path(__file__).parent
d=np.load(H/'candidate.npz');p=d['parameter_points'];tri=d['parameter_triangles'];pv=d['vertices'][d['parameter_vertex_ids']].astype(float)
all_edges=np.concatenate([tri[:,[0,1]],tri[:,[1,2]],tri[:,[2,0]]]);edges,inverse,count=np.unique(np.sort(all_edges,1),axis=0,return_inverse=True,return_counts=True);mid=p[edges].mean(1);a=np.degrees(mid[:,0]/66);pl=np.linalg.norm(p[edges[:,1]]-p[edges[:,0]],axis=1);length=np.linalg.norm(pv[edges[:,1]]-pv[edges[:,0]],axis=1)
region=(count==2)&(a>198)&(a<216)&(mid[:,1]>24)&(mid[:,1]<38);ids=np.flatnonzero(region);xyz=pv[tri];nn=np.cross(xyz[:,1]-xyz[:,0],xyz[:,2]-xyz[:,0]);nn/=np.linalg.norm(nn,axis=1)[:,None];faces=np.tile(np.arange(len(tri)),3);order=np.argsort(inverse);first=np.r_[0,np.cumsum(count)[:-1]];dihedral=np.zeros(len(edges));both=count==2;aa=faces[order[first[both]]];bb=faces[order[first[both]+1]];dihedral[both]=np.degrees(np.arccos(np.clip((nn[aa]*nn[bb]).sum(1),-1,1)))
r=dict(result='ADAPTIVE_CHART_MEASURED',region=dict(angle_degrees=[198,216],height_m=[24,38],interior_edges=len(ids)),surface_edge_length_quantiles_m=np.quantile(length[ids],[0,.5,.9,.99,1]).tolist(),chart_edge_length_quantiles_m=np.quantile(pl[ids],[0,.5,.9,.99,1]).tolist(),dihedral_quantiles_degrees=np.quantile(dihedral[ids],[0,.5,.9,.99,1]).tolist(),edges_surface_over_030m=int((length[ids]>.3).sum()),edges_over_20degrees=int((dihedral[ids]>20).sum()),scope='Same geographic chart region as edge-diagnosis.json; edge population differs due to selective refinement. Not a performance or visual acceptance gate.')
(H/'adaptive-measurement.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
