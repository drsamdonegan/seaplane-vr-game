"""Shared 3D control faces in final island metres, evaluated through a monotone chart."""
from pathlib import Path
import numpy as np,runpy,math
H=Path(__file__).parent

def make(arrays,q):
    p=q['cage'];step=q['field_spacing_m'];zs=np.arange(-3,54.001,step);us=np.arange(-36,36.001,step)
    columns=[];boundaries=[];charts={}
    for name,v in arrays.items():
        g=v[:33640].reshape(145,232,3).astype(float);raw=runpy.run_path(str(H/'stable-chart.py'))['make'](name,q);charts[name]=raw
        xy=raw[:33640].reshape(145,232,3)[:,:,:2]*[1,-1]-q['centre_xy_m'];u=(np.arctan2(xy[:,:,1],xy[:,:,0])-math.radians(q['chart_angle_deg']))*q['chart_radius_m']
        for j,col in enumerate(g):
            z=col[3:132,2];assert np.all(np.diff(z)>0)
            columns.append((np.interp(zs,z,u[j,3:132]),np.interp(zs,z,col[3:132,0]),np.interp(zs,z,col[3:132,1])))
        boundaries.extend([np.interp(zs,g[j,3:132,2],u[j,3:132]) for j in (0,144)])
    su=np.array([c[0] for c in columns]);sx=np.array([c[1] for c in columns]);sy=np.array([c[2] for c in columns]);table=np.zeros((len(us),len(zs),2))
    for k in range(len(zs)):
        order=np.argsort(su[:,k]);u=su[order,k];unique=np.r_[True,np.diff(u)>1e-6]
        table[:,k,0]=np.interp(us,u[unique],sx[order,k][unique]);table[:,k,1]=np.interp(us,u[unique],sy[order,k][unique])
    blur=runpy.run_path(str(H.with_name('lagoon-wall-v002')/'author.py'))['blur'];base=table.copy()
    for a in (0,1):base[:,:,a]=blur(blur(table[:,:,a],p['base_smooth_y_m']/step,0),p['base_smooth_z_m']/step,1)
    def sample(u,z):
        i=np.clip(np.floor((u-us[0])/step).astype(int),0,len(us)-2);s=np.clip((u-us[i])/step,0,1)
        j=np.clip(np.floor((z-zs[0])/step).astype(int),0,len(zs)-2);t=np.clip((z-zs[j])/step,0,1)
        return (1-s)*((1-t)*base[i,j]+t*base[i,j+1])+s*((1-t)*base[i+1,j]+t*base[i+1,j+1])
    control=[];coords=[];nu=len(p['u_knots_m']);nz=len(p['z_knots_m'])
    for i,u in enumerate(p['u_knots_m']):
        for j,z in enumerate(p['z_knots_m']):
            uu=u+(p['y_jitter_m']*math.sin(i*1.31+j*1.87) if 0<i<nu-1 else 0);zz=z+(p['z_jitter_m']*math.sin(i*2.13+j*.71) if 0<j<nz-1 else 0)
            depth=p['depth_m']*(.65*math.sin(i*1.89+j*1.14)+.35*math.cos(i*.79-j*2.21));xy=sample(uu,zz);xy[0]+=depth
            control.append([float(xy[0]),float(xy[1]),zz]);coords.append([uu,zz])
    faces=[]
    for i in range(nu-1):
        for j in range(nz-1):
            a=i*nz+j;b=(i+1)*nz+j;c=b+1;d=a+1;faces.extend([(a,b,c),(a,c,d)] if (i+j)%2==0 else [(a,b,d),(b,c,d)])
    control=np.asarray(control);faces=np.asarray(faces,np.int32);coords=np.asarray(coords)
    np.savez_compressed(H/'face-cage.npz',control_vertices_m=control,control_coordinates=coords,control_triangles=faces,z_m=zs,boundaries_u_m=np.array([boundaries[0],boundaries[-1]]))
    cells=dict(model='explicit_shared_final_space_planes_on_monotone_column_chart',control_vertices=control.tolist(),control_coordinates=coords.tolist(),triangles=faces.tolist(),secondary_bedding=False)
    evaluate=runpy.run_path(str(H/'evaluator.py'))['make'](q)
    def deform(name,v):
        n=v.copy();ids=np.arange(33640).reshape(145,232)[:,3:132].ravel();g=v[:33640].reshape(145,232,3);top=np.repeat(g[:,131,2],129)
        n[ids]=evaluate(charts[name][ids].astype(float),v[ids].astype(float),top).astype(np.float32)
        if name==list(arrays)[0]:n[:232]=v[:232]
        if name==list(arrays)[-1]:n[144*232:145*232]=v[144*232:145*232]
        assert np.max(np.linalg.norm(n-v,axis=1))<q['maximum_displacement_m']
        return n
    return deform,cells
