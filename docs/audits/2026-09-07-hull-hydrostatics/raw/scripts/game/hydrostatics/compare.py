"""Static hydrostatic diagnosis after the observed capsize; no gameplay integration."""
from pathlib import Path
import ctypes,csv,hashlib,json,math
import numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
ROOT=Path(__file__).absolute().parents[3]
SCOPE=ROOT/"gates/p3-mass-flight"
WEIGHT=1400*9.8 # actual native world gravity, not the panel coefficient 9.81
MASS=json.loads((ROOT/"docs/vr/aircraft-mass-v1.json").read_text(encoding="utf-8"))
COM=np.array(MASS["centre_of_mass_body_m"])
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def clip_volume(tri):
 below=tri[:,:,2]<=0;count=below.sum(axis=1);pieces=[tri[count==3]]
 for i in range(3):
  # Preserve each original triangle's cyclic winding.
  for n in (1,2):
   pick=(count==n)&(below[:,i] if n==1 else ~below[:,i])
   a,b,c=[tri[pick,j,:] for j in (i,(i+1)%3,(i+2)%3)]
   if not len(a):continue
   ab=a+(b-a)*(-a[:,2]/(b[:,2]-a[:,2]))[:,None]
   ac=a+(c-a)*(-a[:,2]/(c[:,2]-a[:,2]))[:,None]
   if n==1:pieces.append(np.stack((a,ab,ac),axis=1))
   else:pieces.extend((np.stack((ab,b,c),axis=1),np.stack((ab,c,ac),axis=1)))
 clipped=np.concatenate(pieces)
 vols=np.einsum("ij,ij->i",clipped[:,0],np.cross(clipped[:,1],clipped[:,2]))/6
 # Closing cap lies on z=0, hence its tetra volume and first moment are zero.
 return float(vols.sum()),(vols[:,None]*clipped.sum(axis=1)/4).sum(axis=0)
def basis(pitch,roll):return Rotation.from_euler("YX",[-pitch,-roll],degrees=True)

