from pathlib import Path
import numpy as np,json
H=Path(__file__).parent;T=H.with_name('cliff-cage-v056');S=H.with_name('cliff-cage-v053');out=[]
for name in ['SM_Island02_Sector_04','SM_Island02_Sector_05']:
    d=np.load(T/(name+'.npz'));old=np.load(S/(name+'.npz'));hist=np.load(H.with_name('lagoon-shape-v002')/(name+'.npz'));xy=hist['before_vertices'][:,:2].astype(float)*[1,-1]-[0,161.16];theta=np.arctan2(xy[:,1],xy[:,0]);col=0 if name.endswith('04') else 144;at=abs(np.arctan2(np.sin(theta-theta[col*232]),np.cos(theta-theta[col*232])))<1e-6;mask=np.all(at[hist['before_triangles']],axis=1)[d['parent_faces']];v=d['conforming56_reference_vertices'];ids=np.unique(d['triangles'][mask]);p=v[ids];inside=(-p[:,1]>178.137)&(-p[:,1]<204.137)&(p[:,2]>.837)&(p[:,2]<16.837);p=p[inside];out.append(dict(name=name,inside_vertices=len(p),bounds=None if not len(p) else [p.min(axis=0).tolist(),p.max(axis=0).tolist()],x_quantiles=None if not len(p) else np.quantile(p[:,0],[0,.01,.1,.5,1]).tolist()))
(H/'external-cap-diagnosis.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
