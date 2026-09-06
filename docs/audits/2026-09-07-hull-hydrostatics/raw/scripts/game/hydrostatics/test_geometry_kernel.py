"""Compile the production geometry kernel and compare it with independent triangle clipping."""
from pathlib import Path
import ctypes, hashlib, importlib.util, json, subprocess, time
import numpy as np
ROOT=Path(__file__).absolute().parents[3]
SCOPE=ROOT/'gates/p3-hull-hydrostatics'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 out=SCOPE/'geometry-kernel-1';out.mkdir(exist_ok=False)
 public=ROOT/'unreal/SeaplaneVR/Source/SeaplaneVR/Public';private=ROOT/'unreal/SeaplaneVR/Source/SeaplaneVR/Private'
 sources=[private/f'Flight/{n}.cpp' for n in ('SeaplaneFlightKernel','SeaplanePowerplant','SeaplaneBuoyancyGeometry')]+[Path(__file__).with_name('geometry_probe.cpp')]
 vs=Path(subprocess.check_output(['C:/Program Files (x86)/Microsoft Visual Studio/Installer/vswhere.exe','-latest','-products','*','-property','installationPath']).decode().strip())
 quote=lambda p:'"'+str(p)+'"'
 command='@echo off\r\ncall '+quote(vs/'VC/Auxiliary/Build/vcvars64.bat')+' >nul\r\nif errorlevel 1 exit /b 1\r\ncl /nologo /std:c++17 /EHsc /O2 /W4 /LD /I'+quote(public)+' '+' '.join(map(quote,sources))+' /Fe:'+quote(out/'geometry.dll')+'\r\n'
 (out/'compile.cmd').write_bytes(command.encode())
 with (out/'build.log').open('wb') as f:result=subprocess.run(['cmd','/d','/c',str(out/'compile.cmd')],cwd=out,stdout=f,stderr=subprocess.STDOUT)
 assert result.returncode==0,(out/'build.log').read_text(encoding='utf-8')
 source=SCOPE/'geometry-derive-2/geometry.json';data=json.loads(source.read_text(encoding='utf-8'))
 v=np.array(data['vertices_body_m'],dtype=np.float32);t=np.array(data['triangles'],dtype=np.uint16)
 lib=ctypes.CDLL(str(out/'geometry.dll'));ptr=lambda typ:np.ctypeslib.ndpointer(dtype=typ,flags='C_CONTIGUOUS')
 lib.SetGeometry.argtypes=[ptr(np.float32),ctypes.c_int,ptr(np.uint16),ctypes.c_int];lib.SetGeometry.restype=ctypes.c_int
 lib.GeometryProbe.argtypes=[ptr(np.float64),ptr(np.float64)];lib.GeometryProbe.restype=ctypes.c_int
 assert lib.SetGeometry(v,len(v),t,len(t))==0
 spec=importlib.util.spec_from_file_location('_independent',Path(__file__).with_name('compare.py'));M=importlib.util.module_from_spec(spec);spec.loader.exec_module(M)
 tri=v.astype(float)[t];rows=[]
 for pitch in (-20,-10,0,5,10,20,90,180):
  for roll in (-30,-10,0,10,30,90):
   rot=M.basis(pitch,roll)
   for z in (-2,-.5,0,.2,.4,.6,1,5):
    args=np.array([z,*rot.as_quat(),0],float);r=np.zeros(4)
    assert lib.GeometryProbe(args,r)==0
    volume,first=M.clip_volume(tri@rot.as_matrix().T+[0,0,z])
    cb=first/volume-[0,0,z] if volume>1e-10 else np.zeros(3)
    error=max(abs(r[0]-volume),max(abs(r[1:]-cb)))
    assert error<1e-8,(pitch,roll,z,error,r,volume,cb)
    rows.append(dict(pitch=pitch,roll=roll,z=z,volume_m3=float(r[0]),center_body_relative_world_m=r[1:].tolist(),error=float(error)))
 # The same invocation verifies validation failure at each trust boundary.
 bad=t.copy();bad[0,0]=65535;assert lib.SetGeometry(v,len(v),bad,len(bad))!=0
 bad=t.copy();bad[0]=bad[0,[0,2,1]];assert lib.SetGeometry(v,len(v),bad,len(bad))!=0
 assert lib.SetGeometry(v,len(v),t[:-1].copy(),len(t)-1)!=0
 assert lib.SetGeometry(v,len(v),t,len(t))==0
 args=np.array([.2,*M.basis(5,10).as_quat(),0],float);r=np.zeros(4)
 timings=[]
 for _ in range(5):
  start=time.perf_counter()
  for i in range(2000):assert lib.GeometryProbe(args,r)==0
  timings.append((time.perf_counter()-start)/2000*1e6)
 result=dict(result='PASS',native_build_exit_code=0,samples=len(rows),max_error=max(r['error'] for r in rows),negative_controls=3,callback_with_ctypes_mean_us=timings,rows=rows,inputs={p.relative_to(ROOT).as_posix():sha(p) for p in [*sources,source,public/'Flight/SeaplaneFlightKernel.h',public/'Flight/SeaplanePowerplant.h',Path(__file__),Path(__file__).with_name('compare.py')]},dll_sha256=sha(out/'geometry.dll'),whole_game_acceptance=False)
 (out/'result.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8');print(json.dumps({k:v for k,v in result.items() if k not in ('rows','inputs')},indent=2))
if __name__=='__main__':main()
