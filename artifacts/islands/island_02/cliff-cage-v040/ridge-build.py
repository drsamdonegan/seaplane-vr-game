"""Read-only paired surface proposal, with exact external caps and matching shared cap."""
from pathlib import Path
import bpy,numpy as np,json,hashlib,runpy
H=Path(__file__).parent;S=H.with_name('cliff-cage-v038')
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(p,x):p.write_text(json.dumps(x,indent=2)+'\n')
def build(write_report=True):
 raise RuntimeError('Source40 was rejected at clay review. This inherited39 build scaffold is not integrated with40 retopology and is disabled. Use38 as the saved art base; see README.md.')
 q=json.loads((H/'config.json').read_text());source=S/q['candidate'];assert not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==source.resolve() and sha(source)==q['immediate_parent_sha256']
 field=runpy.run_path(str(H/'surface-field.py'))['displacement'];closure=runpy.run_path(str(H/'shared-closure.py'));rows=[];paired=[]
 for sector in ('04','05'):
  name='SM_Island02_Sector_'+sector
  with np.load(S/(name+'.npz')) as pack:d={k:pack[k].copy() for k in pack.files}
  ov=d['blender_vertices_m'].copy();v=ov.astype(float);f=d['triangles'];delta=field(q,v);v[:,0]+=delta;v=v.astype(np.float32);d['blender_vertices_m']=v
  original=int(d['original_vertex_count']);external=closure['masks'](name,d['before_triangles'])[0 if sector=='04' else 1];protected=np.unique(d['before_triangles'][external]);assert np.array_equal(v[protected],ov[protected]),'External cap changed'
  assert np.array_equal(v[:,1:],ov[:,1:]) and np.array_equal(v[ov[:,2]<=3],ov[ov[:,2]<=3])
  cap=f[-int(d['common_cap_face_count']):];paired.append({tuple(sorted(v[j].tobytes() for j in t)) for t in cap})
  xyz=v[f].astype(float);cross=np.cross(xyz[:,1]-xyz[:,0],xyz[:,2]-xyz[:,0]);area=np.linalg.norm(cross,axis=1)*.5;old=ov[f].astype(float);oc=np.cross(old[:,1]-old[:,0],old[:,2]-old[:,0]);dots=np.einsum('ij,ij->i',cross,oc)
  # X-only deformation preserves projected winding. Large angular changes may
  # turn a triangle >90deg without inversion; compare signed YZ area as well.
  assert area.min()>1e-10
  projected=cross[:,0];assert np.array_equal(projected,oc[:,0])
  cm=(v*np.array([100,-100,100],np.float32)).astype(float);na=np.linalg.norm(np.cross(cm[f[:,1]]-cm[f[:,0]],cm[f[:,2]]-cm[f[:,0]]),axis=1)*.5;assert na.min()>0
  volume=float(np.einsum('ij,ij->i',xyz[:,0],np.cross(xyz[:,1],xyz[:,2])).sum()/6);assert volume>0
  maxmove=float(abs(v-ov).max());assert maxmove<=q['fractured_masses']['maximum_additional_displacement_m']
  smooth=np.empty(len(f),bool);bpy.data.objects[name].data.polygons.foreach_get('use_smooth',smooth)
  changed=np.any(v!=ov,axis=1);used=np.unique(f);oldboundary=d['retopology_boundary_vertices'] if 'retopology_boundary_vertices' in d else np.empty(0,int)
  r=dict(name=name,vertices=len(v),triangles=len(f),closed=True,volume_m3=volume,minimum_triangle_area_m2=float(area.min()),minimum_native_area_cm2=float(na.min()),added_vertices=0,added_triangles=0,moved_vertices=int(changed.sum()),moved_used_vertices=int(changed[used].sum()),maximum_additional_displacement_m=maxmove,changed_old_treatment_boundary_vertices=int(changed[oldboundary].sum()),external_cap_vertices_exact=len(protected),shared_cap_moved_vertices=int(changed[np.unique(cap)].sum()),yz_topology_uv_exact38=True,faces_rotated_over90_degrees=int((dots<=0).sum()),projected_winding_exact=True)
  rows.append((d,smooth,r))
 assert paired[0]==paired[1]
 rows,cap=runpy.run_path(str(H/'rebuild-shared-cap.py'))['run'](rows,q)
 report=dict(result='PAIRED_FRACTURED_MASSES_BUILT',source_parent_sha256=sha(source),records=[r for d,s,r in rows],shared_cap_exact=True,cap_rebuilt=cap,geometry_scope='Continuous physical X displacement across04/05. Former rectangular treatment boundary deliberately moves. All existing Y/Z and exterior topology unchanged; shared internal cap retriangulated in actual changed projection, external caps and shore exact.')
 if write_report:write(H/'build-result.json',report)
 return rows,report
def survey():
 rows,r=build(False);r=dict(r,result='READ_ONLY_PAIRED_MASSES_PROPOSAL',source_unchanged=True);write(H/'proposal.json',r);return r
