"""Deterministic exposed envelope of staggered, bevelled planar limestone fragments."""
import numpy as np,math
def make(q):
    p=q['fractured_slabs'];seed=p['seed']
    def h(i,j):
        v=math.sin((i+seed)*127.1+j*311.7)*43758.5453123;return v-math.floor(v)
    cells=[];z=p['z_range_m'][0];k=0
    while z<p['z_range_m'][1]:
        thickness=p['thickness_m'][0]+np.diff(p['thickness_m'])[0]*h(k,1)
        u=p['u_range_m'][0]-(p['length_m'][1]-p['length_m'][0])*h(k,2);j=0
        while u<p['u_range_m'][1]:
            length=p['length_m'][0]+np.diff(p['length_m'])[0]*h(k*107+j,3)
            front=p['front_offset_m']*(h(k*107+j,4)-.5)
            if h(k*107+j,8)<p['missing_fragment_fraction']:front+=p['missing_fragment_depth_m']
            cells.append(dict(u0=float(u),u1=float(u+length),z0=float(z),z1=float(z+thickness),front=float(front),tilt_u=p['front_tilt_u']*(h(k*107+j,5)*2-1),tilt_z=p['front_tilt_z']*(h(k*107+j,6)*2-1),bevel=p['edge_bevel_m'][0]+np.diff(p['edge_bevel_m'])[0]*h(k*107+j,7),phase=float(k*.721+j*.173)))
            u+=length;j+=1
        z+=thickness;k+=1
    def field(u,z):
        # Individual front/edge planes overlap; nearest exposed surface wins.
        # Each bed's neighbouring fragments vary in angle, setback and chipped edge.
        value=np.full(u.shape,p['maximum_recess_m'],float)
        for c in cells:
            height=c['z1']-c['z0'];mid=(c['u0']+c['u1'])*.5
            local_z=z-p['bed_dip']*u-p['warp_amplitude_m']*np.sin(u/p['warp_scale_m']+c['phase'])
            eligible=(u>c['u0']-.7)&(u<c['u1']+.7)&(local_z>c['z0']-.7)&(local_z<c['z1']+.7)
            if not np.any(eligible):continue
            x=u[eligible];y=local_z[eligible];bevel=c['bevel']
            edge=np.maximum.reduce([np.zeros_like(x),(c['u0']+bevel-x)*p['side_bevel_slope'],(x-c['u1']+bevel)*p['side_bevel_slope'],(c['z0']+bevel-y)*p['lower_bevel_slope'],(y-c['z1']+bevel)*p['upper_bevel_slope']])
            plane=c['front']+c['tilt_u']*(x-mid)+c['tilt_z']*(y-(c['z0']+c['z1'])*.5)
            value[eligible]=np.minimum(value[eligible],plane+edge)
        # Coarse faceted relief has differing vertical extents and both signs.
        # It has no continuous raised bottom or full-height repeating columns.
        sx,sz=p['macro_spacing_m'];macro=np.zeros_like(u)
        for k in range(-1,7):
            for j in range(-4,8):
                cx=j*sx+(h(j+31*k,10)-.5)*sx*.8;cz=k*sz+(h(j+31*k,11)-.5)*sz*.7
                d=np.maximum(abs(u-cx)/(sx*.85),abs(z-cz)/(sz*.85));hat=np.maximum(0,1-d)
                macro+=(h(j+31*k,12)*2-1)*p['macro_amplitude_m']*hat
        return value+macro
    return field,cells
