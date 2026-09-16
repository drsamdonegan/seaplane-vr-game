"""Shallow broken limestone beds evaluated on the existing dense source mesh.

Positions, rather than additional cut geometry, describe this bounded trial.
The irregular feather boundary returns exactly to the parent surface.
"""
import numpy as np

def smooth(a,b,x):
    t=np.clip((x-a)/(b-a),0,1);return t*t*t*(t*(t*6-15)+10)

def field(q,coords):
    s=q['surface_patch'];y,z=coords.T;Y=y-174;Z=z-17.3
    left=168.8+.42*(1+np.sin(Z*1.16+.7))+.18*(1+np.sin(Z*2.23))
    right=179.2-.36*(1+np.sin(Z*.94+2.1))-.16*(1+np.sin(Z*2.07+.2))
    bottom=13.5+.25*(1+np.sin(Y*.91+.5));top=21.3-.28*(1+np.sin(Y*.85+1.6))
    weight=smooth(0,1,np.minimum.reduce([(y-left)/1.45,(right-y)/1.45,(z-bottom)/1.15,(top-z)/1.15]))
    # Broad geological lean plus subtle face variation. No deep negative slots.
    target=s['base_x_plane'][0]*Y+s['base_x_plane'][1]*Z+s['base_x_plane'][2]
    target+=.055*np.sin(Y*1.51+Z*.38)+.035*np.sin(Y*2.37-Z*1.09)+.025*np.sin(Y*.6+Z*3.4)
    for level,start,end,depth,under,upper,dip,phase in s['beds']:
        local=y-(start+end)*.5
        bed_z=level+dip*local+.065*np.sin(local*1.37+phase)+.032*np.sin(local*3.3-phase)
        dz=z-bed_z
        # Unequal ends and short chipped interruptions prevent continuous rails.
        ending=smooth(start,start+.65,y)*(1-smooth(end-.9,end,y))
        chip=1-.42*np.exp(-((local-.55*np.sin(phase))/.26)**2)
        breadth=smooth(-under,0,dz)*(1-smooth(upper*.3,upper,dz))
        target-=depth*ending*chip*breadth
    return target,weight

def evaluate(q,coords,old_x,power):
    target,weight=field(q,coords);return old_x+weight*power*(target-old_x)

def report(q):
    ys=np.linspace(169.8,178.2,6);zs=np.linspace(14.5,20.3,9);coords=np.array([(y,z) for z in zs for y in ys]);x,w=field(q,coords);tri=[]
    for r in range(8):
        for c in range(5):
            a=r*6+c;tri.extend([[a,a+1,a+7],[a,a+7,a+6]])
    return dict(method='Continuous broken bedding on exact existing topology; no cutting or welding',control_vertices=np.c_[coords,x].tolist(),triangles=tri,grid_purpose='Contact sampling only; these are not mesh planes',beds=q['surface_patch']['beds'],bounds=q['surface_patch']['bounds'],feather='Quintic blend inside irregular four-sided boundary',added_vertices=0,added_triangles=0)
