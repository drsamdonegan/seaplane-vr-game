"""Continuous shared fracture planes carry subordinate correlated limestone beds.

Unlike independently offset outcrop regions, every macro facet uses the exact same
vertex height as its neighbours. Only its slope changes at a fracture. No border
grooves or per-polygon translations are used. Metric u/z chart; relief is solved in final-island normal metres.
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
    e=q['exposed_limestone']
    def mix(a,b,t):return a+(b-a)*t
    def noise2(x,y,channel):
        i=np.floor(x);j=np.floor(y);s=x-i;t=y-j
        # Piecewise bilinear fracture zones; no independent translated cells.
        def h(a,b):
            n=np.sin(a*127.1+b*311.7+channel*53.17+p['seed'])*43758.5453123
            return 2*(n-np.floor(n))-1
        return mix(mix(h(i,j),h(i+1,j),s),mix(h(i,j+1),h(i+1,j+1),s),t)
    def exposure_at(x,y):
        a,b=e['coarse_scale_m'];c,d=e['secondary_scale_m']
        signal=e['coarse_weight']*noise2(x/a+y*.021,y/b,17)+e['secondary_weight']*noise2(x/c-y*.026,y/d,23)
        lo,hi=e['exposure_thresholds'];w=np.clip((signal-lo)/(hi-lo),0,1)
        return w*w*(3-2*w)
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
            exposure=exposure_at(x,y)
            # Shared fracture-scale controls vary face angles across several beds.
            toe=mix(*e['toe_range'],.5+.5*noise(x/5.4+y*.04,31))
            knee=mix(*e['knee_range'],.5+.5*noise(x/7.1-y*.06,32))
            shoulder=mix(*e['shoulder_range'],.5+.5*noise(x/4.8+y*.07,33))
            profile=np.where(t<toe,-t/toe,np.where(t<knee,-1+(1-shoulder)*(t-toe)/(knee-toe),-shoulder*(1-t)/(1-knee)))
            value[ids]+=profile*b['projection']*exposure
        value+=p['subordinate_weathering_m']*noise(u/.85+z*.17,20)*noise(z/.61-u*.13,21)
        return value
    field.exposure=exposure_at
    return field,dict(model='finite_ledge_exposures_on_shared_fracture_planes',
                      vertices=vertices.tolist(),triangles=triangles.tolist(),beds=beds,
                      independent_face_offsets=False,additive_joint_pits=False)
