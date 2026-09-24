"""Continuous shared fracture planes carry subordinate correlated limestone beds.

Unlike independently offset outcrop regions, every macro facet uses the exact same
vertex height as its neighbours. Only its slope changes at a fracture. No border
grooves or per-polygon translations are used. Metric u/z chart, radial metres.
"""
import math,numpy as np

def make(q):
    p=q['angular_geology'];rng=np.random.default_rng(p['seed'])
    def axes(limits,spacing):
        a=[limits[0]]
        while a[-1]<limits[1]:a.append(a[-1]+rng.uniform(*spacing))
        return np.array(a)
    us=axes(p['u_range_m'],p['fracture_width_m']);zs=axes(p['z_range_m'],p['fracture_height_m'])
    # A deformed connected lattice defines actual continuous planar rock surfaces.
    # Irregular shared vertices and alternating diagonals avoid repeated slab cells.
    grid=np.stack(np.meshgrid(us,zs,indexing='ij'),axis=-1)
    grid[1:-1,1:-1,0]+=rng.uniform(-.85,.85,grid[1:-1,1:-1,0].shape)
    grid[1:-1,1:-1,1]+=rng.uniform(-1.1,1.1,grid[1:-1,1:-1,1].shape)
    heights=rng.uniform(-1,1,grid.shape[:2])*p['fracture_relief_m']
    vertices=np.c_[grid.reshape(-1,2),heights.ravel()];triangles=[]
    for i in range(len(us)-1):
        for j in range(len(zs)-1):
            a=i*len(zs)+j;b=a+len(zs);c=b+1;d=a+1
            triangles.extend(((a,b,c),(a,c,d)) if rng.random()<.5 else ((a,b,d),(b,c,d)))
    triangles=np.array(triangles);faces=vertices[triangles]
    transforms=np.linalg.inv(np.concatenate((faces[:,:,:2],np.ones((len(faces),3,1))),axis=2))
    # plane coefficients include one shared height at each corner; no cell offsets.
    planes=np.einsum('nij,nj->ni',transforms,faces[:,:,2])
    lower=faces[:,:,:2].min(axis=1);upper=faces[:,:,:2].max(axis=1)
    def noise(x,channel):
        i=np.floor(x);t=x-i
        a=np.sin((i+p['seed'])*127.1+channel*311.7)*43758.5453123
        b=np.sin((i+1+p['seed'])*127.1+channel*311.7)*43758.5453123
        return 2*((a-np.floor(a))*(1-t)+(b-np.floor(b))*t)-1
    beds=[];z=p['z_range_m'][0]
    while z<p['z_range_m'][1]+5:
        h=rng.uniform(*p['bed_thickness_m'])
        if rng.random()<p['thick_bed_fraction']:h*=p['thick_bed_multiplier']
        beds.append(dict(z=float(z),height=float(h),projection=float(rng.uniform(*p['bed_projection_m'])),
                         toe=float(rng.uniform(.045,.10)),lip=float(rng.uniform(.88,.95))))
        z+=h
    def field(u,z):
        value=np.zeros_like(u);assigned=np.zeros(len(u),bool)
        for k in range(len(faces)):
            ids=np.flatnonzero((u>=lower[k,0]-1e-8)&(u<=upper[k,0]+1e-8)&(z>=lower[k,1]-1e-8)&(z<=upper[k,1]+1e-8)&~assigned)
            if not len(ids):continue
            pts=np.c_[u[ids],z[ids],np.ones(len(ids))]
            bary=pts@transforms[k]
            use=np.all(bary>=-1e-8,axis=1);ids=ids[use]
            value[ids]=pts[use]@planes[k];assigned[ids]=True
        assert assigned.all(),'Facet field does not cover requested chart'
        # Bedding positions and exposure vary coherently across neighbouring beds.
        # Shared fracture faces carry deep projecting ledges; no independent front curves.
        zz=z-p['bed_dip']*u-.18*noise(u/15,2)-.055*noise(u/4.8,3)
        for b in beds:
            ids=(zz>=b['z'])&(zz<b['z']+b['height'])
            if not ids.any():continue
            t=(zz[ids]-b['z'])/b['height'];x=u[ids];y=z[ids]
            profile=np.interp(t,[0,b['toe'],b['lip'],1],[0,-1,-.90,0])
            # Bands fade through the rock mass rather than terminating as holes.
            exposure=np.clip(.76+.28*noise(x/7+y*.018,11)+.20*noise(y/6+x*.025,12),.30,1.15)
            value[ids]+=profile*b['projection']*exposure
        value+=p['subordinate_weathering_m']*noise(u/.85+z*.17,20)*noise(z/.61-u*.13,21)
        return value
    return field,dict(model='shared_continuous_angular_fracture_planes_with_correlated_bedding',
                      vertices=vertices.tolist(),triangles=triangles.tolist(),beds=beds,
                      independent_face_offsets=False,additive_joint_pits=False)
