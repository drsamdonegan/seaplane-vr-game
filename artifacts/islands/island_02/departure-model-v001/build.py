"""Build a separate diagnostic DLL; never replace the Unreal runtime."""
from pathlib import Path
import hashlib,json,re,subprocess
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=R/'artifacts/islands/island_02/departure-model-v001'
out=H/'build';out.mkdir(exist_ok=True)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def vector(v):return '{'+','.join(repr(float(x)) for x in v)+'}'
def snake(n):return re.sub(r'([a-z0-9])([A-Z])',r'\1_\2',re.sub(r'([A-Z]+)([A-Z][a-z])',r'\1_\2',n)).lower()
d=json.loads((H/'aircraft-data.json').read_text());provenance=json.loads((H/'data-provenance.json').read_text())
asset=R/'unreal/SeaplaneVR/Content'/provenance['asset'];assert sha(asset)==provenance['asset_sha256']
public=R/'unreal/SeaplaneVR/Source/SeaplaneVR/Public';private=public.parent/'Private'
text=(public/'Flight/SeaplaneAircraftDataAsset.h').read_text();body=text[text.index('class SEAPLANEVR_API USeaplaneAircraftDataAsset'):]
m=d['mass_properties']
lines=['#pragma once','#include <stdexcept>','#include "Flight/SeaplaneFlightKernel.h"',
 'inline constexpr SeaplaneFlightKernel::FVec3 Com='+vector(m['center_of_mass_body_m'])+';',
 'inline constexpr SeaplaneFlightKernel::FVec3 Inertia='+vector(m['principal_inertia_kgm2'])+';',
 'inline constexpr SeaplaneFlightKernel::FQuat PrincipalAxes='+vector(m['principal_axes_body'])+';',
 'inline SeaplaneFlightKernel::FTuningSnapshot MeasuredTuning(){SeaplaneFlightKernel::FTuningSnapshot D;']
for name in re.findall(r'UPROPERTY\([^\n]+\) float (\w+)\s*=',body):lines.append('D.'+name+'=float('+repr(d[snake(name)])+');')
for name in re.findall(r'UPROPERTY\([^\n]+\) (?:double|int32) (\w+)\s*=',text[:text.index('class SEAPLANEVR_API USeaplaneAircraftDataAsset')]):
 if name!='Version':
  v=d['powerplant_design'][snake(name)]
  if name=='BladeCount':assert v==int(v)
  lines.append('D.Powerplant.'+name+'='+(str(int(v))+'u' if name=='BladeCount' else str(v))+';')
lines+=['D.Powerplant.RatedRpm=D.PropRpmMax;D.Powerplant.DiameterM=D.PropDiameterM;']
for n in ('HullHalfExtentM','PropellerStationM','AeroMomentReferenceM'):lines.append('D.'+n+'='+vector(d[snake(n)])+';')
lines+=['D.PanelCount='+str(len(d['water_panels']))+';D.CurveCount='+str(len(d['planing_lift_curve']))+';']
for i,v in enumerate(d['water_panels']):lines.append('D.Panels['+str(i)+']={'+vector(v['offset_m'])+','+','.join('float('+repr(v[k])+')' for k in ('volume_m3','height_m','area_m2'))+','+str(v['planing']).lower()+','+vector(v['planing_normal_body'])+'};')
for i,v in enumerate(d['planing_lift_curve']):lines.append('D.Curve['+str(i)+']={float('+repr(v[0])+'),float('+repr(v[1])+')};')
lines+=['auto& G=D.BuoyancyGeometry;G.Version=1;G.VertexCount='+str(len(d['buoyancy_vertices_m']))+';G.TriangleCount='+str(len(d['buoyancy_triangles']))+';']
for i,v in enumerate(d['buoyancy_vertices_m']):lines.append('G.Vertices['+str(i)+']={'+','.join('float('+repr(x)+')' for x in v)+'};')
for i,v in enumerate(d['buoyancy_triangles']):lines.append('G.Triangles['+str(i)+']={'+','.join(str(x) for x in v)+'};')
lines+=['if(!SeaplaneFlightKernel::PrepareBuoyancyGeometry(G)||!SeaplaneFlightKernel::ValidateTuning(D))throw std::runtime_error("invalid saved tuning");return D;}']
header=out/'inputs.h';header.write_bytes(('\n'.join(lines)+'\n').encode())
sources=[private/f'Flight/{n}.cpp' for n in ('SeaplaneFlightKernel','SeaplanePowerplant','SeaplaneBuoyancyGeometry')]+[H/'portable_probe.cpp']
vs=Path(subprocess.check_output(['C:/Program Files (x86)/Microsoft Visual Studio/Installer/vswhere.exe','-latest','-products','*','-property','installationPath'],text=True).strip());q=lambda p:'"'+str(p)+'"'
cmd='@echo off\r\ncall '+q(vs/'VC/Auxiliary/Build/vcvars64.bat')+' >nul\r\nif errorlevel 1 exit /b 1\r\ncl /nologo /std:c++17 /EHsc /O2 /W4 /LD /I'+q(public)+' /I'+q(out)+' '+' '.join(map(q,sources))+' /Fe:'+q(out/'predict.dll')+'\r\n'
(out/'compile.cmd').write_bytes(cmd.encode())
with (out/'build.log').open('wb') as f:run=subprocess.run(['cmd','/d','/c',str(out/'compile.cmd')],cwd=out,stdout=f,stderr=subprocess.STDOUT)
report=dict(result='BUILT' if run.returncode==0 else 'FAIL',exit_code=run.returncode,inputs={str(p.relative_to(R)):sha(p) for p in [*sources,header,asset,H/'aircraft-data.json',Path(__file__),public/'Flight/SeaplaneFlightKernel.h',public/'Flight/SeaplanePowerplant.h']},scope='Offline force-kernel diagnostic DLL with independent integration, not runtime changes or game acceptance.')
if run.returncode==0:report['dll_sha256']=sha(out/'predict.dll')
(out/'receipt.json').write_text(json.dumps(report,indent=2)+'\n')
print((out/'build.log').read_text());assert run.returncode==0
