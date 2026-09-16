"""Read-only localization of the unresolved fixed-field sampling errors."""
from pathlib import Path
import numpy as np,json,runpy,hashlib
H=Path(__file__).parent;q=json.loads((H/'config.json').read_text());field=runpy.run_path(str(H/'surface-field.py'))
report=json.loads((H/'adaptive-report.json').read_text());groups={x['parent'] for x in report['groups']}
with np.load(H/'SM_Island02_Sector_04.npz') as d:
    v=d['blender_vertices_m'].astype(float);f=d['triangles'];back=d['parent29_surface_vertices'];parent=d['parent_faces']
tri=v[f];mid=tri.mean(1);coords=np.c_[-mid[:,1],mid[:,2]];ideal,w=field['field'](q,coords);changed=np.any(v!=back,axis=1)
cross=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]);area=np.linalg.norm(cross,axis=1)*.5;normal=cross/(area[:,None]*2)
ids=np.flatnonzero(np.any(changed[f],axis=1)&(w>.99)&(normal[:,0]<-.01)&(area>1e-7));pos=coords[ids];eps=1e-4
dy=(field['field'](q,pos+[eps,0])[0]-field['field'](q,pos-[eps,0])[0])/(2*eps);dz=(field['field'](q,pos+[0,eps])[0]-field['field'](q,pos-[0,eps])[0])/(2*eps)
target=np.c_[-np.ones(len(ids)),-dy,dz];target/=np.linalg.norm(target,axis=1)[:,None];angle=np.degrees(np.arccos(np.clip(np.einsum('ij,ij->i',target,normal[ids]),-1,1)))
error=abs(ideal[ids]-mid[ids,0]);rebuild=np.isin(parent[ids],list(groups));new=(f[ids]>=184300).sum(1)
def rows(order):
    return [dict(face=int(ids[j]),parent=int(parent[ids[j]]),position_yz_m=pos[j].tolist(),angle_degrees=float(angle[j]),centroid_error_m=float(error[j]),area_m2=float(area[ids[j]]),rebuilt_parent=bool(rebuild[j]),new_vertex_corners=int(new[j]),blend_weight=float(w[ids[j]])) for j in order]
parts=[]
for name,mask in [('rebuilt',rebuild),('not_rebuilt',~rebuild),('all_old_corners',new==0),('has_new_corners',new>0)]:
    bad=mask&(angle>30)
    parts.append(dict(scope=name,core_faces=int(mask.sum()),over30_faces=int(bad.sum()),over30_area_m2=float(area[ids[bad]].sum()),maximum_angle_degrees=float(angle[mask].max()) if mask.any() else None,maximum_error_m=float(error[mask].max()) if mask.any() else None))
with (H/'DriftwoodCove_CliffCage.blend').open('rb') as source:sha=hashlib.file_digest(source,'sha256').hexdigest()
r=dict(result='SAVED_SOURCE_RESIDUAL_LOCALIZATION',source_sha256=sha,core_faces=len(ids),groups=parts,largest_angle=rows(np.argsort(angle)[-12:][::-1]),largest_centroid_error=rows(np.argsort(error)[-12:][::-1]),limitations='Same full-weight-core filter as adaptive-quality; no visual approval or global surface proof.')
out=H/'residual-diagnostic.json';assert not out.exists();out.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(dict(result=r['result'],groups=parts,largest_angle=r['largest_angle'][:2],largest_centroid_error=r['largest_centroid_error'][:2]),indent=2))
