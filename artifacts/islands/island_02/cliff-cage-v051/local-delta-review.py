"""Independent saved51 delta to49, including actual unchanged source attributes."""
from pathlib import Path
import bpy,numpy as np,json,hashlib,runpy
H=Path(__file__).parent;S=H.with_name('cliff-cage-v049')
def run():
 m=json.loads((H/'manifest.json').read_text());source=H/'DriftwoodCove_CliffCage.blend';assert Path(bpy.data.filepath).resolve()==source.resolve() and not bpy.data.is_dirty and hashlib.sha256(source.read_bytes()).hexdigest()==m['source_sha256'];rows=[];closure=runpy.run_path(str(H/'shared-closure.py'))
 for si,row in enumerate(m['records']):
  name=row['name'];a=np.load(S/(name+'.npz'));b=np.load(H/(name+'.npz'));v=b['blender_vertices_m'];ov=a['blender_vertices_m'];f=b['triangles'];assert np.array_equal(f,a['triangles']) and np.array_equal(v[:,1:],ov[:,1:]);ids=np.flatnonzero(np.any(v!=ov,axis=1));assert np.array_equal(ids,b['profile51_modified_vertices']) and abs(v-ov).max()<=1.25
  excepted={'blender_vertices_m','corner_normals_blender','explicit_flat_normal_faces','deliberately_smooth_normal_faces','intended_smooth_corner_normals'}
  for key in a.files:
   if key not in excepted:assert np.array_equal(a[key],b[key],equal_nan=True),key
  count=int(b['common_cap_face_count']);capids=np.unique(f[-count:]);external=closure['masks'](name,b['before_triangles'])[si][b['parent_faces']];extids=np.unique(f[external]);assert np.array_equal(v[capids],ov[capids]) and np.array_equal(v[extids],ov[extids]) and np.array_equal(v[ov[:,2]<=3],ov[ov[:,2]<=3]);mesh=bpy.data.objects[name].data;uv=np.array([tuple(x.uv) for x in mesh.uv_layers.active.data],np.float32).reshape(-1,3,2);roles=np.array([x.material_index for x in mesh.polygons],np.int32);assert np.array_equal(uv,a['uv']) and np.array_equal(roles,a['roles'])
  rows.append(dict(name=name,changed_vertices=len(ids),triangles=len(f),maximum_x_change_m=float(abs(v-ov).max()),all_yz_exact=True,all_old_auxiliary_arrays_exact=True,actual_uv_and_material_roles_exact=True,shared_cap_exact=True,external_cap_exact=True,all_below3m_exact=True))
 r=dict(result='LOCAL51_TO49_DELTA_PASS',source_sha256=m['source_sha256'],records=rows);(H/'local-delta-review.json').write_text(json.dumps(r,indent=2)+'\n');return r
