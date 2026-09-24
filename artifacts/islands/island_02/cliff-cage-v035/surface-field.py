"""Connected stepped limestone profiles, evaluated on the saved34 mesh."""
import numpy as np
def smooth(a,b,x):
    t=np.clip((x-a)/(b-a),0,1);return t*t*t*(t*(t*6-15)+10)
def field(q,coords):
    s=q['surface_patch'];y,z=coords.T;Y=y-174;Z=z-17.3
    left=168.8+.42*(1+np.sin(Z*1.16+.7))+.18*(1+np.sin(Z*2.23))
    right=179.2-.36*(1+np.sin(Z*.94+2.1))-.16*(1+np.sin(Z*2.07+.2))
    bottom=13.5+.25*(1+np.sin(Y*.91+.5));top=21.3-.28*(1+np.sin(Y*.85+1.6))
    weight=smooth(0,1,np.minimum.reduce([(y-left)/1.45,(right-y)/1.45,(z-bottom)/1.15,(top-z)/1.15]))
    target=s['base_x_plane'][0]*Y+s['base_x_plane'][1]*Z+s['base_x_plane'][2]
    columns=np.asarray(s['profile_y_m']);index=np.clip(np.searchsorted(columns,y,side='right')-1,0,len(columns)-2);t=np.clip((y-columns[index])/(columns[index+1]-columns[index]),0,1)
    # Straight broad faces connect unequal steps. Different column profiles make
    # ledges change depth, dip and terminate locally without rounded rib lobes.
    values=np.array([np.interp(z,p['z_m'],p['x_offset_m']) for p in s['profiles']]);k=np.arange(len(y))
    target+=values[index,k]*(1-t)+values[index+1,k]*t
    return target,weight
def report(q):
    ys=np.linspace(169.8,178.2,6);zs=np.linspace(14.5,20.3,9);coords=np.array([(y,z) for z in zs for y in ys]);x,w=field(q,coords);tri=[]
    for r in range(8):
        for c in range(5):
            a=r*6+c;tri.extend([[a,a+1,a+7],[a,a+7,a+6]])
    return dict(method='Connected irregular piecewise stepped profiles on exact34 topology',control_vertices=np.c_[coords,x].tolist(),triangles=tri,grid_purpose='Contact sampling only; not mesh planes',bounds=q['surface_patch']['bounds'],profiles=q['surface_patch']['profiles'],profile_y_m=q['surface_patch']['profile_y_m'],feather='Same irregular quintic blend boundary as34',added_vertices=0,added_triangles=0)
