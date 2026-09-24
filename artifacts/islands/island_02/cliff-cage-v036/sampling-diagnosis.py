"""Read-only field error in fully blended expanded36 faces; excludes transitions/caps."""
from pathlib import Path
import numpy as np,json,runpy
H=Path(__file__).parent;S=H.with_name('cliff-cage-v035')
def run():
    with np.load(H/'SM_Island02_Sector_04.npz') as d:v=d['blender_vertices_m'].astype(float);f=d['triangles'];parents=d['parent_faces']
    with np.load(S/'SM_Island02_Sector_04.npz') as d:old=d['blender_vertices_m'].astype(float)
    q=json.loads((H/'config.json').read_text());qold=json.loads((S/'config.json').read_text());field=runpy.run_path(str(H/'surface-field.py'));pf=runpy.run_path(str(S/'surface-field.py'))
    coords=np.c_[-old[:,1],old[:,2]];_,w=field['field'](q,coords);_,pw=pf['field'](qold,coords)
    # Central region is safely beyond the external 3m chart fade and shared cap.
    survey=np.load(H/'macro-survey.npz')
    interior=(w>.999999)&(pw==0)&(coords[:,0]>173)&(coords[:,0]<187)&survey['allowed']&(survey['u']>-15.5)
    tri=v[f];cross=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]);area=np.linalg.norm(cross,axis=1)*.5
    ids=np.flatnonzero(np.all(interior[f],axis=1)&survey['wall_faces']&(area>1e-5));centroid=old[f[ids]].mean(1);at=np.c_[-centroid[:,1],centroid[:,2]]
    target,_=field['field'](q,at);desired=.975*target+.025*centroid[:,0];actual=tri[ids].mean(1)[:,0];error=abs(desired-actual)
    ranked=np.argsort(error)[-12:][::-1]
    r=dict(result='EXPANDED_INTERIOR_SAMPLING_DIAGNOSIS',source_mutated=False,faces=len(ids),area_m2=float(area[ids].sum()),absolute_centroid_error_quantiles_m=np.quantile(error,[.5,.9,.95,.99,1]).tolist(),area_over2cm_m2=float(area[ids][error>.02].sum()),area_over5cm_m2=float(area[ids][error>.05].sum()),largest=[dict(face=int(ids[i]),parent=int(parents[ids[i]]),area_m2=float(area[ids[i]]),error_m=float(error[i]),local_yz=at[i].tolist()) for i in ranked],limitation='Subset wholly inside expanded full-weight region, beyond external-cap fade and outside retained35 patch. Measures field sampling, not global intersection, shading, native appearance or performance.')
    (H/'sampling-diagnosis.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r));return r
if __name__=='__main__':run()
