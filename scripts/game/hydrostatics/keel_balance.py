"""Bounded v5 stationary force study; historical v4 DLL is an independent compatibility control."""
from pathlib import Path
import argparse,ctypes,csv,hashlib,json
import numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation
ROOT=Path(__file__).absolute().parents[3]
SCOPE=ROOT/'gates/p3-keel-pressure'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def native(path):
 receipt=read(path.parent/'receipt.json');assert sha(path)==receipt['dll_sha256']
 lib=ctypes.CDLL(str(path));ptr=np.ctypeslib.ndpointer(dtype=np.float64,flags='C_CONTIGUOUS')
 lib.PlaningProbe.argtypes=[ptr,ptr];lib.PlaningProbe.restype=ctypes.c_int
 return lib
def main():
 parser=argparse.ArgumentParser();parser.add_argument('--attempt',type=int,choices=(1,2,3),required=True);cli=parser.parse_args()
 out=SCOPE/f'keel-balance-{cli.attempt}';out.mkdir(exist_ok=False)
 dll=SCOPE/'keel-probe-1/planing.dll';old_dll=ROOT/'gates/p3-panel-datum/planing-probe-1/planing.dll'
 lib=native(dll);old_lib=native(old_dll);old_report=ROOT/'gates/p3-panel-datum/planing-balance-2/result.json'
 rows=[];controls=[];clamped_evaluations=0;weight=1400*9.8
 def evaluate(z,pitch,speed,throttle,flat=False,legacy=False):
  nonlocal clamped_evaluations
  q=Rotation.from_euler('Y',-pitch,degrees=True).as_quat()
  a=np.array([z,*q,speed,throttle,1,0 if legacy else int(flat)],float);r=np.zeros(17)
  assert (old_lib if legacy else lib).PlaningProbe(a,r)==0
  assert np.isfinite(r).all();clamped_evaluations+=int(r[13]>0);return r
 # Same positions, heave, pitch, velocity, full elevator and shaft solve; only flat-normal null.
 for row in read(old_report)['rows']:
  if row['model']!='saved_v4' or row['throttle']!=1:continue
  args=(row['heave_m'],row['pitch_deg'],row['speed_mps'],row['throttle'])
  old=evaluate(*args,legacy=True);null=evaluate(*args,flat=True);changed=evaluate(*args)
  delta=float(np.max(np.abs(old-null)));assert delta<1e-8,'Default-normal compatibility failed'
  controls.append(dict(speed_mps=args[2],seed_pitch=row['seed_pitch'],prior_converged=row['converged'],max_null_delta=delta,old_force=old.tolist(),new_force=changed.tolist()))
 assert len(controls)==24
 (out/'compatibility.json').write_bytes((json.dumps(controls,indent=2)+'\n').encode())
 with (out/'branches.csv').open('w',newline='',encoding='utf-8') as f:
  writer=None
  for speed in (0,5,10,15,20,25,30,35):
   for seed in (-8,5,12):
    clamped_evaluations=0
    def residual(x):
     r=evaluate(*x,speed,1);return [(r[1]-weight)/weight,r[2]/weight]
    fit=least_squares(residual,[.25,seed],bounds=([-1,-25],[1.5,25]),diff_step=.001,xtol=1e-10,ftol=1e-10,gtol=1e-10,max_nfev=120)
    r=evaluate(*fit.x,speed,1);error=float(max(abs(r[1]-weight),abs(r[2])))
    row=dict(model='saved_v5',speed_mps=speed,throttle=1,elevator=1,seed_pitch=seed,converged=bool(error<.05),residual=error,heave_m=float(fit.x[0]),pitch_deg=float(fit.x[1]),forward_force_n=float(r[0]),buoyancy_n=float(r[4]),planing_n=float(r[5]),water_drag_n=float(r[6]),thrust_n=float(r[7]),rpm=float(r[8]),power_w=float(r[9]),aero_lift_n=float(r[10]),hydro_pitch_nm=float(r[11]),prop_pitch_nm=float(r[12]),clamped_panels=int(r[13]),solver_clamped_evaluations=clamped_evaluations,eligible=bool(error<.05 and r[13]==0))
    rows.append(row)
    if writer is None:writer=csv.DictWriter(f,fieldnames=row);writer.writeheader()
    writer.writerow(row);f.flush()
   print('completed speed '+str(speed),flush=True)
 result=dict(result='EVALUATED',scope='Full-power/full-elevator steady-shaft heave and pitch branches at prescribed speed. Search may cross clamped states. Only converged unclamped endpoints are eligible; no dynamic/roll stability, acceleration, takeoff or game acceptance.',rows=rows,compatibility_states=len(controls),max_flat_null_difference=max(c['max_null_delta'] for c in controls),inputs={p.relative_to(ROOT).as_posix():sha(p) for p in (dll,old_dll,old_report,Path(__file__))},whole_game_acceptance=False)
 (out/'result.json').write_bytes((json.dumps(result,indent=2)+'\n').encode())
 print(json.dumps(dict(rows=len(rows),eligible=sum(r['eligible'] for r in rows),max_null_delta=result['max_flat_null_difference'])))
 for r in rows:
  if r['seed_pitch']==-8:print('V%d pitch%.3f Fx%.1f planing%.1f residual%.4f eligible%s'%(r['speed_mps'],r['pitch_deg'],r['forward_force_n'],r['planing_n'],r['residual'],r['eligible']))
if __name__=='__main__':main()
