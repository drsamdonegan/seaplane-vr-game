import importlib.util,json,time
from pathlib import Path
from scipy.optimize import least_squares
H=Path(__file__).parent
s=importlib.util.spec_from_file_location('stage',H/'staging-plan.py');S=importlib.util.module_from_spec(s);s.loader.exec_module(S)
history=[]
def residual(x):
    r=S.run(x[0],x[1],control_angle=x[2]);error=r['error_xy_m']+[(r['final_angle_deg']-S.target_angle)*.5]
    history.append(dict(parameters=list(x),result=r,error=error));print(json.dumps(dict(parameters=list(x),error=error)),flush=True)
    return error
opt=least_squares(residual,[40,20,-35],bounds=([5,12,-60],[80,35,-10]),diff_step=.015,xtol=1e-3,ftol=1e-3,max_nfev=18)
r=S.run(opt.x[0],opt.x[1],control_angle=opt.x[2],save=True)
result=dict(result='PREDICTED_STAGING_PATH_ONLY',chosen=r,search=history,optimizer=dict(success=bool(opt.success),message=opt.message,cost=float(opt.cost),nfev=int(opt.nfev)),
    start_local_m=S.start_local.tolist(),heading_offset_deg=S.start_heading-90,target_local_m=S.target.tolist(),target_angle_deg=S.target_angle,
    limits='Ordinary-input proposal, measured startup then independent moving model. Reaching this staging pose is not verified until native full-path sweep and actual input execution. Must recompute arrival from actual reached state.')
(H/'staging-plan.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({k:v for k,v in r.items() if k!='trajectory'},indent=2),flush=True)
