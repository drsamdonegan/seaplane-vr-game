"""Bounded stationary branch search on saved v4 forces, with the old datum as a null."""
from pathlib import Path
import argparse,ctypes,csv,hashlib,json
import numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation
ROOT=Path(__file__).absolute().parents[3]
SCOPE=ROOT/'gates/p3-panel-datum'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 parser=argparse.ArgumentParser();parser.add_argument('--attempt',type=int,choices=(2,3),required=True);args_cli=parser.parse_args()
 out=SCOPE/f'planing-balance-{args_cli.attempt}';out.mkdir(exist_ok=False)
 dll=SCOPE/'planing-probe-1/planing.dll';receipt=json.loads((dll.parent/'receipt.json').read_text(encoding='utf-8'));assert sha(dll)==receipt['dll_sha256']
 lib=ctypes.CDLL(str(dll));ptr=np.ctypeslib.ndpointer(dtype=np.float64,flags='C_CONTIGUOUS');lib.PlaningProbe.argtypes=[ptr,ptr];lib.PlaningProbe.restype=ctypes.c_int
 weight=1400*9.8;rows=[];prior={};clamped_evaluations=0
 # Retain completed attempt1 rows without re-evaluating those identical states.
 for raw in csv.DictReader((SCOPE/'planing-balance-1/branches.csv').open(encoding='utf-8')):
  row={k:(v if k=='model' else (v=='True' if k in ('converged','fuel_limited','overspeed') else float(v))) for k,v in raw.items()}
  row.update(clamped_panels=0,solver_clamped_evaluations=0,eligible=row['converged'],producer_attempt=1)
  prior[(row['model'],row['throttle'],row['speed_mps'],row['seed_pitch'])]=row
 def evaluate(z,pitch,speed,throttle,old):
  nonlocal clamped_evaluations
  q=Rotation.from_euler('Y',-pitch,degrees=True).as_quat();args=np.array([z,*q,speed,throttle,1,int(old)],float);r=np.zeros(17)
  assert lib.PlaningProbe(args,r)==0
  clamped_evaluations+=int(r[13]>0)
  return r
 with (out/'branches.csv').open('w',newline='',encoding='utf-8') as f:
  writer=None
  for old in (False,True):
   for throttle in (.25,.5,1):
    for speed in (0,5,10,15,20,25,30,35):
     for seed in (-8,5,12):
      key=('retired_panel_datum' if old else 'saved_v4',throttle,speed,seed)
      if key in prior:
       row=prior[key];rows.append(row)
       if writer is None:writer=csv.DictWriter(f,fieldnames=row);writer.writeheader()
       writer.writerow(row);f.flush();continue
      clamped_evaluations=0
      def residual(x):
       r=evaluate(*x,speed,throttle,old);return [(r[1]-weight)/weight,r[2]/weight]
      fit=least_squares(residual,[.25,seed],bounds=([-1,-25],[1.5,25]),diff_step=.001,xtol=1e-10,ftol=1e-10,gtol=1e-10,max_nfev=120)
      r=evaluate(*fit.x,speed,throttle,old);error=float(max(abs(r[1]-weight),abs(r[2])))
      row=dict(model='retired_panel_datum' if old else 'saved_v4',speed_mps=speed,throttle=throttle,elevator=1,seed_pitch=seed,converged=bool(error<.05),residual=error,heave_m=float(fit.x[0]),pitch_deg=float(fit.x[1]),forward_force_n=float(r[0]),buoyancy_n=float(r[4]),planing_n=float(r[5]),water_drag_n=float(r[6]),thrust_n=float(r[7]),rpm=float(r[8]),power_w=float(r[9]),aero_lift_n=float(r[10]),hydro_pitch_nm=float(r[11]),prop_pitch_nm=float(r[12]),fuel_limited=bool(r[14]),overspeed=bool(r[15]))
      row.update(clamped_panels=int(r[13]),solver_clamped_evaluations=clamped_evaluations,eligible=bool(error<.05 and r[13]==0),producer_attempt=args_cli.attempt)
      rows.append(row)
      if writer is None:writer=csv.DictWriter(f,fieldnames=row);writer.writeheader()
      writer.writerow(row);f.flush()
    print('completed '+('retired' if old else 'v4')+' throttle '+str(throttle),flush=True)
 result=dict(result='EVALUATED',scope='Steady-shaft straight water-run heave/pitch branches at prescribed speeds and full elevator. Search may traverse clamped states; only converged unclamped endpoints are eligible. Not roll/dynamic stability, acceleration timing or flight acceptance.',resumed_completed_rows=len(prior),prior_csv_sha256=sha(SCOPE/'planing-balance-1/branches.csv'),rows=rows,native_dll_sha256=sha(dll),script_sha256=sha(Path(__file__)),whole_game_acceptance=False)
 (out/'result.json').write_bytes((json.dumps(result,indent=2)+'\n').encode())
 print(json.dumps(dict(rows=len(rows),converged=sum(r['converged'] for r in rows)),indent=2))
 for r in rows:
  if r['model']=='saved_v4' and r['seed_pitch']==5:
   print('V%d T%.2f pitch%.2f F%.1f planing%.1f residual%.4f'%(r['speed_mps'],r['throttle'],r['pitch_deg'],r['forward_force_n'],r['planing_n'],r['residual']))
if __name__=='__main__':main()
