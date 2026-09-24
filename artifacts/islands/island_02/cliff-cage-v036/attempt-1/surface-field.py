"""Broader connected bedding follows the surveyed canonical wall curvature."""
import numpy as np
def smooth(a,b,x):
    t=np.clip((x-a)/(b-a),0,1);return t*t*t*(t*(t*6-15)+10)
def basis(y,z):
    a=(y-178)/18;b=(z-19)/15
    return np.c_[np.ones(len(a)),a,b,a*a,a*b,b*b,a*a*a,a*a*b,a*b*b,b*b*b]
def field(q,coords):
    y,z=coords.T;m=q['macro_surface'];left=165+.42*(1+np.sin(z*.37));right=194-.38*(1+np.sin(z*.31+2))
    bottom=6+.45*(1+np.sin(y*.41));top=34-.6*(1+np.sin(y*.27+1))
    weight=smooth(0,1,np.minimum.reduce([(y-left)/m['fade_y_m'],(right-y)/m['fade_y_m'],(z-bottom)/m['fade_z_m'],(top-z)/m['fade_z_m']]))
    profiles=q['expanded_profiles'];columns=np.array([p['y_m'] for p in profiles]);i=np.clip(np.searchsorted(columns,y,side='right')-1,0,len(columns)-2);t=np.clip((y-columns[i])/(columns[i+1]-columns[i]),0,1);k=np.arange(len(y))
    values=np.array([np.interp(z,p['z_m'],p['x_offset_m']) for p in profiles]);relief=values[i,k]*(1-t)+values[i+1,k]*t
    # Broad oblique breaks taper over a few metres; no added intersecting cladding.
    for cy,cz,dip,depth in [(182.3,23.8,.43,-.13),(186.4,14.6,-.34,.11),(172,28.4,.29,-.10)]:
        dz=z-cz-dip*(y-cy);relief+=depth*np.maximum(0,1-abs(y-cy)/3.1)*np.maximum(0,1-abs(dz)/.5)
    return basis(y,z)@np.asarray(m['coefficients'])+m['x_offset_m']+relief,weight
def report(q):
    return dict(method='Expanded connected stepped profiles on surveyed curved canonical wall',bounds=q['surface_patch']['bounds'],macro_surface=q['macro_surface'],profiles=q['expanded_profiles'],existing35_core_retained=True,added_vertices=0,added_triangles=0)
