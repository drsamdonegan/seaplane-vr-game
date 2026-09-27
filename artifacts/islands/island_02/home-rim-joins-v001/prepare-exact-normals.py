from pathlib import Path
import numpy as np,json,gzip
from scipy.spatial import cKDTree
H=Path(__file__).parent;D={}
for row in json.loads((H/'inspection.json').read_text())['targets']:
 key=row['key'];tr=np.array(row['world_transform']);sections=json.loads(gzip.decompress((H/(key+'-old-native.json.gz')).read_bytes()));v=np.concatenate([np.array(s['vertices']) for s in sections])*tr[7:]+tr[:3];n=np.concatenate([np.array(s['normals']) for s in sections])/tr[7:];n/=np.linalg.norm(n,axis=1)[:,None];source=np.load(H/(key+'-source.npz'));sv=source['vertices']*100;sv[:,1]*=-1;dist,ix=cKDTree(v).query(sv);assert dist.max()<.025;normals=n[ix];normals[:,1]*=-1;D[key]=(source['vertices'],source['triangles'],normals)
pairs=json.loads((H/'seam-pairs.json').read_text())
for i,j,_ in pairs:
 n=D['Plateau'][2][i]+D['Coast'][2][j];n/=np.linalg.norm(n);D['Plateau'][2][i]=D['Coast'][2][j]=n
for key,(v,f,n) in D.items():np.savez_compressed(H/(key+'-final-source.npz'),vertices=v,triangles=f,normals=n)
print('Original native shading retained outside 536 paired edge controls')
