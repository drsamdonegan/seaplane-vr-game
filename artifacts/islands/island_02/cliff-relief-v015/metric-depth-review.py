"""Read saved float32 mesh output and independently measure its normal-depth error."""
from pathlib import Path
import numpy as np,json,runpy,math,hashlib
S=Path(__file__).parent;q=json.loads((S/'config.json').read_text());field=np.load(S/'wall-field.npz');us,zs=field['u_m'],field['z_m'];step=q['field_spacing_m']
compose=runpy.run_path(str(S.with_name('lagoon-shape-v002')/'shape-field.py'))['deform'];cfg=json.loads((S.with_name('lagoon-shape-v002')/'config.json').read_text())
def smooth(a,b,x):
    t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def sample(table,u,z):
    i=np.clip(np.floor((u-us[0])/step).astype(int),0,len(us)-2);s=np.clip((u-us[i])/step,0,1)
    j=np.clip(np.floor((z-zs[0])/step).astype(int),0,len(zs)-2);t=np.clip((z-zs[j])/step,0,1)
    return (1-s)*((1-t)*table[i,j]+t*table[i,j+1])+s*((1-t)*table[i+1,j]+t*table[i+1,j+1])
rows=[]
for sector in (4,5):
    name=f'SM_Island02_Sector_{sector:02d}';old=np.load(S.with_name('massing-v035')/(name+'.npz'))['blender_vertices_m'].astype(float)
    new=np.load(S/(name+'.npz'))['blender_vertices_m'].astype(float);raw=np.load(S.with_name('massing-v033')/(name+'.npz'))['blender_vertices_m'].astype(float)
    ids=np.arange(33640).reshape(145,232)[:,3:132].ravel();p=raw[ids]*[1,-1,1];z=old[ids,2];radial=p[:,:2]-q['centre_xy_m'];r=np.linalg.norm(radial,axis=1);dr=np.c_[radial/r[:,None],np.zeros(len(ids))]
    u=(np.arctan2(radial[:,1],radial[:,0])-math.radians(q['chart_angle_deg']))*q['chart_radius_m'];top=old[(ids//232)*232+131,2]
    w=smooth(*q['lower_fade_m'],z)*(1-smooth(top-q['top_fade_below_m'][0],top-q['top_fade_below_m'][1],z))
    distance=np.min(np.array([abs(u-np.interp(z,zs,b)) for b in field['boundaries_u_m']]),axis=0);w*=smooth(0,q['boundary_fade_m'],distance)
    baseline=p+dr*((1-q['old_relief_fraction'])*(sample(field['filtered_radius_m'],u,z)-r)*w)[:,None]
    tangent=np.c_[-dr[:,1],dr[:,0],np.zeros(len(ids))];e=.004
    tan=(compose(baseline+tangent*e,cfg)[:,:2]-compose(baseline-tangent*e,cfg)[:,:2])/(2*e)
    normal=np.c_[tan[:,1],-tan[:,0]];normal/=np.linalg.norm(normal,axis=1)[:,None]
    transformed_radial=(compose(baseline+dr*e,cfg)[:,:2]-compose(baseline-dr*e,cfg)[:,:2])/(2*e)
    normal[np.sum(normal*transformed_radial,axis=1)<0]*=-1
    actual_base=old[ids,:2]*[1,-1]+compose(baseline,cfg)[:,:2]-compose(p,cfg)[:,:2]
    observed=np.sum((new[ids,:2]*[1,-1]-actual_base)*normal,axis=1);desired=sample(field['relief_m'],u,z)*w
    error=abs(observed-desired);assert error.max()<.00005,float(error.max())
    rows.append(dict(sector=sector,original_wall_vertices=len(ids),maximum_saved_depth_error_m=float(error.max()),requested_depth_percentiles_m=np.percentile(desired,[0,10,50,90,100]).tolist(),observed_depth_percentiles_m=np.percentile(observed,[0,10,50,90,100]).tolist()))
result=dict(result='SAVED_METRIC_RELIEF_DEPTH_PASS',source_sha256=hashlib.sha256((S/'DriftwoodCove_CliffRelief.blend').read_bytes()).hexdigest(),records=rows,scope='Saved original wall vertices; independent finite-difference tangent step0.004m versus solver0.001m. Does not prove interpolated edge error, shading normals, global injection or final art quality.')
(S/'metric-depth-review.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
