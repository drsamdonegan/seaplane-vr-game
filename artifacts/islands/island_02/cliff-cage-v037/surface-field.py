"""Dipping limestone profiles with unequal extents and a curved macro surface."""
import numpy as np
def smooth(a,b,x):
    t=np.clip((x-a)/(b-a),0,1);return t*t*t*(t*(t*6-15)+10)
def basis(y,z):
    a=(y-178)/18;b=(z-19)/15
    return np.c_[np.ones(len(a)),a,b,a*a,a*b,b*b,a*a*a,a*a*b,a*b*b,b*b*b]
def profiles_at(q,y):
    p=q['expanded_profiles'];ys=np.array([x['y_m'] for x in p]);i=np.clip(np.searchsorted(ys,y,side='right')-1,0,len(ys)-2);t=np.clip((y-ys[i])/(ys[i+1]-ys[i]),0,1)
    z=np.array([x['z_m'] for x in p]);x=np.array([x['x_offset_m'] for x in p])
    return z[i]*(1-t[:,None])+z[i+1]*t[:,None],x[i]*(1-t[:,None])+x[i+1]*t[:,None]
def field(q,coords):
    y,z=coords.T;knots,x=profiles_at(q,y);row=np.clip((z[:,None]>=knots).sum(1)-1,0,knots.shape[1]-2);k=np.arange(len(y));s=np.clip((z-knots[k,row])/(knots[k,row+1]-knots[k,row]),0,1)
    relief=x[k,row]*(1-s)+x[k,row+1]*s;m=q['macro_surface']
    return basis(y,z)@np.array(m['coefficients'])+m['x_offset_m']+relief
