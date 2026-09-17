"""Read-only survey of the saved inner wall, before expanding the limestone treatment."""
from pathlib import Path
import bpy,numpy as np,json,runpy,hashlib,os
H=Path(__file__).parent;S=H.with_name('cliff-cage-v035')
def basis(y,z):
    a=(y-178)/18;b=(z-19)/15
    return np.c_[np.ones(len(a)),a,b,a*a,a*b,b*b,a*a*a,a*a*b,a*b*b,b*b*b]
def run():
    q=json.loads((H/'config.json').read_text());p=S/q['candidate'];assert not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==p.resolve()
    assert hashlib.sha256(p.read_bytes()).hexdigest()==q['immediate_parent_sha256']
    with np.load(S/'SM_Island02_Sector_04.npz') as pack:d={k:pack[k] for k in pack.files}
    v=d['blender_vertices_m'];ref=d['before_vertices'];chart=d['stable_chart'];f=d['triangles'];orig=int(d['original_vertex_count'])
    a=runpy.run_path(str(H.with_name('massing-v035')/'author-qualified-source.py'))['array'];assert np.array_equal(a(bpy.data.objects['SM_Island02_Sector_04'].data.vertices,'co',3,np.float32),v)
    inner=np.zeros(orig,bool);inner[np.arange(33640).reshape(145,232)[:,3:132].ravel()]=True
    masks=runpy.run_path(str(H.with_name('cliff-cage-v035')/'shared-closure.py'))['masks']('SM_Island02_Sector_04',d['before_triangles'])
    parent=np.all(inner[d['before_triangles']],axis=1)&~(masks[0]|masks[1]);wall=parent[d['parent_faces']];wall[-int(d['common_cap_face_count']):]=False
    allowed=np.zeros(len(v),bool);allowed[np.unique(f[wall])]=True;allowed[:orig]&=inner;allowed[d['common_cap_vertex_ids']]=False
    xy=chart[:,:2]*[1,-1]-q['centre_xy_m'];u=(np.arctan2(xy[:,1],xy[:,0])-np.radians(q['chart_angle_deg']))*q['chart_radius_m']
    y=-v[:,1].astype(float);z=v[:,2].astype(float);pick=np.flatnonzero(allowed[:orig]&(y[:orig]>160)&(y[:orig]<195)&(z[:orig]>5)&(z[:orig]<33))
    fits={}
    for label,target in [('canonical_x',ref[pick,0]),('saved35_x',v[pick,0])]:
        mat=basis(y[pick],z[pick]);coeff=np.linalg.lstsq(mat,target,rcond=None)[0]
        for _ in range(5):
            residual=target-mat@coeff;scale=max(.1,float(np.median(abs(residual)))*1.4826);weight=np.minimum(1,1.5*scale/np.maximum(abs(residual),1e-9));coeff=np.linalg.lstsq(mat*weight[:,None],target*weight,rcond=None)[0]
        fits[label]=dict(coefficients=coeff.tolist(),absolute_residual_quantiles_m=np.quantile(abs(target-mat@coeff),[0,.5,.95,1]).tolist())
    checks=[]
    for label,coords in [('physical_y_z',np.c_[y,z]),('stable_u_z',np.c_[u,z])]:
        t=coords[f];area=(t[:,1,0]-t[:,0,0])*(t[:,2,1]-t[:,0,1])-(t[:,1,1]-t[:,0,1])*(t[:,2,0]-t[:,0,0]);sel=wall&np.all((y[f]>160)&(y[f]<195)&(z[f]>5)&(z[f]<33),axis=1)
        vals=area[sel];checks.append(dict(coordinates=label,triangles=len(vals),positive=int((vals>1e-10).sum()),negative=int((vals< -1e-10).sum()),near_zero=int((abs(vals)<=1e-10).sum()),minimum_absolute_double_area_m2=float(abs(vals).min())))
    rows=[]
    for lo in np.arange(160,195,5):
        ii=pick[(y[pick]>=lo)&(y[pick]<lo+5)]
        if len(ii):rows.append(dict(y=[float(lo),float(lo+5)],samples=len(ii),x35=np.quantile(v[ii,0],[0,.5,1]).tolist(),canonical_x=np.quantile(ref[ii,0],[0,.5,1]).tolist(),u=np.quantile(u[ii],[0,.5,1]).tolist()))
    np.savez_compressed(H/'macro-survey.npz',allowed=allowed,u=u,wall_faces=wall,original_fit_vertices=pick)
    result=dict(result='SAVED35_CURVED_WALL_SURVEY',pid=os.getpid(),source_sha256=q['immediate_parent_sha256'],source_unchanged=True,original_evenly_spaced_samples=len(pick),fits=fits,projection=checks,bands=rows,protected_caps=int(len(d['common_cap_vertex_ids'])),note='Read-only source survey; no geometry or scene changes. Polynomial fits are candidates, not authored or accepted surfaces.')
    (H/'macro-survey.json').write_text(json.dumps(result,indent=2)+'\n');return result
