"""Fill a declared crown envelope while leaving the root and lower trunk fixed."""
import numpy as np

def weight(xyz,height):
    low=.25*height;span=.40*height
    u=np.clip((xyz[:,2]-low)/span,0,1);g=u*u*(3-2*u)
    derivative=6*u*(1-u)/span
    return g,derivative

def deform(xyz,setting,height):
    xyz=np.asarray(xyz,dtype=np.float64);gain=setting['gain'];offset=np.asarray(setting['offset_xy_m'])
    assert 1<=gain<=1.6 and np.abs(offset).max()<=.75
    g,dg=weight(xyz,height);s=1+(gain-1)*g
    output=xyz.copy();output[:,:2]=xyz[:,:2]*s[:,None]+g[:,None]*offset
    jac=np.tile(np.eye(3),(len(xyz),1,1));jac[:,0,0]=s;jac[:,1,1]=s
    jac[:,:2,2]=dg[:,None]*((gain-1)*xyz[:,:2]+offset)
    return output,jac

def fit(xyz,low,high,height):
    g,_=weight(xyz,height);active=g>1e-12;x=xyz[active,:2];g=g[active,None]
    assert np.all(xyz[~active]>=low-1e-7) and np.all(xyz[~active]<=high+1e-7)
    lower=(low[:2]-x)/g;upper=(high[:2]-x)/g
    def limits(gain):
        lo=np.maximum((lower-(gain-1)*x).max(0),-.75)
        hi=np.minimum((upper-(gain-1)*x).min(0),.75)
        return lo,hi
    lo,hi=limits(1);assert np.all(lo<=hi)
    a,b=1.,1.6
    for _ in range(60):
        mid=(a+b)/2;lo,hi=limits(mid)
        if np.all(lo<=hi):a=mid
        else:b=mid
    gain=1+(a-1)*.99;lo,hi=limits(gain);offset=np.clip(np.zeros(2),lo,hi)
    setting=dict(gain=float(gain),offset_xy_m=offset.tolist())
    out,jac=deform(xyz,setting,height)
    assert np.all(out>=low-1e-7) and np.all(out<=high+1e-7)
    return setting

def validate(xyz,setting,height):
    output,jac=deform(xyz,setting,height);ids=np.unique(np.linspace(0,len(xyz)-1,min(257,len(xyz))).astype(int));sample=xyz[ids];eps=1e-5
    numeric=np.empty((len(ids),3,3))
    for axis in range(3):
        step=np.zeros(3);step[axis]=eps
        numeric[:,:,axis]=(deform(sample+step,setting,height)[0]-deform(sample-step,setting,height)[0])/(2*eps)
    error=float(np.max(np.abs(numeric-jac[ids])));assert error<1e-6
    fixed=xyz[:,2]<=.25*height;assert np.array_equal(output[fixed],xyz[fixed])
    return dict(jacobian_finite_difference_max_error=error,minimum_jacobian_determinant=float(np.linalg.det(jac).min()),
        lower_quarter_and_root_exact=True,maximum_displacement_m=float(np.linalg.norm(output-xyz,axis=1).max()))
