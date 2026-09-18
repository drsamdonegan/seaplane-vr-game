"""Verify imported far LOD corners/materials against Blender FBX/NPZ exports."""
from pathlib import Path
import sys,json,gzip,hashlib
import numpy as np
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;sys.path.insert(0,str(R/'scripts/game'))
from tree_triangle_correspondence import match_triangles
import verify_new_island_tree_prototypes as export_check
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
export_check.main(config_path=H/'authoring-config.json')
r=json.loads((H/'native-import.json').read_text());manifest=json.loads((H/'export-1/manifest.json').read_text());proof=[]
assert r['original']['sha256']==r['near']['sha256']==sha(r['near']['file'])==sha(r['original']['file'])
for lod,readback in enumerate(r['far'],1):
 row=manifest['rows'][lod];data=dict(np.load(R/row['arrays']));assert sha(readback['file'])==readback['sha256'];native=json.loads(gzip.decompress(Path(readback['file']).read_bytes()));sections=[]
 for s in native:
  role=row['materials'].index(s['role']);mask=data['material_indices']==role;xyz=data['vertices_cm'][data['faces'][mask]].reshape(-1,3)*[1,-1,1];uv=data['corner_uvs'][mask].reshape(-1,2)*[1,-1]+[0,1];norm=data['corner_normals'][mask].reshape(-1,3)*[1,-1,1];expected=np.concatenate([xyz,uv,norm],axis=1);ix=np.asarray(s['triangles']);actual=np.concatenate([np.asarray(s['vertices'])[ix],np.asarray(s['uvs'])[ix],np.asarray(s['normals'])[ix]],axis=1)
  p=match_triangles(expected,actual);assert p['result']=='ORIENTED_TRIANGLE_BIJECTION_PASS',p;assert not s['collision'];sections.append(dict(role=s['role'],**p))
 assert sum(x['triangles'] for x in sections)==row['triangles'];proof.append(dict(lod=lod,sections=sections))
out=dict(result='CROWN_LOD1_SOURCE_NATIVE_PASS',near_render_arrays_membership_and_collision_exact=True,far=proof,source_sha256=manifest['blend_sha256'],whole_goal_accepted=False);(H/'native-verification.json').write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))
