"""Compile force diagnostics from an actual native DataAsset readback."""
from pathlib import Path
import json,re,subprocess,hashlib
ROOT=Path(__file__).resolve().parents[2]
def snake(n):return re.sub(r'([a-z0-9])([A-Z])',r'\1_\2',re.sub(r'([A-Z]+)([A-Z][a-z])',r'\1_\2',n)).lower()
def vector(v):return '{'+','.join(repr(float(x)) for x in v)+'}'
def main():
    out=ROOT/'logs/aircraft-reference-v1/force-probe';out.mkdir(exist_ok=True)
    d=json.loads((ROOT/'gates/mcp/reference-data-1/data-after.json').read_text())
    public=ROOT/'unreal/SeaplaneVR/Source/SeaplaneVR/Public';private=public.parent/'Private';text=(public/'Flight/SeaplaneAircraftDataAsset.h').read_text();body=text[text.index('class SEAPLANEVR_API USeaplaneAircraftDataAsset'):]
    lines=['#pragma once','#include <stdexcept>','#include "Flight/SeaplaneFlightKernel.h"','inline SeaplaneFlightKernel::FTuningSnapshot MeasuredTuning(){SeaplaneFlightKernel::FTuningSnapshot D;']
    for name in re.findall(r'UPROPERTY\([^\n]+\) float (\w+)\s*=',body):lines.append('D.'+name+'=float('+repr(d[snake(name)])+');')
    for name in re.findall(r'UPROPERTY\([^\n]+\) (?:double|int32) (\w+)\s*=',text[:text.index('class SEAPLANEVR_API USeaplaneAircraftDataAsset')]):
        if name=='Version':continue
        v=d['powerplant_design'][snake(name)];lines.append('D.Powerplant.'+name+'='+(str(int(v))+'u' if name=='BladeCount' else repr(v))+';')
    lines+=['D.Powerplant.RatedRpm=D.PropRpmMax;D.Powerplant.DiameterM=D.PropDiameterM;']
    for name in ['HullHalfExtentM','PropellerStationM','AeroMomentReferenceM']:lines.append('D.'+name+'='+vector(d[snake(name)])+';')
    lines+=['D.PanelCount='+str(len(d['water_panels']))+';D.CurveCount='+str(len(d['planing_lift_curve']))+';']
    for i,v in enumerate(d['water_panels']):lines.append('D.Panels['+str(i)+']={'+vector(v['offset_m'])+','+','.join('float('+repr(v[k])+')' for k in ['volume_m3','height_m','area_m2'])+','+str(v['planing']).lower()+','+vector(v['planing_normal_body'])+'};')
    for i,v in enumerate(d['planing_lift_curve']):lines.append('D.Curve['+str(i)+']={float('+repr(v[0])+'),float('+repr(v[1])+')};')
    lines+=['auto& G=D.BuoyancyGeometry;G.Version=1;G.VertexCount='+str(len(d['buoyancy_vertices_m']))+';G.TriangleCount='+str(len(d['buoyancy_triangles']))+';']
    for i,v in enumerate(d['buoyancy_vertices_m']):lines.append('G.Vertices['+str(i)+']={'+','.join('float('+repr(x)+')' for x in v)+'};')
    for i,v in enumerate(d['buoyancy_triangles']):lines.append('G.Triangles['+str(i)+']={'+','.join(str(x) for x in v)+'};')
    lines+=['if(!SeaplaneFlightKernel::PrepareBuoyancyGeometry(G)||!SeaplaneFlightKernel::ValidateTuning(D))throw std::runtime_error("invalid tuning");return D;}'];(out/'reference_inputs.h').write_text('\n'.join(lines)+'\n')
    sources=[private/f'Flight/{n}.cpp' for n in ['SeaplaneFlightKernel','SeaplanePowerplant','SeaplaneBuoyancyGeometry']]+[Path(__file__).with_name('reference_force_probe.cpp')]
    vs=Path(subprocess.check_output(['C:/Program Files (x86)/Microsoft Visual Studio/Installer/vswhere.exe','-latest','-products','*','-property','installationPath']).decode().strip());q=lambda p:'"'+str(p)+'"'
    cmd='@echo off\r\ncall '+q(vs/'VC/Auxiliary/Build/vcvars64.bat')+' >nul\r\nif errorlevel 1 exit /b 1\r\ncl /nologo /std:c++17 /EHsc /O2 /W4 /LD /I'+q(public)+' /I'+q(out)+' '+' '.join(map(q,sources))+' /Fe:'+q(out/'reference.dll')+'\r\n';(out/'compile.cmd').write_bytes(cmd.encode())
    with (out/'build.log').open('wb') as f:r=subprocess.run(['cmd','/d','/c',str(out/'compile.cmd')],cwd=out,stdout=f,stderr=subprocess.STDOUT)
    print((out/'build.log').read_text());assert r.returncode==0
if __name__=='__main__':main()
