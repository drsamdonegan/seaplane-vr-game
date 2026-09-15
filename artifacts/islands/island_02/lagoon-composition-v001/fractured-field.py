"""Deterministic limestone masses beneath staggered, interrupted bed fragments."""
import numpy as np,math

def make(q):
    p=q['strata'];seed=p['seed']
    def h(i,j):
        x=math.sin((i+seed)*127.1+j*311.7)*43758.5453123
        return x-math.floor(x)
    bands=[];z=p['z_range_m'][0];k=0
    while z<p['z_range_m'][1]:
        thickness=p['thickness_m'][0]+np.diff(p['thickness_m'])[0]*h(k,1)
        u=p['u_range_m'][0]-5*h(k,2);edges=[u];cells=[];j=0
        while u<p['u_range_m'][1]:
            key=k*107+j;length=p['length_m'][0]+np.diff(p['length_m'])[0]*h(key,3)
            front=p['front_offset_m']*(h(key,4)-.5)
            if h(key,8)<p['missing_fraction']:front+=p['missing_depth_m']
            cells.append([u,u+length,front,p['front_tilt_u']*(2*h(key,5)-1),p['front_tilt_z']*(2*h(key,6)-1),p['bevel_m'][0]+np.diff(p['bevel_m'])[0]*h(key,7)])
            u+=length;edges.append(u);j+=1
        bands.append(dict(z0=z,z1=z+thickness,edges=np.array(edges),cells=np.array(cells)))
        z+=thickness;k+=1
    seeds=[];sx,sz=p['mass_spacing_m']
    for k in range(-2,9):
        for j in range(-2,20):
            key=j+47*k
            seeds.append([j*sx+(h(key,20)-.5)*sx*.85,k*sz+(h(key,21)-.5)*sz*.85,p['mass_offset_m']*(2*h(key,22)-1),p['mass_tilt'][0]*(2*h(key,23)-1),p['mass_tilt'][1]*(2*h(key,24)-1)])
    def field(u,z):
        warp=p['warp_amplitude_m'][0]*np.sin(u/p['warp_scale_m'][0])+p['warp_amplitude_m'][1]*np.sin(u/p['warp_scale_m'][1])
        strata_z=z-p['bed_dip']*u-warp
        value=np.full(u.shape,p['maximum_recess_m'],float)
        side,lower,upper=p['bevel_slopes']
        for band in bands:
            ids=np.flatnonzero((strata_z>band['z0']-.5)&(strata_z<band['z1']+.5))
            if not len(ids):continue
            x=u[ids];y=strata_z[ids];center=np.clip(np.searchsorted(band['edges'],x)-1,0,len(band['cells'])-1)
            for shift in (-1,0,1):
                c=band['cells'][np.clip(center+shift,0,len(band['cells'])-1)]
                edge=np.maximum.reduce([np.zeros_like(x),(c[:,0]+c[:,5]-x)*side,(x-c[:,1]+c[:,5])*side,(band['z0']+c[:,5]-y)*lower,(y-band['z1']+c[:,5])*upper])
                plane=c[:,2]+c[:,3]*(x-(c[:,0]+c[:,1])*.5)+c[:,4]*(y-(band['z0']+band['z1'])*.5)
                value[ids]=np.minimum(value[ids],plane+edge)
        d1=np.full(u.shape,np.inf);d2=d1.copy();v1=np.zeros_like(u);v2=v1.copy()
        for cx,cz,front,tx,tz in seeds:
            d=((u-cx)/sx)**2+((z-cz)/sz)**2
            plane=front+tx*(u-cx)+tz*(z-cz)
            closer=d<d1;second=(~closer)&(d<d2)
            d2=np.where(closer,d1,np.where(second,d,d2));v2=np.where(closer,v1,np.where(second,plane,v2))
            d1=np.where(closer,d,d1);v1=np.where(closer,plane,v1)
        gap=d2-d1;t=np.clip(gap/p['mass_blend_distance'],0,1);t=t*t*(3-2*t)
        macro=(.5+.5*t)*v1+(.5-.5*t)*v2+p['mass_fracture_depth_m']*np.exp(-gap/(p['mass_blend_distance']*.5))
        return macro+value
    layout=dict(bands=[dict(z0=b['z0'],z1=b['z1'],cells=b['cells'].tolist()) for b in bands],mass_seeds=seeds)
    return field,layout
