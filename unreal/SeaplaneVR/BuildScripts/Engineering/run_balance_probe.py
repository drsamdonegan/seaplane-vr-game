"""Compile the actual production SI code with measured native design inputs."""
from pathlib import Path
import argparse
import hashlib
import json
import re
import subprocess

ROOT=Path(__file__).resolve().parents[4]


def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def snake(name):return re.sub(r'([a-z0-9])([A-Z])',r'\1_\2',re.sub(r'([A-Z]+)([A-Z][a-z])',r'\1_\2',name)).lower()
def vector(v):return '{'+','.join(repr(float(x)) for x in v)+'}'


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--observation',type=Path,required=True);ap.add_argument('--out',type=Path,required=True)
    args=ap.parse_args();args.observation=args.observation.resolve();args.out=args.out.resolve();args.out.mkdir(parents=True,exist_ok=False)
    r=json.loads(args.observation.read_text(encoding='utf-8-sig'))
    assert r['result']=='VERIFIED' and r['protected_unchanged'] and not r['mutation_started']
    for p,h in r['input_sha256'].items():assert sha(ROOT/p)==h,p
    d=r['design'];plant=r['powerplant'];live=r['live']
    assert live['mass_override_enabled'] and live['body_scale']==[1,1,1]
    assert d['pitch_torque_sign']==d['roll_torque_sign']==-1 and d['yaw_torque_sign']==1
    assert r['mass_properties']['enabled'] and r['mass_properties']['version']==1
    assert max(abs(a-b) for a,b in zip(live['com_body_m'],r['mass_properties']['center_of_mass_body_m']))<1e-5
    tensor=live['inertia_body_about_com_kg_m2']
    assert all(abs(tensor[i][j]-tensor[j][i])<1e-6 for i in range(3) for j in range(3))
    public=ROOT/'unreal/SeaplaneVR/Source/SeaplaneVR/Public'
    private=ROOT/'unreal/SeaplaneVR/Source/SeaplaneVR/Private'
    data=(public/'Flight/SeaplaneAircraftDataAsset.h').read_text()
    scalars=re.findall(r'UPROPERTY\([^\n]+\) float (\w+)\s*=',data)
    lines=['#pragma once','#include "Flight/SeaplaneFlightKernel.h"',
           'inline constexpr double LiveMassKg='+repr(live['mass_kg'])+';',
           'inline constexpr SeaplaneFlightKernel::FVec3 LiveComBodyM='+vector(live['com_body_m'])+';',
           'inline constexpr SeaplaneFlightKernel::FVec3 LiveBodyInertiaRows[3]={'+','.join(vector(v) for v in tensor)+'};',
           'inline SeaplaneFlightKernel::FTuningSnapshot MeasuredTuning(){SeaplaneFlightKernel::FTuningSnapshot D;']
    assigned=set()
    for name in scalars:
        key=snake(name)
        if key not in d:continue
        lines.append('D.'+name+'=static_cast<float>('+repr(d[key])+');');assigned.add(key)
    assert assigned=={k for k,v in d.items() if isinstance(v,(float,int))},set(d)-assigned
    for name in re.findall(r'UPROPERTY\([^\n]+\) (?:double|int32) (\w+)\s*=',data):
        key=snake(name)
        if name=='Version':continue
        assert key in plant,name
        lines.append('D.Powerplant.'+name+'='+(str(int(plant[key]))+'u' if name=='BladeCount' else repr(plant[key]))+';')
    lines+=['D.Powerplant.RatedRpm=D.PropRpmMax;D.Powerplant.DiameterM=D.PropDiameterM;',
        'D.HullHalfExtentM='+vector(d['hull_half_extent_m'])+';',
        'D.PropellerStationM='+vector(d['propeller_station_m'])+';',
        'D.AeroMomentReferenceM='+vector(d['aero_moment_reference_m'])+';',
        'D.PanelCount='+str(len(r['panels']))+';D.CurveCount='+str(len(r['planing_lift_curve']))+';']
    for i,p in enumerate(r['panels']):
        lines.append('D.Panels['+str(i)+']={'+vector(p['offset_m'])+','+','.join('float('+repr(p[k])+')' for k in ('volume_m3','height_m','area_m2'))+','+str(p['planing']).lower()+'};')
    for i,v in enumerate(r['planing_lift_curve']):lines.append('D.Curve['+str(i)+']={float('+repr(v[0])+'),float('+repr(v[1])+')};')
    lines.append('return D;}')
    header=args.out/'balance_inputs.h';header.write_bytes(('\n'.join(lines)+'\n').encode())
    sources=[private/'Flight/SeaplaneFlightKernel.cpp',private/'Flight/SeaplanePowerplant.cpp',Path(__file__).with_name('balance_probe.cpp')]
    vswhere=Path('C:/Program Files (x86)/Microsoft Visual Studio/Installer/vswhere.exe')
    vs=Path(subprocess.check_output([str(vswhere),'-latest','-products','*','-property','installationPath']).decode().strip())
    setup=vs/'VC/Auxiliary/Build/vcvars64.bat';assert setup.is_file()
    exe=args.out/'balance-probe.exe'
    quote=lambda p:'"'+str(p.resolve())+'"'
    command='@echo off\r\ncall '+quote(setup)+' >nul\r\nif errorlevel 1 exit /b 1\r\ncl /nologo /std:c++17 /EHsc /O2 /W4 /I'+quote(public)+' /I'+quote(args.out)+' '+' '.join(map(quote,sources))+' /Fe:'+quote(exe)+'\r\n'
    cmd=args.out/'compile.cmd';cmd.write_bytes(command.encode())
    bound={p.relative_to(ROOT).as_posix():sha(p) for p in sources+[Path(__file__),args.observation,header,public/'Flight/SeaplaneFlightKernel.h',public/'Flight/SeaplanePowerplant.h']}
    with (args.out/'build.log').open('wb') as log:build=subprocess.run(['cmd','/d','/c',str(cmd.resolve())],cwd=args.out,stdout=log,stderr=subprocess.STDOUT)
    assert build.returncode==0,'Native balance worksheet compile failed'
    with (args.out/'result.log').open('wb') as log:run=subprocess.run([str(exe.resolve()),str((args.out/'level-flight.csv').resolve())],cwd=args.out,stdout=log,stderr=subprocess.STDOUT)
    result={'schema':'balance-worksheet-build-v1','native_exit_code':run.returncode,'compiler_setup':str(setup),
            'inputs':bound,'exe_sha256':sha(exe),'whole_game_acceptance':False}
    result['inputs_unchanged']=all(sha(ROOT/p)==h for p,h in bound.items())
    (args.out/'receipt.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    assert run.returncode==0 and result['inputs_unchanged'],'Native balance worksheet failed'
    print((args.out/'result.log').read_text().strip())


if __name__=='__main__':main()
