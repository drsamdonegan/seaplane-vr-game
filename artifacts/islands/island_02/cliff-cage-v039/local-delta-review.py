"""Verify deliberately expanded scope against38, including exact prescribed field."""
from pathlib import Path
import bpy,numpy as np,json,runpy,hashlib
H=Path(__file__).parent;S=H.with_name('cliff-cage-v038')
def run():
 m=json.loads((H/'manifest.json').read_text());q=json.loads((H/'config.json').read_text());assert not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==Path(m['source']).resolve();field=runpy.run_path(str(H/'surface-field.py'))['displacement'];rows=[]
 for name in ('SM_Island02_Sector_04','SM_Island02_Sector_05'):
  a=np.load(S/(name+'.npz'));b=np.load(H/(name+'.npz'));v=a['blender_vertices_m'];nv=b['blender_vertices_m'][:len(v)];want=v.astype(float);want[:,0]+=field(q,want);assert np.array_equal(want.astype(np.float32),nv)
  exact=[]
  for key in a.files:
   if key in ('blender_vertices_m','corner_normals_blender','explicit_flat_normal_faces','common_cap_vertex_ids','common_cap_face_count'):continue
   av=a[key];bv=b[key]
   if key in ('triangles','uv','roles','parent_faces'):
    keep=len(a['triangles'])-int(a['common_cap_face_count']);assert np.array_equal(av[:keep],bv[:keep]),key;exact.append(key+':all_exterior_faces')
   elif key in ('before_vertices','stable_chart','parent29_surface_vertices','top_values'):assert np.array_equal(av,bv[:len(av)]),key;exact.append(key+':all_existing_vertices')
   else:assert np.array_equal(av,bv),key;exact.append(key)
  changed=np.any(v!=nv,axis=1);ids=np.flatnonzero(changed);np.savez_compressed(H/(name+'-scope.npz'),moved_vertices=ids,before_positions=v[ids],after_positions=nv[ids])
  rows.append(dict(name=name,moved_vertices=len(ids),changed_bounds_blender_m=[v[ids].min(0).tolist(),v[ids].max(0).tolist()],exact_arrays=exact,yz_exact=np.array_equal(v[:,1:],nv[:,1:]),source_field_exact=True))
 r=dict(result='EXPANDED_PAIRED_FIELD_DELTA_PASS',source_sha256=m['source_sha256'],records=rows,note='Both sectors change across the old treatment boundary. Explicit moved-vertex lists preserve provenance. Exterior topology and UVs remain exact38; only the internal shared cap is retriangulated, with exact matching faces proved separately.')
 (H/'local-delta-review.json').write_text(json.dumps(r,indent=2)+'\n');return r
