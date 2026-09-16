"""Continuous sedimentary cross-sections with finite fractures, not slab-cell tiling."""
import math,numpy as np

def make(q):
    p=q['erosional_strata'];seed=p['seed']
    def h(i,j):
        a=math.sin((i+seed)*127.1+j*311.7)*43758.5453123;return a-math.floor(a)
    def scale(r,t):return r[0]+(r[1]-r[0])*t
    def noise(x,j,smooth=False):
        i=np.floor(x);t=x-i
        if smooth:t=t*t*(3-2*t)
        a=np.sin((i+seed)*127.1+j*311.7)*43758.5453123;b=np.sin((i+seed+1)*127.1+j*311.7)*43758.5453123
        return (a-np.floor(a))*(1-t)+(b-np.floor(b))*t
    beds=[];height=p['z_range_m'][0];i=0
    while height<p['z_range_m'][1]+4:
        thick=scale(p['bed_thickness_m'],h(i,1))
        if h(i,2)<p['thick_bed_fraction']:thick*=p['thick_bed_multiplier']
        xs=[p['u_range_m'][0]-20];ys=[];j=0
        while xs[-1]<p['u_range_m'][1]+20:
            ys.append((h(i*101+j,4)*2-1)*p['profile_offset_m']);xs.append(xs[-1]+scale(p['profile_knot_spacing_m'],h(i*101+j,5)));j+=1
        ys.append((h(i*101+j,4)*2-1)*p['profile_offset_m'])
        beds.append(dict(z=height,thickness=thick,u=xs,front=ys,transition=scale(p['transition_width_m'],h(i,6)),lean=scale(p['face_lean'],h(i,7))))
        height+=thick;i+=1
    joints=[];scars=[]
    for i in range(p['joint_count']):
        joints.append(dict(u=scale(p['u_range_m'],h(i,30)),z=scale(p['z_range_m'],h(i,31)),length=scale(p['joint_length_m'],h(i,32)),width=scale(p['joint_width_m'],h(i,33)),depth=scale(p['joint_depth_m'],h(i,34)),lean=p['joint_lean']*(h(i,35)*2-1)))
    for i in range(p['scar_count']):
        scars.append(dict(u=scale(p['u_range_m'],h(i,40)),z=scale(p['z_range_m'],h(i,41)),width=scale(p['scar_width_m'],h(i,42)),height=scale(p['scar_height_m'],h(i,43)),depth=scale(p['scar_depth_m'],h(i,44)),lean=.2*(h(i,45)*2-1)))
    e=q['short_front_erosion']
    def profile(b,i,x):
        base=np.interp(x,b['u'],b['front'])
        return base+sum(a*(noise(x/scale+e['seed']*.01,160+i*7+k)*2-1) for k,(scale,a) in enumerate(zip(e['scales_m'],e['amplitudes_m'])))
    def field(u,z):
        warp=sum(a*(noise(u/s,80+k,True)*2-1) for k,(s,a) in enumerate(zip(p['bed_warp_scales_m'],p['bed_warp_amplitudes_m'])))
        zz=z-p['bed_dip']*u-warp;value=np.zeros_like(u)
        # A bed is an exposed slice of connected rock. Adjacent radial profiles share
        # one beveled transition; there is no empty/recessed border around each cell.
        for i,b in enumerate(beds[:-1]):
            end=b['z']+b['thickness'];use=(zz>=b['z'])&(zz<end)
            if not use.any():continue
            x=u[use];y=zz[use];nxt=beds[i+1]
            face=profile(b,i,x)+b['lean']*(y-(b['z']+end)*.5)
            next_face=profile(nxt,i+1,x)-nxt['lean']*nxt['thickness']*.5
            bevel=np.clip((y-(end-b['transition']))/b['transition'],0,1)
            value[use]=face*(1-bevel)+next_face*bevel
        # Broad intersecting planar slopes make masses spanning several beds.
        u0=u/p['mass_width_m'];z0=z/p['mass_height_m'];zi=np.floor(z0);zt=z0-zi
        masses=(noise(u0+.15*z0,110+0)*2-1)*(.8+.2*noise(z0,115))
        masses+=.35*(noise(z0-.12*u0,113)*2-1)
        value+=p['mass_relief_m']*masses
        # Finite fracture planes and small erosional pockets are sparse, not a grid.
        for j in joints:
            dy=(zz-j['z'])/(j['length']*.5);dx=abs(u-j['u']-j['lean']*(zz-j['z']))/j['width']
            value+=j['depth']*np.maximum(0,1-dx)*np.clip((1-abs(dy))*3,0,1)
        for s in scars:
            dx=(u-s['u'])/s['width'];dy=(zz-s['z']-s['lean']*(u-s['u']))/s['height']
            d=np.maximum(abs(dx),abs(dy));value+=s['depth']*np.clip((1-d)*2,0,1)
        value+=p['micro_chips_m']*(noise(u/.38+z*.13,121)*2-1)*(noise(z/.41-u*.09,122)*2-1)
        return value
    return field,dict(model='continuous_erosion_profiles',beds=beds,joints=joints,scars=scars)
