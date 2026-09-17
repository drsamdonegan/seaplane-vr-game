"""Finite staggered ledges and angular bedding-aware weathering, without noise."""
import numpy as np
def basis(y,z):
    a=(y-178)/18;b=(z-19)/15
    return np.c_[np.ones(len(a)),a,b,a*a,a*b,b*b,a*a*a,a*a*b,a*b*b,b*b*b]
def profiles_at(q,y):
    p=q['expanded_profiles'];ys=np.array([x['y_m'] for x in p]);i=np.clip(np.searchsorted(ys,y,side='right')-1,0,len(ys)-2);t=np.clip((y-ys[i])/(ys[i+1]-ys[i]),0,1)
    z=np.array([x['z_m'] for x in p]);x=np.array([x['x_offset_m'] for x in p])
    return z[i]*(1-t[:,None])+z[i+1]*t[:,None],x[i]*(1-t[:,None])+x[i+1]*t[:,None]
def ramp(a,b,x):return np.clip((x-a)/(b-a),0,1)
def field(q,coords):
    y,z=coords.T;knots,x=profiles_at(q,y);w=q['weathering'];segments=w['ledge_segments_m'];width=w['segment_ramp_m']
    for j in range(x.shape[1]):
        keep=np.zeros(len(y))
        for a,b in segments[j//2]:keep=np.maximum(keep,np.minimum(ramp(a-width,a,y),1-ramp(b,b+width,y)))
        # Stagger each bed's erosion independently; no vertical extrusion wall.
        x[:,j]*=w['minimum_bedding_fraction']+(w['surviving_fraction']-w['minimum_bedding_fraction'])*keep
    row=np.clip((z[:,None]>=knots).sum(1)-1,0,knots.shape[1]-2);k=np.arange(len(y));s=np.clip((z-knots[k,row])/(knots[k,row+1]-knots[k,row]),0,1)
    relief=x[k,row]*(1-s)+x[k,row+1]*s
    # Broad asymmetric planar facets span several beds; small projection rather
    # than applied boxes. Each group dissolves at different bedding heights.
    facets=np.zeros(len(y))
    for i,g in enumerate(w['fracture_groups']):
        z0,z1=g['z_range'];vertical=np.minimum(ramp(z0,z0+1.1,z),1-ramp(z1-1.25,z1,z));line=g['y_at_z19']+g['slope']*(z-19)
        distance=y-line;recess=np.clip(1-np.abs(distance)/g['half_width'],0,1)
        projection=np.minimum(ramp(-3.3,-.9,distance),1-ramp(.35,2.4,distance))
        facets+=vertical*(g['depth']*recess-w['block_projection_m']*projection)
    m=q['macro_surface'];return basis(y,z)@np.array(m['coefficients'])+m['x_offset_m']+relief+facets
