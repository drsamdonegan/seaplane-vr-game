"""A direct piecewise planar X(Y,Z) surface with an exact parent boundary.

The old ledge and incised pattern disappear where the interior weight is one.
The edge band interpolates to the exact existing mesh, preserving its closure.
This field replaces final X; it does not add raised envelopes to the old surface.
"""
import numpy as np

def construct(q):
    s=q['surface_patch'];origin=np.array(s['origin_yz'],float);columns=np.array(s['y_columns']);zr=np.array(s['z_rows']);yr=columns+np.array(s['y_jitter_rows']);xy=np.stack([yr,zr],axis=2).reshape(-1,2)-origin
    x=np.c_[xy,np.ones(len(xy))]@s['base_x_plane']+np.array(s['x_offset_rows']).ravel();tri=[]
    rows,cols=zr.shape
    for row in range(rows-1):
        for col in range(cols-1):
            a=row*cols+col;b=a+1;c=a+cols;d=c+1
            tri.extend([[a,b,c],[b,d,c]] if (row+col)%2 else [[a,b,d],[a,d,c]])
    tri=np.array(tri);corners=xy[tri];cross=(corners[:,1,0]-corners[:,0,0])*(corners[:,2,1]-corners[:,0,1])-(corners[:,1,1]-corners[:,0,1])*(corners[:,2,0]-corners[:,0,0]);assert cross.min()>.1
    matrices=np.concatenate([corners,np.ones((len(tri),3,1))],axis=2);inverse=np.linalg.inv(matrices);planes=np.einsum('ijk,ik->ij',inverse,x[tri])
    edges=sorted({tuple(sorted((int(a),int(b)))) for f in tri for a,b in zip(f,np.roll(f,-1))});lines=[]
    def segment(a,b,label):
        delta=b-a;length=np.linalg.norm(delta);normal=np.array([-delta[1],delta[0]])/length;c=-normal@a
        lines.append(dict(equation=np.r_[normal,c],bounds=[float(min(a[0],b[0])-.0005),float(max(a[0],b[0])+.0005),float(min(a[1],b[1])-.0005),float(max(a[1],b[1])+.0005)],label=label))
    for a,b in edges:segment(xy[a],xy[b],f'control-{a}-{b}')
    lo,hi,bottom,top=s['bounds'];lo-=origin[0];hi-=origin[0];bottom-=origin[1];top-=origin[1];fy,fz=s['fade_m']
    for y in [lo+fy,hi-fy]:segment(np.array([y,bottom]),np.array([y,top]),'weight-core-Y')
    for z in [bottom+fz,top-fz]:segment(np.array([lo,z]),np.array([hi,z]),'weight-core-Z')
    groups=[dict(index='direct_bedding_surface',bounds=[lo,hi,bottom,top],lines=lines)]
    report=dict(method='Direct final X from64 irregular bedding triangles, parent-exact boundary blend',control_vertices=np.c_[xy+origin,x].tolist(),triangles=tri.tolist(),plane_coefficients=planes.tolist(),active_segments=len(lines),basis='centred local coordinates [-BlenderY-174,BlenderZ-17.3]',bounds=s['bounds'],fade_m=s['fade_m'])
    return dict(groups=groups,xy=xy,tri=tri,corners=corners,inverse=inverse,planes=planes,report=report)

def evaluate(q,field,coords,old_x,power):
    s=q['surface_patch'];origin=np.array(s['origin_yz']);lo,hi,bottom,top=np.array(s['bounds'])-origin[[0,0,1,1]];fy,fz=s['fade_m'];y,z=coords.T
    weight=np.clip(np.minimum.reduce([(y-lo)/fy,(hi-y)/fy,(z-bottom)/fz,(top-z)/fz,np.ones(len(y))]),0,1)*power
    ids=np.flatnonzero(weight>0);p=np.c_[coords[ids],np.ones(len(ids))];values=np.zeros(len(ids));covered=np.zeros(len(ids),bool)
    for corners,inverse,plane in zip(field['corners'],field['inverse'],field['planes']):
        select=(~covered)&np.all(p[:,:2]>=corners.min(0)-2e-5,axis=1)&np.all(p[:,:2]<=corners.max(0)+2e-5,axis=1)
        local=np.flatnonzero(select)
        if not len(local):continue
        bary=p[local]@inverse
        local=local[np.all(bary>=-1e-5,axis=1)&np.all(bary<=1+1e-5,axis=1)]
        values[local]=p[local]@plane;covered[local]=True
    assert covered.all(),coords[ids[~covered]][:10]
    out=old_x.copy();out[ids]+=weight[ids]*(values-old_x[ids]);return out
