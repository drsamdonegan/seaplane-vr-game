"""Solve for final horizontal normal depth while retaining a radial stable chart."""
from pathlib import Path
import numpy as np,json,runpy
S=Path(__file__).parent
def make(q):
    compose=runpy.run_path(str(S.with_name('lagoon-shape-v002')/'shape-field.py'))['deform']
    config=json.loads((S.with_name('lagoon-shape-v002')/'config.json').read_text());control=q['metric_relief'];centre=np.array(q['centre_xy_m'])
    def mapped(p):return compose(p,config)[:,:2]
    def solve(chart,base_delta,desired_depth):
        p=chart.astype(float)*[1,-1,1];radial=p[:,:2]-centre;radial/=np.linalg.norm(radial,axis=1)[:,None]
        dr=np.c_[radial,np.zeros(len(p))];tangent=np.c_[-radial[:,1],radial[:,0],np.zeros(len(p))]
        base=p+dr*base_delta[:,None];origin=mapped(base);e=.001
        tan=(mapped(base+tangent*e)-mapped(base-tangent*e))/(2*e)
        normal=np.c_[tan[:,1],-tan[:,0]];normal/=np.linalg.norm(normal,axis=1)[:,None]
        radial_derivative=(mapped(base+dr*e)-mapped(base-dr*e))/(2*e)
        derivative=np.sum(radial_derivative*normal,axis=1);normal[derivative<0]*=-1;derivative=abs(derivative)
        assert np.all(derivative>.015),'Composition nearly singular for radial relief'
        limit=control['maximum_raw_radial_shift_m'];shift=np.clip(desired_depth/derivative,-limit,limit)
        for iteration in range(control['maximum_iterations']):
            raw=base+dr*shift[:,None];residual=np.sum((mapped(raw)-origin)*normal,axis=1)-desired_depth
            if np.max(abs(residual))<control['normal_distance_tolerance_m']:break
            derivative=np.sum((mapped(raw+dr*e)-mapped(raw-dr*e))*normal,axis=1)/(2*e)
            assert np.all(derivative>.015),'Radial inverse changed orientation'
            shift=np.clip(shift-residual/derivative,-limit,limit)
        assert np.max(abs(residual))<control['normal_distance_tolerance_m'],float(np.max(abs(residual)))
        return raw*[1,-1,1]
    return solve
