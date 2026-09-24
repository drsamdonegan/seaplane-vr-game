"""Continuous deformation evaluator, preserving the retained composition warp."""
from pathlib import Path
import numpy as np,json,math,runpy
H=Path(__file__).parent

def make(q):
    metric_offset=runpy.run_path(str(H/'metric-offset.py'))['make'](q)
    field=np.load(H/'wall-field.npz');us,zs=field['u_m'],field['z_m'];step=q['field_spacing_m'];bounds=field['boundaries_u_m']
    compose=runpy.run_path(str(H.with_name('lagoon-shape-v002')/'shape-field.py'))['deform']
    config=json.loads((H.with_name('lagoon-shape-v002')/'config.json').read_text())
    def smooth(a,b,x):
        t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
    def sample(table,u,z):
        i=np.clip(np.floor((u-us[0])/step).astype(int),0,len(us)-2);s=np.clip((u-us[i])/step,0,1)
        j=np.clip(np.floor((z-zs[0])/step).astype(int),0,len(zs)-2);t=np.clip((z-zs[j])/step,0,1)
        return (1-s)*((1-t)*table[i,j]+t*table[i,j+1])+s*((1-t)*table[i+1,j]+t*table[i+1,j+1])
    def evaluate(chart,current,top,return_chart=False):
        xy=chart[:,:2]*[1,-1]-q['centre_xy_m'];z=current[:,2];r=np.linalg.norm(xy,axis=1)
        u=(np.arctan2(xy[:,1],xy[:,0])-math.radians(q['chart_angle_deg']))*q['chart_radius_m']
        weight=smooth(*q['lower_fade_m'],z)*(1-smooth(top-q['top_fade_below_m'][0],top-q['top_fade_below_m'][1],z))
        distance=np.min(np.array([abs(u-np.interp(z,zs,b)) for b in bounds]),axis=0)
        weight*=smooth(0,q['boundary_fade_m'],distance)
        base_delta=(1-q['old_relief_fraction'])*(sample(field['filtered_radius_m'],u,z)-r)*weight
        target_depth=sample(field['relief_m'],u,z)*weight
        revised=metric_offset(chart,base_delta,target_depth)
        expected=current.copy();expected[:,:2]+=compose(revised*[1,-1,1],config)[:,:2]*[1,-1]-compose(chart*[1,-1,1],config)[:,:2]*[1,-1]
        return revised if return_chart else expected
    return evaluate
