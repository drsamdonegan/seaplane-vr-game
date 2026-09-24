from pathlib import Path
import numpy as np,json
H=Path(__file__).parent;d=np.load(H/'prototype-arrays.npz');before=d['before'];desired=d['after'];allf=d['faces'];a=before[allf];n=np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]);area=np.linalg.norm(n,axis=1);keep=area>1e-10;f=allf[keep];n=n[keep];base2=(n*n).sum(1);delta=desired-before;weights=np.ones(len(before));changed=np.any(delta!=0,axis=1)
# The bottom cap is not an exposed rock corner. Hold every vertex belonging to
# those near-horizontal underside faces before constraining the remaining sides.
pinfaces=(np.abs(n[:,2])/np.sqrt(base2)>.6)&(before[f].max(1)[:,2]<-5)
pins=np.unique(f[pinfaces]);weights[pins]=0;history=[]
for j in range(120):
 after=(before+delta*weights[:,None]).astype(np.float32).astype(float);t=after[f];nn=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);ratio=(nn*n).sum(1)/base2;bad=ratio<.08
 if not bad.any():break
 ids=np.unique(f[bad]);ids=ids[changed[ids]];assert len(ids);weights[ids]*=.65;history.append(dict(iteration=j,bad_faces=int(bad.sum()),adjusted_vertices=len(ids)))
else:raise RuntimeError('Coarse constraint did not converge')
assert np.all(ratio>=.08);displacement=np.linalg.norm(after-before,axis=1);assert displacement.max()>2
np.savez_compressed(H/'prototype02-arrays.npz',before=before,after=after,faces=f,keep_faces=keep,weights=weights)
r=dict(result='COARSE_FACES_CONSTRAINED',removed_original_near_zero_faces=np.flatnonzero(~keep).tolist(),pinned_underside_vertices=int(np.count_nonzero(changed[pins])),adjusted_vertices=int(np.count_nonzero(changed&(weights<1))),min_float32_orientation_ratio=float(ratio.min()),max_displacement_m=float(displacement.max()),max_correction_m=float(np.linalg.norm(after-desired,axis=1).max()),triangles=len(f),history=history,scope='Preflight for a cropped visual concept; no production topology or final collision acceptance')
(H/'prototype02-check.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({k:v for k,v in r.items() if k!='history'}))
