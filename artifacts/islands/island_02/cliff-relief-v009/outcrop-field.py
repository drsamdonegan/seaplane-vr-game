"""Connected fracture faces with finite bedding exposure, not recessed block borders."""
import math,numpy as np

def make(q):
    p=q['outcrop_exposures'];seed=p['seed']
    def h(i,j):
        a=np.sin((np.asarray(i)+seed)*127.1+j*311.7)*43758.5453123
        return a-np.floor(a)
    def scale(r,t):return r[0]+(r[1]-r[0])*t
    def noise(x,j,smooth=False):
        i=np.floor(x);t=x-i
        if smooth:t=t*t*(3-2*t)
        return h(i,j)*(1-t)+h(i+1,j)*t
    sites=[];su=p['site_spacing_u_m'];sz=p['site_spacing_z_m']
    for i in range(p['site_attempts']):
        u=float(scale(p['u_range_m'],h(i,1)));z=float(scale(p['z_range_m'],h(i,2)))
        if any(((u-s['u'])/su)**2+((z-s['z'])/sz)**2<p['minimum_site_distance']**2 for s in sites):continue
        sites.append(dict(u=u,z=z,offset=float((h(i,3)*2-1)*p['mass_offset_m']),tilt_u=float((h(i,4)*2-1)*p['mass_tilt_u']),tilt_z=float((h(i,5)*2-1)*p['mass_tilt_z']),id=i))
    beds=[];height=p['z_range_m'][0];i=0
    while height<p['z_range_m'][1]+5:
        thick=float(scale(p['bed_thickness_m'],h(i,11)))
        if h(i,12)<p['thick_bed_fraction']:thick*=p['thick_bed_multiplier']
        beds.append(dict(z=height,thickness=thick,transition=float(scale(p['bed_transition_m'],h(i,13)))))
        height+=thick;i+=1
    def face(u,z,index):
        result=np.empty_like(u)
        warp=sum(a*(noise(u/s,80+k,True)*2-1) for k,(s,a) in enumerate(zip(p['bed_warp_scales_m'],p['bed_warp_amplitudes_m'])))
        zz=z-p['bed_dip']*u-warp
        for region in np.unique(index):
            s=sites[int(region)];mask=index==region;x=u[mask]-s['u'];y=z[mask]-s['z'];v=zz[mask]
            # A tilted rock face crosses the sedimentary layers. Its perimeter has
            # no groove: neighbouring face values connect through a narrow bevel.
            base=s['offset']+s['tilt_u']*x+s['tilt_z']*y
            offsets=np.zeros_like(x)
            def profile(k,ys):
                b=beds[k];key=s['id']*101+k
                if h(key,21)>p['bed_exposure_probability']:return np.zeros_like(ys)
                centre=(h(key,22)*2-1)*p['exposure_shift_m']
                width=scale(p['exposure_width_m'],h(key,23))
                lean=(h(key,24)*2-1)*p['exposure_lean']
                distance=width-abs(x[use]-centre-lean*(ys-(b['z']+b['thickness']*.5)))
                exposure=np.clip(distance/p['exposure_edge_m'],0,1)
                # Finite, sloped bed faces fade into the connected parent face.
                front=(h(key,25)*2-1)*p['bed_offset_m']
                slope=scale(p['bed_lean'],h(key,26))
                return exposure*(front+slope*(ys-(b['z']+b['thickness']*.5)))
            for k,b in enumerate(beds[:-1]):
                end=b['z']+b['thickness'];use=(v>=b['z'])&(v<end)
                if not use.any():continue
                yy=v[use];t=np.clip((yy-end+b['transition'])/b['transition'],0,1)
                offsets[use]=profile(k,yy)*(1-t)+profile(k+1,yy)*t
            result[mask]=base+offsets
        return result
    def field(u,z):
        # Nearest three sites suffice for corner blending. Equal metric distances
        # describe planar fracture boundaries; irregular rejection-sampled centres
        # prevent a repeated rectangular or hexagonal lattice.
        ds=[np.full_like(u,np.inf) for _ in range(3)];ids=[np.full(u.shape,-1,int) for _ in range(3)]
        for i,s in enumerate(sites):
            d=((u-s['u'])/su)**2+((z-s['z'])/sz)**2;ii=np.full(u.shape,i,int)
            for k in range(3):
                take=d<ds[k];old=ds[k].copy();oldid=ids[k].copy()
                ds[k]=np.where(take,d,ds[k]);ids[k]=np.where(take,ii,ids[k]);d=np.where(take,old,d);ii=np.where(take,oldid,ii)
        values=[face(u,z,i) for i in ids];weights=[np.ones_like(u)]
        centres=np.array([[s['u'],s['z']] for s in sites])
        for k in (1,2):
            delta=centres[ids[k]]-centres[ids[0]]
            normal=np.sqrt((2*delta[:,0]/su**2)**2+(2*delta[:,1]/sz**2)**2)
            distance=(ds[k]-ds[0])/np.maximum(normal,1e-8)
            weights.append(np.clip(1-distance/p['transition_m'],0,1))
        value=sum(v*w for v,w in zip(values,weights))/sum(weights)
        value+=p['small_facets_m']*(noise(u/.37+z*.16,121)*2-1)*(noise(z/.29-u*.11,122)*2-1)
        return value
    return field,dict(model='fracture_bounded_partial_bed_exposure',sites=sites,beds=beds,join='Direct face-value bevel; no automatic perimeter recess')
