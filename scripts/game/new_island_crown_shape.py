"""Smooth root-preserving crown shaping, with its analytic normal Jacobian."""
import math
import numpy as np

def deform(xyz,shape,height):
    xyz=np.asarray(xyz,dtype=np.float64)
    assert height>0 and np.isfinite(xyz).all()
    spread=np.asarray(shape.get('spread_xy',[0,0]),dtype=np.float64)
    lean=np.asarray(shape.get('lean_xy_m',[0,0]),dtype=np.float64)
    twist=math.radians(shape.get('twist_deg',0))
    assert spread.shape==lean.shape==(2,) and np.max(np.abs(spread))<=.3
    assert np.max(np.abs(lean))<=.75 and abs(twist)<=math.radians(20)
    u=np.maximum(xyz[:,2],0)/height;w=u*u;dw=2*u/height
    sx=1+spread[0]*w;sy=1+spread[1]*w
    c=np.cos(twist*w);s=np.sin(twist*w)
    x,y=xyz[:,:2].T;qx=c*sx*x-s*sy*y;qy=s*sx*x+c*sy*y
    result=xyz.copy();result[:,0]=qx+lean[0]*w;result[:,1]=qy+lean[1]*w
    jac=np.zeros((len(xyz),3,3),dtype=np.float64)
    jac[:,0,0]=c*sx;jac[:,0,1]=-s*sy;jac[:,1,0]=s*sx;jac[:,1,1]=c*sy;jac[:,2,2]=1
    jac[:,0,2]=dw*(-twist*qy+c*spread[0]*x-s*spread[1]*y+lean[0])
    jac[:,1,2]=dw*(twist*qx+s*spread[0]*x+c*spread[1]*y+lean[1])
    assert np.linalg.det(jac).min()>.5 and np.isfinite(result).all()
    return result,jac

def validate(xyz,shape,height):
    shaped,jac=deform(xyz,shape,height)
    ids=np.unique(np.linspace(0,len(xyz)-1,min(257,len(xyz))).astype(int));sample=xyz[ids];epsilon=1e-5
    numeric=np.empty((len(ids),3,3))
    for axis in range(3):
        step=np.zeros(3);step[axis]=epsilon
        numeric[:,:,axis]=(deform(sample+step,shape,height)[0]-deform(sample-step,shape,height)[0])/(2*epsilon)
    error=float(np.max(np.abs(numeric-jac[ids])))
    assert error<1e-6,error
    root,jroot=deform(np.zeros((1,3)),shape,height)
    assert np.array_equal(root,np.zeros((1,3))) and np.array_equal(jroot[0],np.eye(3))
    assert np.array_equal(shaped[xyz[:,2]<=0],xyz[xyz[:,2]<=0])
    return dict(jacobian_finite_difference_max_error=error,minimum_jacobian_determinant=float(np.linalg.det(jac).min()),
                root_and_below_ground_preserved=True,maximum_source_displacement_m=float(np.linalg.norm(shaped-xyz,axis=1).max()))
