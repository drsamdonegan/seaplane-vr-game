"""Clip connected strata with sparse, irregular planar fracture wedges."""
from pathlib import Path
import math,runpy,numpy as np
H=Path(__file__).parent

def make(q):
    base,layout=runpy.run_path(str(H/'strata-field.py'))['make'](q);p=q['fracture_spalls'];seed=p['seed']
    def h(i,j):
        v=math.sin((i+seed)*127.1+j*311.7)*43758.5453123;return v-math.floor(v)
    def scale(r,t):return r[0]+(r[1]-r[0])*t
    cuts=[]
    for i in range(p['count']):
        u=scale(p['u_range_m'],h(i,1));z=scale(p['z_range_m'],h(i,2));w=scale(p['half_width_m'],h(i,3));height=scale(p['half_height_m'],h(i,4))
        level=float(base(np.array([u]),np.array([z]))[0])+scale(p['depth_m'],h(i,5));phase=h(i,6)*.35
        sides=[]
        for j in range(p['side_count']):
            angle=2*math.pi*j/p['side_count']+phase+(h(i*11+j,7)*2-1)*p['normal_jitter']
            sides.append([math.cos(angle)/w,math.sin(angle)/height,scale(p['plane_distance'],h(i*11+j,8))])
        cuts.append(dict(u=u,z=z,half_width=w,half_height=height,level=level,sides=sides,tilt_u=p['front_tilt_u']*(h(i,9)*2-1),tilt_z=p['front_tilt_z']*(h(i,10)*2-1)))
    def field(u,z):
        value=base(u,z)
        for c in cuts:
            # Bound the finite cut before evaluating its irregular convex planes.
            use=(abs(u-c['u'])<c['half_width']*2)&(abs(z-c['z'])<c['half_height']*2)
            if not use.any():continue
            x=u[use]-c['u'];y=z[use]-c['z'];old=value[use]
            distance=np.minimum.reduce([(d-a*x-b*y)/math.hypot(a,b) for a,b,d in c['sides']])
            # Where the rock lies in front of the plane it is cut away. The finite
            # bevel joins the exposed plane continuously into surrounding rock.
            front=c['level']+c['tilt_u']*x+c['tilt_z']*y
            value[use]=np.maximum(old,np.minimum(front,old+np.maximum(0,distance)*p['edge_slope']))
        return value
    return field,dict(model='continuous_strata_with_finite_fracture_planes',strata=layout,fracture_cuts=cuts)
