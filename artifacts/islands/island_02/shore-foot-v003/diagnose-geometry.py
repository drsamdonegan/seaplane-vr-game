"""Record affected face-angle distribution and exact scope from saved source arrays."""
from pathlib import Path
import numpy as np,json
H=Path(__file__).parent
a=np.load(H.with_name('shore-foot-v002')/'candidate.npz');b=np.load(H/'candidate.npz')
v=a['vertices'];w=b['vertices'];f=b['triangles'];changed=b['affected_faces'];ids=np.flatnonzero(changed)
assert np.array_equal(a['triangles'],f) and np.array_equal(a['corner_uv'],b['corner_uv']) and np.array_equal(a['material_indices'],b['material_indices'])
assert np.array_equal(v[:,1:],w[:,1:]) and np.array_equal(v[v[:,2]>=7],w[v[:,2]>=7])
t=v[f[ids]].astype(float);u=w[f[ids]].astype(float);n=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);m=np.cross(u[:,1]-u[:,0],u[:,2]-u[:,0]);angle=np.degrees(np.arccos(np.clip((n*m).sum(1)/(np.linalg.norm(n,axis=1)*np.linalg.norm(m,axis=1)),-1,1)));centre=t.mean(1)*[1,-1,1]
cross7=np.any(v[f,2]>=7,axis=1)&changed
r=dict(result='SHORE3_INDEPENDENT_LOCAL_SCOPE_DIAGNOSTICS',affected_faces=len(ids),rotation_quantiles_deg=np.quantile(angle,[0,.5,.9,.99,1]).tolist(),over45=int((angle>45).sum()),over70=int((angle>70).sum()),boundary_crossing7m_faces=int(cross7.sum()),all_vertices_at_or_above7m_exact=True,all_topology_uv_roles_exact=True,all_elevations_exact=True,unaffected_corner_normals_exact=np.array_equal(a['normals'][~changed],b['normals'][~changed]),worst=[dict(face=int(ids[i]),centre_native_m=centre[i].tolist(),rotation_deg=float(angle[i])) for i in np.argsort(angle)[-12:][::-1]],scope='Boundary-crossing face normals may change above7m; manifest upper_cliffs_above7m_exact refers to vertex positions only. No global self-intersection proof or visual acceptance.')
(H/'geometry-diagnostics.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({k:x for k,x in r.items() if k!='worst'}))
