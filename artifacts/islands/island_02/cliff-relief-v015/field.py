"""Metric radial field from current source columns, with finite broad limestone beds."""
from pathlib import Path
import numpy as np,math,runpy,json
H=Path(__file__).parent

def smooth(a,b,x):
    t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)

def make(arrays,q):
    metric_offset=runpy.run_path(str(H/'metric-offset.py'))['make'](q)
    blur=runpy.run_path(str(H.with_name('lagoon-wall-v002')/'author.py'))['blur']
    step=q['field_spacing_m'];zs=np.arange(q['z_range_m'][0],q['z_range_m'][1]+step*.5,step)
    columns=[];boundaries=[];tops=[];charts={}
    composition=runpy.run_path(str(H.with_name('lagoon-shape-v002')/'shape-field.py'))['deform']
    composition_config=json.loads((H.with_name('lagoon-shape-v002')/'config.json').read_text())
    for k,(name,v) in enumerate(arrays.items()):
        g=v[:33640].reshape(145,232,3).astype(float)
        original=np.load(H.with_name('massing-v033')/(name+'.npz'))['blender_vertices_m'];charts[name]=original
        mapped=composition(original.astype(float)*[1,-1,1],composition_config)*[1,-1,1]
        assert np.max(abs(mapped[:,:2]-v[:,:2]))<.00003
        xy=original[:33640].reshape(145,232,3)[:,:,:2].astype(float)*[1,-1]-q['centre_xy_m']
        theta=np.arctan2(xy[:,:,1],xy[:,:,0]);u=(theta-math.radians(q['chart_angle_deg']))*q['chart_radius_m'];r=np.linalg.norm(xy,axis=2)
        assert np.all(np.diff(g[:,3:132,2],axis=1)>0)
        for j in range(145):
            z=g[j,3:132,2];columns.append((np.interp(zs,z,u[j,3:132]),np.interp(zs,z,r[j,3:132])))
            tops.append((u[j,131],g[j,131,2]))
        boundaries.extend([np.interp(zs,g[j,3:132,2],u[j,3:132]) for j in (0,144)])
    # Only the two external edges constrain this joined pilot.
    boundaries=[boundaries[0],boundaries[-1]]
    sample_u=np.array([x[0] for x in columns]);sample_r=np.array([x[1] for x in columns])
    us=np.arange(np.floor(sample_u.min()/step)*step-step,np.ceil(sample_u.max()/step)*step+step*1.5,step)
    original=np.zeros((len(us),len(zs)))
    for j in range(len(zs)):
        order=np.argsort(sample_u[:,j]);x=sample_u[order,j];r=sample_r[order,j];unique=np.r_[True,np.diff(x)>1e-6]
        original[:,j]=np.interp(us,x[unique],r[unique])
    filtered=blur(blur(original,q['smoothing_sigma_u_m']/step,0),q['smoothing_sigma_z_m']/step,1)
    field,cells=runpy.run_path(str(H/'strata-field.py'))['make'](q)
    ugrid,zgrid=np.meshgrid(us,zs,indexing='ij');relief=field(ugrid.ravel(),zgrid.ravel()).reshape(ugrid.shape)
    # Remove below-sample sharp tips while retaining the sloped ledge planes.
    relief=blur(blur(relief,q['relief_blur_sigma_m']/step,0),q['relief_blur_sigma_m']/step,1)
    np.savez_compressed(H/'wall-field.npz',u_m=us,z_m=zs,retained_radius_m=original,filtered_radius_m=filtered,relief_m=relief,boundaries_u_m=np.array(boundaries),top_samples=np.array(tops))
    def sample(table,u,z):
        i=np.clip(np.floor((u-us[0])/step).astype(int),0,len(us)-2);s=np.clip((u-us[i])/step,0,1)
        j=np.clip(np.floor((z-zs[0])/step).astype(int),0,len(zs)-2);t=np.clip((z-zs[j])/step,0,1)
        return (1-s)*((1-t)*table[i,j]+t*table[i,j+1])+s*((1-t)*table[i+1,j]+t*table[i+1,j+1])
    def deform(name,v):
        n=v.copy();g=v[:33640].reshape(145,232,3)
        indices=np.arange(33640).reshape(145,232)[:,3:132].ravel()
        xyz=v[indices].astype(float);chart=charts[name][indices].astype(float);xy=chart[:,:2]*[1,-1]-q['centre_xy_m'];z=xyz[:,2];r=np.linalg.norm(xy,axis=1)
        u=(np.arctan2(xy[:,1],xy[:,0])-math.radians(q['chart_angle_deg']))*q['chart_radius_m']
        top=np.repeat(g[:,131,2],129);lo=np.interp(z,zs,boundaries[0]);hi=np.interp(z,zs,boundaries[1])
        weight=smooth(*q['lower_fade_m'],z)*(1-smooth(top-q['top_fade_below_m'][0],top-q['top_fade_below_m'][1],z))
        distance=np.min(np.array([abs(u-np.interp(z,zs,b)) for b in boundaries]),axis=0)
        weight*=smooth(0,q['boundary_fade_m'],distance)
        if name==list(arrays)[0]:weight[:129]=0
        if name==list(arrays)[-1]:weight[-129:]=0
        base_delta=(1-q['old_relief_fraction'])*(sample(filtered,u,z)-r)*weight
        target_depth=sample(relief,u,z)*weight
        active=weight>1e-8;select=indices[active]
        raw=metric_offset(chart[active],base_delta[active],target_depth[active])
        mapped_new=composition(raw*[1,-1,1],composition_config)[:,:2]*[1,-1]
        mapped_old=composition(chart[active]*[1,-1,1],composition_config)[:,:2]*[1,-1]
        n[select,:2]=(v[select,:2]+mapped_new-mapped_old).astype(np.float32)
        assert np.max(np.linalg.norm(n-v,axis=1))<q['maximum_displacement_m']
        return n
    return deform,cells
