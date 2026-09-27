from pathlib import Path
import numpy as np
H=Path(__file__).absolute().parent
s=(H/'prepare-wall.py').read_text().split('stats=[]')[0]
for factor in [.75,.55,.4,.25]:
 g={'__file__':str(H/'prepare-wall.py')};exec(s.replace('w*.75','w*'+str(factor)),g);v=g['c']['vertices'];f=g['c']['triangles'];nv=g['proposal'](v);b=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);n=np.cross(nv[f[:,1]].astype(float)-nv[f[:,0]],nv[f[:,2]].astype(float)-nv[f[:,0]]);ab=np.linalg.norm(b,axis=1);an=np.linalg.norm(n,axis=1);cos=(b*n).sum(1)/np.maximum(ab*an,1e-20);valid=ab>1e-8;bad=np.flatnonzero(valid&(cos<.1));pts=v[f[bad]].mean(axis=1);a=np.degrees(np.arctan2(pts[:,1]-195.25,pts[:,0]));print(factor,'bad',len(bad),'min',cos[valid].min(),'area',(an[valid]/ab[valid]).min(),'angles',np.percentile(a,[0,25,50,75,100]) if len(bad) else [],'z',np.percentile(pts[:,2],[0,50,100]) if len(bad) else [],'maxd',np.linalg.norm(nv-v,axis=1).max(),flush=True)
