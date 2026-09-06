"""Compile production physics against fresh MCP v5 data, with a flat-normal diagnostic null."""
from pathlib import Path
import hashlib,json,re,subprocess
ROOT=Path(__file__).absolute().parents[3]
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def snake(n):return re.sub(r'([a-z0-9])([A-Z])',r'\1_\2',re.sub(r'([A-Z]+)([A-Z][a-z])',r'\1_\2',n)).lower()
def vector(v):return '{'+','.join(repr(float(x)) for x in v)+'}'
def main():
 out=ROOT/'gates/p3-keel-pressure/keel-probe-1';out.mkdir(exist_ok=False)
 evidence=ROOT/'gates/mcp/p3-keel-pressure-audit-1';receipt=read(evidence/'result.json');assert receipt['result']=='VERIFIED' and not receipt['mutation_started']
 asset=ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Fixtures/Journey/DA_JourneyFixtureAircraft.uasset'
 assert sha(asset)==receipt['data_after_sha256']
 d=read(evidence/'data-after.json');assert d['buoyancy_geometry_version']==1 and d['mass_properties']['enabled']
 public=ROOT/'unreal/SeaplaneVR/Source/SeaplaneVR/Public';private=ROOT/'unreal/SeaplaneVR/Source/SeaplaneVR/Private'
 text=(public/'Flight/SeaplaneAircraftDataAsset.h').read_text(encoding='utf-8');body=text[text.index('class SEAPLANEVR_API USeaplaneAircraftDataAsset'):]
 profile=ROOT/'docs/vr/hydrodynamics-v5.json';p=read(profile)
 assert p['version']==5 and [v['planing_normal_body'] for v in d['water_panels']]==p['water_panel_normals_body']
 lines=['#pragma once','#include <stdexcept>','#include "Flight/SeaplaneFlightKernel.h"',
  'inline constexpr SeaplaneFlightKernel::FVec3 LiveComBodyM='+vector(d['mass_properties']['center_of_mass_body_m'])+';',
  'inline SeaplaneFlightKernel::FTuningSnapshot MeasuredTuning(){SeaplaneFlightKernel::FTuningSnapshot D;']
 for name in re.findall(r'UPROPERTY\([^\n]+\) float (\w+)\s*=',body):lines.append('D.'+name+'=float('+repr(d[snake(name)])+');')
 for name in re.findall(r'UPROPERTY\([^\n]+\) (?:double|int32) (\w+)\s*=',text[:text.index('class SEAPLANEVR_API USeaplaneAircraftDataAsset')]):
  if name=='Version':continue
  value=d['powerplant_design'][snake(name)];lines.append('D.Powerplant.'+name+'='+(str(int(value))+'u' if name=='BladeCount' else repr(value))+';')
 lines+=['D.Powerplant.RatedRpm=D.PropRpmMax;D.Powerplant.DiameterM=D.PropDiameterM;']
 for n in ('HullHalfExtentM','PropellerStationM','AeroMomentReferenceM'):lines.append('D.'+n+'='+vector(d[snake(n)])+';')
 lines+=['D.PanelCount='+str(len(d['water_panels']))+';D.CurveCount='+str(len(d['planing_lift_curve']))+';']
 for i,v in enumerate(d['water_panels']):lines.append('D.Panels['+str(i)+']={'+vector(v['offset_m'])+','+','.join('float('+repr(v[k])+')' for k in ('volume_m3','height_m','area_m2'))+','+str(v['planing']).lower()+','+vector(v['planing_normal_body'])+'};')
 for i,v in enumerate(d['planing_lift_curve']):lines.append('D.Curve['+str(i)+']={float('+repr(v[0])+'),float('+repr(v[1])+')};')
 lines+=['auto& G=D.BuoyancyGeometry;G.Version=1;G.VertexCount='+str(len(d['buoyancy_vertices_m']))+';G.TriangleCount='+str(len(d['buoyancy_triangles']))+';']
 for i,v in enumerate(d['buoyancy_vertices_m']):lines.append('G.Vertices['+str(i)+']={'+','.join('float('+repr(x)+')' for x in v)+'};')
 for i,v in enumerate(d['buoyancy_triangles']):lines.append('G.Triangles['+str(i)+']={'+','.join(str(x) for x in v)+'};')
 lines+=['if(!SeaplaneFlightKernel::PrepareBuoyancyGeometry(G)||!SeaplaneFlightKernel::ValidateTuning(D))throw std::runtime_error("invalid saved tuning");return D;}']
 header=out/'planing_inputs.h';header.write_bytes(('\n'.join(lines)+'\n').encode())
 sources=[private/f'Flight/{n}.cpp' for n in ('SeaplaneFlightKernel','SeaplanePowerplant','SeaplaneBuoyancyGeometry')]+[Path(__file__).with_name('keel_probe.cpp')]
 vs=Path(subprocess.check_output(['C:/Program Files (x86)/Microsoft Visual Studio/Installer/vswhere.exe','-latest','-products','*','-property','installationPath']).decode().strip());quote=lambda p:'"'+str(p)+'"'
 cmd='@echo off\r\ncall '+quote(vs/'VC/Auxiliary/Build/vcvars64.bat')+' >nul\r\nif errorlevel 1 exit /b 1\r\ncl /nologo /std:c++17 /EHsc /O2 /W4 /LD /I'+quote(public)+' /I'+quote(out)+' '+' '.join(map(quote,sources))+' /Fe:'+quote(out/'planing.dll')+'\r\n'
 (out/'compile.cmd').write_bytes(cmd.encode())
 with (out/'build.log').open('wb') as f:run=subprocess.run(['cmd','/d','/c',str(out/'compile.cmd')],cwd=out,stdout=f,stderr=subprocess.STDOUT)
 result=dict(result='BUILT' if run.returncode==0 else 'FAIL',native_exit_code=run.returncode,inputs={p.relative_to(ROOT).as_posix():sha(p) for p in [*sources,Path(__file__),header,asset,profile,evidence/'result.json',evidence/'data-after.json',public/'Flight/SeaplaneFlightKernel.h',public/'Flight/SeaplanePowerplant.h']},whole_game_acceptance=False)
 if run.returncode==0:result['dll_sha256']=sha(out/'planing.dll')
 (out/'receipt.json').write_bytes((json.dumps(result,indent=2)+'\n').encode());print((out/'build.log').read_text(encoding='utf-8'));assert run.returncode==0
if __name__=='__main__':main()
