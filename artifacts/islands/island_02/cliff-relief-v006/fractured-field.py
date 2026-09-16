"""Connected weathered bedding with irregular, leaning joints and planar fronts."""
import numpy as np,math

def make(q):
    p=q['fractured_slabs'];seed=p['seed']
    def h(i,j):
        v=math.sin((i+seed)*127.1+j*311.7)*43758.5453123;return v-math.floor(v)
    def noise(x,channel):
        i=np.floor(x);t=x-i;t=t*t*(3-2*t)
        a=np.sin((i+seed)*127.1+channel*311.7)*43758.5453123
        b=np.sin((i+1+seed)*127.1+channel*311.7)*43758.5453123
        return (a-np.floor(a))*(1-t)+(b-np.floor(b))*t
    cells=[];z=p['z_range_m'][0];k=0
    while z<p['z_range_m'][1]:
        thickness=p['thickness_m'][0]+np.diff(p['thickness_m'])[0]*h(k,1)
        if h(k,22)<p['thick_bed_fraction']:thickness*=p['thick_bed_multiplier']
        u=p['u_range_m'][0]-(p['length_m'][1]-p['length_m'][0])*h(k,2);j=0
        while u<p['u_range_m'][1]:
            length=p['length_m'][0]+np.diff(p['length_m'])[0]*h(k*107+j,3)
            front=p['front_offset_m']*(h(k*107+j,4)-.5)
            if h(k*107+j,8)<p['missing_fragment_fraction']:front+=p['missing_fragment_depth_m']
            cells.append(dict(u0=float(u),u1=float(u+length),z0=float(z),z1=float(z+thickness),front=float(front),
                tilt_u=p['front_tilt_u']*(h(k*107+j,5)*2-1),tilt_z=p['front_tilt_z']*(h(k*107+j,6)*2-1),
                bevel=p['edge_bevel_m'][0]+np.diff(p['edge_bevel_m'])[0]*h(k*107+j,7),phase=float(k*.721+j*.173),bed=k,
                joint_lean=p['joint_lean']*(h(k,19)*2-1)))
            u+=length;j+=1
        z+=thickness;k+=1
    def field(u,z):
        value=np.full(u.shape,p['maximum_recess_m'],float)
        shared_warp=sum(amplitude*(noise(u/scale,27+i)*2-1) for i,(scale,amplitude) in enumerate(zip(p['bed_noise_scales_m'],p['bed_noise_amplitudes_m'])))
        for c in cells:
            mid=(c['u0']+c['u1'])*.5;zm=(c['z0']+c['z1'])*.5
            local_z=z-p['bed_dip']*u-shared_warp-p['course_wave_m']*(noise(u/1.9,c['bed']+40)*2-1)
            local_u=u-c['joint_lean']*(local_z-zm)-p['joint_wander_m']*(noise(local_z/p['joint_wander_scale_m'],c['bed']+61)*2-1)
            eligible=(local_u>c['u0']-.7)&(local_u<c['u1']+.7)&(local_z>c['z0']-.7)&(local_z<c['z1']+.7)
            if not np.any(eligible):continue
            x=local_u[eligible];y=local_z[eligible]
            bevel=c['bevel']*(.8+.7*noise(x/.65+c['phase'],81))
            edge=np.maximum.reduce([np.zeros_like(x),(c['u0']+bevel-x)*p['side_bevel_slope'],(x-c['u1']+bevel)*p['side_bevel_slope'],
                (c['z0']+bevel-y)*p['lower_bevel_slope'],(y-c['z1']+bevel)*p['upper_bevel_slope']])
            plane=c['front']+c['tilt_u']*(x-mid)+c['tilt_z']*(y-zm)
            chips=p['edge_chip_depth_m']*np.maximum(0,noise(x/p['edge_chip_scale_m']+c['phase'],92)-.5)*2
            chips*=np.maximum(np.exp(-abs(y-c['z0'])/(c['bevel']*2)),np.exp(-abs(y-c['z1'])/(c['bevel']*2)))
            value[eligible]=np.minimum(value[eligible],plane+edge+chips)
        sx,sz=p['macro_spacing_m'];macro=np.zeros_like(u)
        for k in range(-1,7):
            for j in range(-4,8):
                cx=j*sx+(h(j+31*k,10)-.5)*sx*.8;cz=k*sz+(h(j+31*k,11)-.5)*sz*.7
                d=np.maximum(abs(u-cx)/(sx*.85),abs(z-cz)/(sz*.85));hat=np.maximum(0,1-d)
                macro+=(h(j+31*k,12)*2-1)*p['macro_amplitude_m']*hat
        return value+macro
    return field,cells
