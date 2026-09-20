"""Check all 20 source/native LOD triangle buffers, UVs and authored normals."""
from pathlib import Path
import json,sys,hashlib,numpy as np
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;sys.path.insert(0,str(R/'scripts/game'))
from tree_triangle_correspondence import match_triangles
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
manifest=json.loads((H/'export-manifest.json').read_text());buffers=json.loads((H/'native-buffers.json').read_text());rows=[]
for row in manifest['meshes']:
 path=H/(row['name']+'-expected.json');assert sha(path)==row['expected_sha256'];e=json.loads(path.read_text());b=next(b for b in buffers if b['variant']==row['variant'] and b['lod']==row['lod']);tri=np.array(e['triangles']);idx=np.array(b['indices']);xyz=np.array(e['vertices_cm'])[tri].reshape(-1,3);uv=np.array(e['corner_uv'])*[1,-1]+[0,1];normal=np.array(e['corner_normals']);expected=np.c_[xyz,uv,normal];observed=np.c_[np.array(b['positions'])[idx],np.array(b['uvs'])[idx],np.array(b['normals'])[idx]];proof=match_triangles(expected,observed);assert proof['result']=='ORIENTED_TRIANGLE_BIJECTION_PASS',dict(mesh=row['name'],proof=proof);assert proof['winding']=='preserved',proof;rows.append(dict(mesh=row['name'],**proof));print(row['name'],proof['maximum_position_error_cm'],proof['maximum_normal_angle_deg'],flush=True)
r=dict(result='BEACH_TUFTS_SOURCE_NATIVE_PASS',lods=rows,source_sha256=manifest['source_sha256'],whole_goal_accepted=False);(H/'native-fidelity.json').write_text(json.dumps(r,indent=2)+'\n');print(r['result'])
