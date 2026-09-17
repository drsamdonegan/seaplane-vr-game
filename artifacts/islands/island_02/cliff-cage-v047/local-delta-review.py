"""Verify fixed topology and every attribute except selected vertex X and normals."""
from pathlib import Path
import numpy as np,json,hashlib
H=Path(__file__).parent;S=H.with_name('cliff-cage-v045');T=H.with_name('cliff-cage-v046')
def run():
 m=json.loads((H/'manifest.json').read_text());q=json.loads((H/'config.json').read_text());rows=[]
 with (H/'DriftwoodCove_CliffCage.blend').open('rb') as s:assert hashlib.file_digest(s,'sha256').hexdigest()==m['source_sha256']
 for row in m['records']:
  name=row['name'];old=np.load(S/(name+'.npz'));d=np.load(H/(name+'.npz'));study=np.load(T/(q['profile_variant']+'-'+name+'.npz'));v=d['blender_vertices_m'];f=d['triangles'];ids=d['profile47_modified_vertices'];selected=d['profile47_modified_faces'];assert np.array_equal(v,study['vertices']) and np.array_equal(f,old['triangles']) and np.array_equal(v[:,1:],old['blender_vertices_m'][:,1:]);mask=np.ones(len(v),bool);mask[ids]=False;assert np.array_equal(v[mask],old['blender_vertices_m'][mask]);allowed=['blender_vertices_m','corner_normals_blender','intended_smooth_corner_normals']
  for key in old.files:
   if key not in allowed:assert np.array_equal(d[key],old[key]),(name,key)
  faces=np.ones(len(f),bool);faces[selected]=False;assert not np.any(np.isin(f[faces],ids));xyz=v[f[selected]].astype(float);projected=-np.cross(xyz[:,1]-xyz[:,0],xyz[:,2]-xyz[:,0])[:,0];assert projected.min()>0;count=int(d['common_cap_face_count']);assert not np.intersect1d(f[-count:],ids).size;displacement=float(np.linalg.norm(v-d['before_vertices'],axis=1).max());assert displacement<q['maximum_displacement_m'];rows.append(dict(name=name,unchanged_vertices=int(mask.sum()),modified_vertices=len(ids),unchanged_faces=int(faces.sum()),all_topology_exact=True,all_YZ_exact=True,all_UV_roles_provenance_exact=True,all_caps_exact=True,minimum_modified_projected_twice_area_m2=float(projected.min()),maximum_displacement_m=displacement))
 r=dict(result='LOCAL47_FIXED_TOPOLOGY_PROFILE_SCOPE_PASS',source_sha256=m['source_sha256'],parent_sha256=m['immediate_parent_sha256'],records=rows);(H/'local-delta-review.json').write_text(json.dumps(r,indent=2)+'\n');return r
