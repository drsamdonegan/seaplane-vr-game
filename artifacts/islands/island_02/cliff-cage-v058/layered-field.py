"""Continuous broad geological field shared by source58 numerical studies."""
from pathlib import Path
import numpy as np,json
H=Path(__file__).parent
def ramp(t):
    t=np.clip(t,0,1);return t*t*(3-2*t)
def evaluator():
    q=json.loads((H/'layered-config.json').read_text());d=np.load(H/'layered-field.npz');field=d['scan'];capfront=d['capfront'];center=float(np.median(field));support=q['support'];y0,y1=support['y'];z0,z1=support['z'];plants=json.loads((H.with_name('canopy-v026')/'manifest.json').read_text())['placements'];roots=[(r['location_m'][1],r['ground_z_m']) for r in plants if y0-6<=r['location_m'][1]<=y1+6 and z0-6<=r['ground_z_m']<=z1+6];capyz=np.unique(capfront[:,1:],axis=0)
    def evaluate(ref,unused=None):
        v=ref.copy();y=-ref[:,1].astype(float);z=ref[:,2].astype(float);fade=ramp((y-y0)/support['fade_y'])*ramp((y1-y)/support['fade_y'])*ramp((z-z0)/support['fade_z'])*ramp((z1-z)/support['fade_z']);fade[ref[:,0]>=65]=0;rd=np.full(len(v),np.inf)
        for ry,rz in roots:rd=np.minimum(rd,np.hypot(y-ry,z-rz))
        fade*=ramp((rd-2.5)/3.5);ed=np.full(len(v),np.inf)
        for p in capyz:ed=np.minimum(ed,np.hypot(ref[:,1]-p[0],z-p[1]))
        fade*=ramp(ed/3.0);ids=np.flatnonzero(fade>0)
        sy=y[ids]+.6*np.sin(z[ids]*.21);sz=z[ids]+.38*np.sin(y[ids]*.17)+.16*np.sin(y[ids]*.41);py=((sy-y0)/q['scan_period_m'][0]%1)*field.shape[1];pz=((sz-z0)/q['scan_period_m'][1]%1)*field.shape[0];iy=np.floor(py).astype(int);iz=np.floor(pz).astype(int);a=py-iy;b=pz-iz;jy=(iy+1)%field.shape[1];jz=(iz+1)%field.shape[0];sample=(1-a)*(1-b)*field[iz,iy]+a*(1-b)*field[iz,jy]+(1-a)*b*field[jz,iy]+a*b*field[jz,jy];relief=-q['relief_scale_m']*(sample-center)
        aa=(y[ids]-188)/30;bb=(z[ids]-22)/20;macro=np.c_[np.ones(len(ids)),aa,bb,aa*aa,aa*bb,bb*bb,aa**3,aa*aa*bb,aa*bb*bb,bb**3]@q['macro_coefficients'];target=macro+relief-.1+np.interp(y[ids]+.35*np.sin(z[ids]*.12),q['buttress_y'],q['buttress_depth_m']);v[ids,0]=(ref[ids,0]+q['compression']*fade[ids]*(target-ref[ids,0])).astype(np.float32)
        return v
    return evaluate
