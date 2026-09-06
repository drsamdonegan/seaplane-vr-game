"""Build a bounded force probe against the saved float-corrected production design."""
from pathlib import Path
import hashlib,json,re,subprocess
ROOT=Path(__file__).absolute().parents[3]
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
 out=ROOT/"gates/p3-hull-hydrostatics/powered-probe-1";out.mkdir(exist_ok=False)
 prior=ROOT/"docs/audits/2026-09-07-mass-flight/raw/gates/p3-mass-flight/hydrostatic-probe-1/balance_inputs.h"
 data_path=ROOT/"docs/audits/2026-09-07-mass-flight/raw/gates/mcp/p3-float-volume-audit-1/data-after.json"
 baseline=ROOT/"docs/audits/2026-09-07-mass-flight/baseline.json"
 asset=ROOT/"unreal/SeaplaneVR/Content/SeaplaneVR/Fixtures/Journey/DA_JourneyFixtureAircraft.uasset"
 assert sha(asset)==json.loads(baseline.read_text(encoding="utf-8"))["content_after"]["SeaplaneVR/Fixtures/Journey/DA_JourneyFixtureAircraft.uasset"]
 data=json.loads(data_path.read_text(encoding="utf-8"));header=prior.read_text(encoding="utf-8")
 for i in (8,9):
  pattern=r"(D.Panels\["+str(i)+r"\]=\{\{[^}]+\},float\()[^)]*(\).*)"
  header,n=re.subn(pattern,lambda m:m[1]+repr(data["water_panels"][i]["volume_m3"])+m[2],header);assert n==1
 (out/"balance_inputs.h").write_text(header,encoding="utf-8")
 public=ROOT/"unreal/SeaplaneVR/Source/SeaplaneVR/Public";private=ROOT/"unreal/SeaplaneVR/Source/SeaplaneVR/Private"
 sources=[private/"Flight/SeaplaneFlightKernel.cpp",private/"Flight/SeaplanePowerplant.cpp",Path(__file__).with_name("powered_probe.cpp")]
 vs=Path(subprocess.check_output(["C:/Program Files (x86)/Microsoft Visual Studio/Installer/vswhere.exe","-latest","-products","*","-property","installationPath"]).decode().strip())
 quote=lambda p:'"'+str(p)+'"'
 cmd='@echo off\r\ncall '+quote(vs/"VC/Auxiliary/Build/vcvars64.bat")+' >nul\r\nif errorlevel 1 exit /b 1\r\ncl /nologo /std:c++17 /EHsc /O2 /W4 /LD /I'+quote(public)+' /I'+quote(out)+' '+' '.join(map(quote,sources))+' /Fe:'+quote(out/"powered-probe.dll")+'\r\n'
 (out/"compile.cmd").write_bytes(cmd.encode())
 bound={p.relative_to(ROOT).as_posix():sha(p) for p in [*sources,prior,data_path,asset,Path(__file__),out/"balance_inputs.h",public/"Flight/SeaplaneFlightKernel.h",public/"Flight/SeaplanePowerplant.h"]}
 with (out/"build.log").open("wb") as f:r=subprocess.run(["cmd","/d","/c",str(out/"compile.cmd")],cwd=out,stdout=f,stderr=subprocess.STDOUT)
 result={"result":"BUILT" if r.returncode==0 else "FAIL","native_exit_code":r.returncode,"inputs":bound,"whole_game_acceptance":False}
 if r.returncode==0:result["dll_sha256"]=sha(out/"powered-probe.dll")
 (out/"receipt.json").write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
 print((out/"build.log").read_text(encoding="utf-8"));assert r.returncode==0
if __name__=="__main__":main()
