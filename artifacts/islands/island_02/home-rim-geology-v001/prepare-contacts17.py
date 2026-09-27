from pathlib import Path
import numpy as np,json
H=Path(__file__).parent;rows=[]
for key,name in [('Plateau','upper'),('Coast','coast')]:
 d=np.load(H/(name+'-geometry17.npz'));v=d['vertices'];f=d['triangles'];p=v[f];n=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]);area=np.linalg.norm(n,axis=1);n/=np.maximum(area[:,None],1e-20);c=p.mean(axis=1);a=np.arctan2(c[:,1]-195.25,c[:,0]);mask=(area>.1)&(abs(n[:,2])<.85)&(a>-.85)&(a<1.30)
 mask&=((c[:,2]>19)&(c[:,2]<40)&(d['material_indices']==1)) if key=='Plateau' else ((c[:,2]>1)&(c[:,2]<16))
 choices=np.flatnonzero(mask);choices=choices[np.argsort(a[choices])];ids=choices[np.linspace(0,len(choices)-1,48).astype(int)]
 for i in ids:
  center=c[i]*[100,-100,100];normal=n[i]*[1,-1,1];rows.append(dict(key=key,source_face=int(i),expected_cm=center.tolist(),start_cm=(center+normal*10).tolist(),end_cm=(center-normal*20).tolist()))
(H/'contact-rays17.json').write_text(json.dumps(rows,indent=2));print(len(rows),'static rock contacts prepared')
