from pathlib import Path
import numpy as np,json
H=Path(__file__).parent;d=np.load(H/'conditioned-union.npz');v=d['vertices'];f=d['triangles'];ref=d['reference_vertices'];r=json.loads((H/'conditioned-geometry.json').read_text());out=[]
for pair in r['proper_intersections']:
    faces=[]
    for i in pair:
        xyz=v[f[i]].astype(float);edges=np.linalg.norm(xyz-np.roll(xyz,-1,axis=0),axis=1)
        faces.append(dict(index=i,vertex_ids=f[i].tolist(),vertices=xyz.tolist(),reference_vertices=ref[f[i]].tolist(),source_face=int(d['source_faces'][i]),edge_lengths=edges.tolist(),area_m2=float(np.linalg.norm(np.cross(xyz[1]-xyz[0],xyz[2]-xyz[0]))*.5)))
    out.append(faces)
(H/'remaining-crossings.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
