"""Focused standalone clock/packet controls and source-bound facade audit; no engine."""
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile

OUT=Path(__file__).resolve().parent;ROOT=OUT.parents[2]
SRC=ROOT/'unreal/SeaplaneVR/Source/SeaplaneVR';PUBLIC=SRC/'Public'
GEN=ROOT/'scripts/water/generate_wave_material_contract.py'
MANIFEST=ROOT/'scripts/water/wave_mpc_v1.generated.json'
GPU=ROOT/'unreal/SeaplaneVR/Shaders/Private/WaveMPCV1.generated.ush'
HEADER=PUBLIC/'Water/WaveMPCV1.generated.h'
VCVARS=Path('C:/Program Files (x86)/Microsoft Visual Studio/2022/BuildTools/VC/Auxiliary/Build/vcvars64.bat')
CL=VCVARS.parents[2]/'Tools/MSVC/14.44.35207/bin/Hostx64/x64/cl.exe'
DXC=Path('C:/Program Files (x86)/Windows Kits/10/bin/10.0.26100.0/x64/dxc.exe')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def run(cmd,**kw):
    p=subprocess.run(cmd,capture_output=True,text=True,**kw)
    if p.returncode:raise RuntimeError(p.stdout+p.stderr)
    return p.stdout
def main():
    before=[(p.read_bytes(),p.stat().st_mtime_ns) for p in (MANIFEST,GPU,HEADER)]
    run(['python',str(GEN),'--check']);run(['python',str(GEN)])
    assert before==[(p.read_bytes(),p.stat().st_mtime_ns) for p in (MANIFEST,GPU,HEADER)]
    manifest=json.loads(MANIFEST.read_text());names=[v['name'] for v in manifest['vectors']]
    assert len(names)==len(set(names))==34 and manifest['scalars']==[dict(name='WaveV1_Ready',default=0.0)]
    subsystem=(SRC/'Private/Water/WaterSurfaceSubsystem.cpp').read_text()
    facade=(SRC/'Private/Water/WaterWaveFacade.cpp').read_text()
    provider=(SRC/'Private/Water/GeneratedWaterProvider.cpp').read_text()
    assert 'ProviderObject = NewObject<UFlatWaterProvider>' in subsystem
    assert 'FParse::Param(FCommandLine::Get(),TEXT("SeaplaneWaveV1"))' in subsystem
    assert 'PreparedWaveProvider->SampleSurface(XYcm,WaveClock.CompletedSimulationTimeSeconds)' in subsystem
    assert 'GetTimeSeconds' not in facade+provider
    assert 'Snapshot.Evaluate(XYcm.X/100.0,XYcm.Y/100.0,SimulationTimeSeconds,Sample)' in provider
    assert 'Sample.HeightM*100.0' in provider and 'Sample.VelocityZ)*100.0' in provider
    assert 'IsInGameThread()' in provider and 'Out=Snapshot' in provider
    assert 'r.DeferUpdateRenderStates' in facade and 'Defer->GetInt()!=1' in facade
    assert 'GetParameterNames(Scalars,false)' in facade and 'GetVectorParameterValue(Name,Observed)' in facade
    assert facade.index('WaveClock=CandidateClock; ProviderObject=PreparedWaveProvider.Get();')>facade.index('if (!PublishPacket(Instance,Packet))')
    assert 'if (!IsInGameThread() || !bRetirementFenceObserved)' in facade
    assert 'MPC_Water' not in facade
    module=(SRC/'Private/SeaplaneVR.cpp').read_text();assert 'AddShaderSourceDirectoryMapping' in module and 'ResetAllShaderSourceDirectoryMappings' not in module
    with tempfile.TemporaryDirectory(prefix='seaplane-facade-host-') as d:
        tmp=Path(d);exe=tmp/'facade.exe';batch=tmp/'build.cmd'
        batch.write_text('@echo off\ncall "'+str(VCVARS)+'" >nul\nif errorlevel 1 exit /b 1\n'+
            f'cl /nologo /std:c++17 /EHsc /W4 /WX /O2 /fp:precise /I"{PUBLIC}" /Fe:"{exe}" /Fo"{tmp}/" "{OUT/"facade_host.cpp"}"\n')
        run(['cmd.exe','/d','/c',str(batch)],cwd=tmp);lines=run([str(exe)]).splitlines();checks=int(lines.pop(0).split()[1]);assert len(lines)==34
        vectors=[[float(x) for x in row.split()] for row in lines]
        declarations='\n'.join('float4 '+name+'=float4('+','.join(f'{v:.9g}' for v in value)+');' for name,value in zip(names,vectors))
        declarations+='\nfloat2 LocalXYM=float2(1,2);float WaveV1_Ready=1;float3 WaveNormal,WaveVelocityMps;float WaveValid;\n'
        custom=manifest['custom_node']['code'].replace('return O.HeightM;','return float4(O.HeightM,WaveNormal.xy,WaveValid);')
        shader=tmp/'packet.hlsl';shader.write_text('#include "WaveMPCV1.generated.ush"\nRWStructuredBuffer<float4> Output:register(u0);\nfloat4 EvaluatePacket(){\n'+declarations+custom+'}\n[numthreads(1,1,1)]void main(uint3 Id:SV_DispatchThreadID){Output[0]=EvaluatePacket();}\n')
        dxil=tmp/'packet.dxil';run([str(DXC),'-T','cs_6_0','-E','main','-WX','-I',str(GPU.parent),'-Fo',str(dxil),str(shader)])
        exe_hash=sha(exe);dxil_hash=sha(dxil)
    paths=[GEN,MANIFEST,HEADER,GPU,PUBLIC/'Water/SeaplaneWaterClock.h',PUBLIC/'Water/GeneratedWaterProvider.h',
        SRC/'Private/Water/GeneratedWaterProvider.cpp',PUBLIC/'Water/WaterSurfaceSubsystem.h',SRC/'Private/Water/WaterSurfaceSubsystem.cpp',
        SRC/'Private/Water/WaterWaveFacade.cpp',SRC/'Private/SeaplaneVR.cpp',SRC/'SeaplaneVR.Build.cs',Path(__file__),OUT/'facade_host.cpp']
    result=dict(schema_version=1,status='HOST_FACADE_SOURCE_PASS',acceptance_eligible=False,unreal_built=False,runtime_activated=False,
        pure_clock_packet_controls=checks,mpc_vector_count=34,mpc_scalar_count=1,standalone_hlsl_packet_compile=True,
        schema_sha256=manifest['schema_sha256'],equation_sha256=manifest['equation_sha256'],regeneration_no_diff_and_mtime=True,
        packet_vectors=vectors,compilers=[dict(path=str(CL),sha256=sha(CL),output_sha256=exe_hash),dict(path=str(DXC),sha256=sha(DXC),output_sha256=dxil_hash)],
        limitations=['GT UObject facade/module code is source checked, not compiled in Unreal or exercised.',
            'Actual scene-completion and retirement fences remain bridge/caller responsibilities; the facade requires explicit evidence flags and rejects missing ones.',
            'Material upload readback is GT value evidence only; render fence/GPU geometry parity is not established.',
            'No caller activates Prepare/Publish yet; no generated-water branch was added to the frozen flight kernel.'],
        source_bindings=[dict(path=p.relative_to(ROOT).as_posix(),sha256=sha(p)) for p in paths])
    (OUT/'results.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8',newline='\n')
    print(json.dumps({k:v for k,v in result.items() if k not in ('packet_vectors','compilers','limitations','source_bindings')},indent=2))
if __name__=='__main__':main()
