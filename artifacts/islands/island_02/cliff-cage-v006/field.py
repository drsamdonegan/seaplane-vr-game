"""Coplanar quadrilateral panels connected along oblique joints and shared dipping beds."""
from pathlib import Path
import numpy as np,runpy,math
H=Path(__file__).parent

def make(arrays,q):
    p=q['cage'];step=q['field_spacing_m'];zs=np.arange(-6,58.001,step);us=np.arange(-36,36.001,step)
    columns=[];boundaries=[];charts={}
    def extrap(x,xp,fp):
        out=np.interp(x,xp,fp);left=x<xp[0];right=x>xp[-1]
        out[left]=fp[0]+(x[left]-xp[0])*(fp[1]-fp[0])/(xp[1]-xp[0])
        out[right]=fp[-1]+(x[right]-xp[-1])*(fp[-1]-fp[-2])/(xp[-1]-xp[-2]);return out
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
        table[:,k,0]=extrap(us,u[unique],sx[order,k][unique]);table[:,k,1]=extrap(us,u[unique],sy[order,k][unique])
    blur=runpy.run_path(str(H.with_name('lagoon-wall-v002')/'author.py'))['blur'];base=table.copy()
    for a in (0,1):base[:,:,a]=blur(blur(table[:,:,a],p['base_smooth_y_m']/step,0),p['base_smooth_z_m']/step,1)
    def sample(u,z):
        i=int(np.clip(np.floor((u-us[0])/step),0,len(us)-2));s=np.clip((u-us[i])/step,0,1)
        j=int(np.clip(np.floor((z-zs[0])/step),0,len(zs)-2));t=np.clip((z-zs[j])/step,0,1)
        return (1-s)*((1-t)*base[i,j]+t*base[i,j+1])+s*((1-t)*base[i+1,j]+t*base[i+1,j+1])
    knots=np.asarray(p['u_knots_m'],float);levels=np.asarray(p['z_knots_m'],float);zr=p['reference_z_m'];nu=len(knots);nz=len(levels)
    centers=np.array([sample(u,zr) for u in knots]);centers[:,0]+=p['joint_offsets_m']
    fitz=np.linspace(8,38,21);tau=fitz-zr;design=np.c_[np.ones(len(tau)),tau]
    gradients=np.array([np.linalg.lstsq(design,np.array([sample(u,z) for z in fitz]),rcond=None)[0][1] for u in knots])
    jy=np.clip(gradients[:,1],-p['joint_shear_limit'],p['joint_shear_limit'])
    assert np.all(np.diff(centers[:,1])<-.5),'Monotone physical wall direction required'
    slopes=np.diff(centers[:,0])/np.diff(centers[:,1]);jx=np.r_[0.,np.cumsum(slopes*np.diff(jy))]
    jx+=np.median(gradients[1:-1,0]-jx[1:-1])
    # Shared residual lean varies at unequal broad elevations. It is linear within
    # each layer, so every connected four-corner panel has a single physical plane.
    offsets=[]
    for j,z in enumerate(levels):
        residual=[sample(u,z)[0]-(centers[i,0]-p['joint_offsets_m'][i])-jx[i]*(z-zr) for i,u in enumerate(knots) if 1<=i<nu-1]
        offsets.append(float(np.median(residual)+p['broad_lean_offsets_m'][j]))
    control=[];coords=[];dip=p['bed_dip'];yc=float(np.mean(centers[1:-1,1]))
    for i,u in enumerate(knots):
        for j,eta in enumerate(levels):
            z=(eta+dip*(centers[i,1]-jy[i]*zr-yc))/(1-dip*jy[i]);y=centers[i,1]+jy[i]*(z-zr);x=centers[i,0]+jx[i]*(z-zr)+offsets[j]
            control.append([x,y,z]);coords.append([u,z])
    faces=[];quads=[]
    for i in range(nu-1):
        for j in range(nz-1):
            a=i*nz+j;b=(i+1)*nz+j;c=b+1;d=a+1;quads.append((a,b,c,d));faces.extend([(a,b,c),(a,c,d)])
    control=np.asarray(control);faces=np.asarray(faces,np.int32);coords=np.asarray(coords);quads=np.asarray(quads,np.int32)
    triangles=control[faces];normals=np.cross(triangles[:,1]-triangles[:,0],triangles[:,2]-triangles[:,0]);normals/=np.linalg.norm(normals,axis=1)[:,None]
    angles=np.degrees(np.arccos(np.clip((normals[::2]*normals[1::2]).sum(1),-1,1)));assert angles.max()<.0001
    plane_error=abs(((control[quads[:,3]]-control[quads[:,0]])*normals[::2]).sum(1));assert plane_error.max()<1e-10
    np.savez_compressed(H/'face-cage.npz',control_vertices_m=control,control_coordinates=coords,control_triangles=faces,control_quads=quads,z_m=zs,boundaries_u_m=np.array([boundaries[0],boundaries[-1]]))
    cells=dict(model=p['model'],control_vertices=control.tolist(),control_coordinates=coords.tolist(),triangles=faces.tolist(),panels=quads.tolist(),panel_count=len(quads),maximum_internal_diagonal_degrees=float(angles.max()),maximum_panel_plane_error_m=float(plane_error.max()),joint_slopes_xy=np.c_[jx,jy].tolist(),shared_broad_lean_m=offsets,bed_dip=dip,secondary_bedding=False)
    evaluate=runpy.run_path(str(H/'evaluator.py'))['make'](q)
    def deform(name,v):
        n=v.copy();ids=np.arange(33640).reshape(145,232)[:,3:132].ravel();g=v[:33640].reshape(145,232,3);top=np.repeat(g[:,131,2],129)
        n[ids]=evaluate(charts[name][ids].astype(float),v[ids].astype(float),top).astype(np.float32)
        if name==list(arrays)[0]:n[:232]=v[:232]
        if name==list(arrays)[-1]:n[144*232:145*232]=v[144*232:145*232]
        displacement=float(np.linalg.norm(n-v,axis=1).max());cells.setdefault('coarse_displacement_m',{})[name]=displacement
        assert displacement<q['maximum_displacement_m'],(name,displacement)
        return n
    return deform,cells
