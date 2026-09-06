"""Compare native water-run equilibria with measured geometry hydrostatics substituted only."""
from pathlib import Path
import ctypes,csv,hashlib,importlib.util,json
import numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation
ROOT=Path(__file__).absolute().parents[3];SCOPE=ROOT/"gates/p3-hull-hydrostatics"
s=importlib.util.spec_from_file_location("_closed_mesh",Path(__file__).with_name("compare.py"));M=importlib.util.module_from_spec(s);s.loader.exec_module(M)
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
 out=SCOPE/"powered-balance-1";out.mkdir(exist_ok=False)
 dll=SCOPE/"powered-probe-1/powered-probe.dll";receipt=json.loads((dll.parent/"receipt.json").read_text(encoding="utf-8"));assert sha(dll)==receipt["dll_sha256"]
 lib=ctypes.CDLL(str(dll));ptr=np.ctypeslib.ndpointer(dtype=np.float64,flags="C_CONTIGUOUS");lib.PoweredProbe.argtypes=[ptr,ptr];lib.PoweredProbe.restype=ctypes.c_int
 base=ROOT/"docs/audits/2026-09-07-mass-flight/raw/gates/p3-mass-flight/blender-measure-1";measure=json.loads((base/"result.json").read_text(encoding="utf-8"));meshes=[]
 for name,r in measure["meshes"].items():
  p=base/(name+".json");assert sha(p)==r["sha256"];d=json.loads(p.read_text(encoding="utf-8"));meshes.append(np.array(d["vertices_body_m"])[np.array(d["triangles"])])
 def evaluate(z,pitch,speed,throttle,elevator,geometry):
  rot=Rotation.from_euler("Y",-pitch,degrees=True);q=rot.as_quat();args=np.array([z,*q,speed,throttle,elevator],float);r=np.empty(19)
  assert lib.PoweredProbe(args,r)==0 and r[15]==0
  if geometry:
   R=rot.as_matrix();com=R@M.COM+[0,0,z];B=0;BT=np.zeros(3)
   for tri in meshes:
    volume,first=M.clip_volume(tri@R.T+[0,0,z]);assert volume>=-1e-10
    if volume>1e-10:
     force=np.array([0,0,volume*9810]);B+=force[2];BT+=np.cross(first/volume-com,force)
   bt=R.T@BT;r[1]+=B-r[4];r[2]+=-bt[1]-r[5];r[3]+=-bt[0]-r[6];r[4]=B;r[5]=-bt[1];r[6]=-bt[0]
  return r
 rows=[]
 for geometry in (False,True):
  for throttle in (.25,.5,.75,1):
   guess=[.2,5] if geometry else [-.02,7]
   for speed in (0,5,10,15,20,25,30,35):
    def residual(x):
     r=evaluate(*x,speed,throttle,1,geometry);return [(r[1]-M.WEIGHT)/M.WEIGHT,r[2]/M.WEIGHT]
    fit=least_squares(residual,guess,bounds=([-1.0,-25],[1.5,25]),diff_step=.001,xtol=1e-10,ftol=1e-10,gtol=1e-10,max_nfev=100)
    r=evaluate(*fit.x,speed,throttle,1,geometry);error=max(abs(r[1]-M.WEIGHT),abs(r[2]));converged=bool(error<.05)
    if converged:guess=fit.x
    rows.append(dict(model="closed_mesh_buoyancy" if geometry else "native_float_corrected",speed_mps=speed,throttle=throttle,elevator=1,heave_m=float(fit.x[0]),pitch_deg=float(fit.x[1]),converged=converged,residual=float(error),forward_force_n=r[0],buoyancy_n=r[4],planing_n=r[7],water_drag_n=r[8],thrust_n=r[9],rpm=r[10],power_w=r[11],aero_lift_n=r[12],native_hydro_pitch_nm=r[13],prop_pitch_nm=r[14],buoyancy_pitch_nm=r[5],fuel_limited=bool(r[16]),overspeed=bool(r[17])))
 with (out/"equilibria.csv").open("w",newline="",encoding="utf-8") as f:
  w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
 result={"schema":"powered-water-balance-v1","scope":"Stationary straight water-run force evaluation at full elevator; heave/pitch equilibria only, not roll or dynamic acceptance","rows":rows,"whole_game_acceptance":False,"script_sha256":sha(__file__),"native_dll_sha256":sha(dll)}
 (out/"result.json").write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
 for r in rows:
  print('%s V%2d T%.2f pitch%7.3f z%7.3f forward%8.1f planing%7.0f error%.3f'%(r["model"],r["speed_mps"],r["throttle"],r["pitch_deg"],r["heave_m"],r["forward_force_n"],r["planing_n"],r["residual"]))
if __name__=="__main__":main()