def main():
 out=SCOPE/"hydrostatic-comparison-1";out.mkdir(exist_ok=False)
 measurement=json.loads((SCOPE/"blender-measure-1/result.json").read_text(encoding="utf-8"))
 meshes={}
 for name,row in measurement["meshes"].items():
  path=Path(row["path"]);assert sha(path)==row["sha256"]
  data=json.loads(path.read_text(encoding="utf-8"));vertices=np.array(data["vertices_body_m"]);tri=vertices[np.array(data["triangles"])]
  meshes[name]=tri
  shifted=tri+np.array([0,0,-10]);vol,first=clip_volume(shifted)
  assert abs(vol-row["volume_m3"])<1e-9
  assert np.max(abs(first/vol-(np.array(row["volume_centroid_m"])+[0,0,-10])))<1e-9
 # Independent analytic unit-box cuts validate partial volume/centroid at three depths.
 v=np.array([[0,0,0],[1,0,0],[1,1,0],[0,1,0],[0,0,1],[1,0,1],[1,1,1],[0,1,1]],float)
 faces=np.array([[0,2,1],[0,3,2],[4,5,6],[4,6,7],[0,1,5],[0,5,4],[1,2,6],[1,6,5],[2,3,7],[2,7,6],[3,0,4],[3,4,7]])
 for depth in (.1,.5,.9):
  vol,first=clip_volume(v[faces]-[0,0,depth]);assert abs(vol-depth)<1e-12
  assert np.max(abs(first/vol-[.5,.5,-depth/2]))<1e-12
 dllpath=SCOPE/"hydrostatic-probe-1/hydrostatic-probe.dll"
 receipt=json.loads((dllpath.parent/"receipt.json").read_text(encoding="utf-8"));assert sha(dllpath)==receipt["dll_sha256"]
 lib=ctypes.CDLL(str(dllpath));ptr=np.ctypeslib.ndpointer(dtype=np.float64,flags="C_CONTIGUOUS")
 lib.Probe.argtypes=[ptr,ptr];lib.Probe.restype=ctypes.c_int
 def native(z,pitch,roll,mode):
  q=basis(pitch,roll).as_quat();args=np.array([z,*q,0 if mode=="native_zero_com_height" else 1,2 if mode=="native_double_float_volume" else 1],float);r=np.empty(7)
  assert lib.Probe(args,r)==0 and r[6]==0
  return r[:4]
 def geometry(z,pitch,roll,mode):
  rot=basis(pitch,roll);R=rot.as_matrix();c=R@COM+[0,0,z];force=np.zeros(3);torque=np.zeros(3);total=0
  for tri in meshes.values():
   volume,first=clip_volume(tri@R.T+[0,0,z]);assert volume>=-1e-10
   f=np.array([0,0,volume*1000*9.81]);force+=f;total+=volume
   if volume>1e-10:torque+=np.cross(first/volume-c,f)
  body=R.T@torque
  return np.array([force[2],-body[1],-body[0],total])
 rows=[]
 for mode in ("native_current","native_zero_com_height","native_double_float_volume","measured_closed_mesh"):
  evaluate=geometry if mode=="measured_closed_mesh" else native
  for roll in (0,-.5,-1,-2,-3,-5,-7.5,-10,-12.5,-15,-20,-25,-30,.5,1,2,3,5,7.5,10,12.5,15,20,25,30):
   def residual(x):
    r=evaluate(x[0],x[1],roll,mode);return [(r[0]-WEIGHT)/WEIGHT,r[1]/WEIGHT]
   fit=least_squares(residual,[-.05,7],bounds=([-1.5,-25],[1,25]),diff_step=.001,xtol=1e-11,ftol=1e-11,gtol=1e-11,max_nfev=150)
   r=evaluate(*fit.x,roll,mode);error=max(abs(r[0]-WEIGHT),abs(r[1]));assert error<.02,(mode,roll,fit.x,r,error)
   rows.append(dict(model=mode,roll_deg=roll,heave_m=float(fit.x[0]),pitch_deg=float(fit.x[1]),vertical_residual_n=float(r[0]-WEIGHT),pitch_residual_nm=float(r[1]),roll_moment_nm=float(r[2]),displaced_m3=float(r[3]),restoring=bool(r[2]*roll<0)))
 with (out/"righting.csv").open("w",newline="",encoding="utf-8") as f:
  w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
 fig,ax=plt.subplots(figsize=(11,6),layout="constrained")
 for mode in dict.fromkeys(r["model"] for r in rows):
  subset=sorted((r for r in rows if r["model"]==mode),key=lambda r:r["roll_deg"])
  ax.plot([r["roll_deg"] for r in subset],[r["roll_moment_nm"] for r in subset],label=mode,marker=".")
 ax.axhline(0,color="black",lw=.6);ax.axvline(0,color="black",lw=.6);ax.grid(alpha=.25);ax.legend()
 ax.set(xlabel="Roll (degrees)",ylabel="Hydrostatic roll moment (Nm)",title="Engine-off hydrostatics at solved heave/pitch — restoring moments oppose roll")
 fig.savefig(out/"righting.png",dpi=140)
 result={"schema":"hydrostatic-comparison-v1","result":"DIAGNOSED","whole_game_acceptance":False,"production_mutated":False,"weight_n":WEIGHT,"models":{},"analytic_box_controls":3,"full_mesh_controls":3,"max_equilibrium_residual":max(max(abs(r["vertical_residual_n"]),abs(r["pitch_residual_nm"])) for r in rows),"script_sha256":sha(__file__),"native_dll_sha256":sha(dllpath),"mesh_measurement_sha256":sha(SCOPE/"blender-measure-1/result.json")}
 for mode in dict.fromkeys(r["model"] for r in rows):result["models"][mode]=[r for r in rows if r["model"]==mode and r["roll_deg"] in (0,-.5,-5,-10,-15,-20,-30)]
 (out/"result.json").write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
 print(json.dumps(result,indent=2))
if __name__=="__main__":main()
