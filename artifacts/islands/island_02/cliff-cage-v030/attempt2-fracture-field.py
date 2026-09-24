"""Connected piecewise planar volumes, evaluated in the stable wall chart.

Overlapping positive envelopes form one rock mass; a bounded oblique negative
envelope breaks its recessed contact. Every affine transition is cut into the
source topology. The former ledge2 field is removed before the new field is added.
"""
import numpy as np

def construct(q,u,z,strength):
    p=q['ledges'][2];spec=next(x for x in q['ridge_group'] if x['index']==2)
    w=p['width'];dip=p['dip'];mid=sum(p['u'])*.5;offset=p['z']-dip*mid
    left=p['end_fade_m'][0]*spec['left'];right=p['end_fade_m'][1]*spec['right'];ls,rs=spec['end_shear'];fu,fz=spec['front_lean']
    old=np.array([[-dip/(spec['lower']*w),1/(spec['lower']*w),(-offset+1.2*w)/(spec['lower']*w)],
                  [dip/(spec['upper']*w),-1/(spec['upper']*w),(offset+w)/(spec['upper']*w)],
                  [(1+ls*dip)/left,-ls/left,(-p['u'][0]+ls*offset)/left],
                  [(-1-rs*dip)/right,rs/right,(p['u'][1]-rs*offset)/right],
                  [fu,fz,1-fu*mid-fz*p['z']]],float)
    old_total=p['amplitude']*np.maximum(0,np.min(old@np.array([u,z,np.ones(len(u))]),axis=0))*strength
    groups=[]
    for spec in q['fracture_group']:
        lo,hi=spec['u'];bottom,top=spec['z'];cu,cz=spec['centre'];bd,td=spec['dip'];ls,rs=spec['end_shear'];br,tr,lr,rr=spec['ramp'];fu,fz=spec['front_lean']
        branches=np.array([[-bd/br,1/br,(-bottom+bd*cu)/br],
                           [td/tr,-1/tr,(top-td*cu)/tr],
                           [1/lr,-ls/lr,(-lo+ls*cz)/lr],
                           [-1/rr,rs/rr,(hi-rs*cz)/rr],
                           [fu,fz,1-fu*cu-fz*cz],[0,0,0]],float)
        corners=[];lines=[]
        for i in range(6):
            for j in range(i):
                line=branches[i]-branches[j];length=np.linalg.norm(line[:2])
                if length>1e-10:
                    equation=line/length;point=-equation[2]*equation[:2];direction=np.array([-equation[1],equation[0]])
                    # Cut only where this pair is an active minimum. A profile
                    # boundary (zero branch) requires all other planes >= zero.
                    reference=branches[j];constraints=[branches[k]-reference for k in range(5) if k not in (i,j)]
                    if i!=5:constraints.append(reference)
                    low,high=-1e6,1e6;valid=True
                    for plane in constraints:
                        slope=float(plane[:2]@direction);offset=float(plane[:2]@point+plane[2])
                        if abs(slope)<1e-10:
                            if offset < -1e-8:valid=False;break
                        elif slope>0:low=max(low,-offset/slope)
                        else:high=min(high,-offset/slope)
                    if valid and high-low>1e-6:
                        assert abs(low)<1e5 and abs(high)<1e5
                        ends=point+np.array([low,high])[:,None]*direction
                        bounds=[float(ends[:,0].min()-.0005),float(ends[:,0].max()+.0005),float(ends[:,1].min()-.0005),float(ends[:,1].max()+.0005)]
                        lines.append(dict(equation=equation,bounds=bounds))
                if i<4 and abs(np.linalg.det(branches[[i,j],:2]))>1e-8:
                    pt=np.linalg.solve(branches[[i,j],:2],-branches[[i,j],2])
                    if np.min(branches[:4]@np.r_[pt,1])>=-1e-8:corners.append(pt)
        assert len(corners)==4
        corners=np.array(corners);bounds=[float(corners[:,0].min()-.1),float(corners[:,0].max()+.1),float(corners[:,1].min()-.1),float(corners[:,1].max()+.1)]
        groups.append(dict(index=spec['name'],amplitude=spec['amplitude'],branches=branches,lines=lines,bounds=bounds))
    # Include the former ledge's entire support when checking mutation scope.
    # Its existing source29 ridge topology already encodes these transitions.
    old_bounds=[-21,-5.5,15.5,18.7]
    groups.append(dict(index='removed_old_ledge2',amplitude=0,branches=np.zeros((6,3)),lines=[],bounds=old_bounds))
    return old_total,groups
