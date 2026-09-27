from pathlib import Path
import numpy as np
H=Path(__file__).absolute().parent;d=np.load(H.with_name('home-wooded-relief-v001')/'geometry02.npz');v=d['vertices'];f=d['triangles'];rock=np.unique(f[d['material_indices']==1]);a=np.degrees(np.arctan2(v[:,1]-195.25,v[:,0]))
print('angles',np.percentile(a[rock],[0,1,5,50,95,99,100]))
for x in range(-80,91,10):
 ids=rock[abs(a[rock]-x)<.3]
 if len(ids):print(x,len(ids),'z',v[ids,2].min(),v[ids,2].max())
