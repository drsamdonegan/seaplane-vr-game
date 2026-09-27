from pathlib import Path
import json,numpy as np
H=Path(__file__).parent
proof=json.loads((H/'export-final.json').read_text());reports=[];meta={t['key']:t for t in json.loads((H/'integration-inspection.json').read_text())['targets']}
for row in proof['meshes']:
 key=row['key'];d=np.load(H/('upper-geometry17.npz' if key=='Plateau' else 'coast-geometry17.npz'));v=d['vertices'].copy()*100;v[:,1]*=-1;tr=meta[key]['world_transform'];v=((v-tr[:3])/tr[7:]).astype(np.float32);f=d['triangles'];p=v[f];area=np.linalg.norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]),axis=1);zero=np.flatnonzero(area==0);row['expected_render_triangles']=len(f)-len(zero);row['float32_zero_area_faces']=len(zero);reports.append(dict(key=key,source_triangles=len(f),expected_render_triangles=len(f)-len(zero),float32_zero_area_faces=zero.tolist(),removed_area_cm2=float(area[zero].sum()/2)))
(H/'export-final.json').write_text(json.dumps(proof,indent=2));(H/'import-degenerate-analysis17.json').write_text(json.dumps(reports,indent=2));print(json.dumps(reports))
