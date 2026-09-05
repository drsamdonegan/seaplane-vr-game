"""Standalone CPU/DXC compilation and source-bound water math checks, never a gate."""
import copy
import hashlib
import importlib.util
import itertools
import json
import math
from pathlib import Path
import subprocess
import tempfile
import numpy as np

OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[2]
GEN=ROOT/'scripts/water/generate_wave_eval.py'
spec=importlib.util.spec_from_file_location('generator',GEN);g=importlib.util.module_from_spec(spec);spec.loader.exec_module(g)
CONFIG=ROOT/'scripts/water/waves.json';SCHEMA=ROOT/'scripts/water/wave_schema.json'
CPU=ROOT/g.CPU;GPU=ROOT/g.GPU
REBASE=ROOT/'unreal/SeaplaneVR/Source/SeaplaneVR/Public/Water/WaveRenderSnapshot.h'
PUBLIC=CPU.parents[1]
VCVARS=Path('C:/Program Files (x86)/Microsoft Visual Studio/2022/BuildTools/VC/Auxiliary/Build/vcvars64.bat')
CL=VCVARS.parents[2]/'Tools/MSVC/14.44.35207/bin/Hostx64/x64/cl.exe'
DXC=Path('C:/Program Files (x86)/Windows Kits/10/bin/10.0.26100.0/x64/dxc.exe')

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def run(cmd,**kwargs):
    p=subprocess.run(cmd,capture_output=True,text=True,**kwargs)
    if p.returncode:raise RuntimeError(p.stdout+p.stderr)
    return p.stdout

def smooth(x):
    x=float(np.clip(x,0,1));return x**3*(10-15*x+6*x*x)

def height(x,y,t,c):
    e=c['exposure'];cx,cy=e['lagoon_center_m']
    radial=smooth((math.hypot(x-cx,y-cy)-e['lagoon_inner_radius_m'])/(e['lagoon_outer_radius_m']-e['lagoon_inner_radius_m']))
    dx=x-e['channel_start_m'][0];dy=y-e['channel_start_m'][1];nx,ny=e['channel_direction']
    channel=smooth((dx*nx+dy*ny)/e['channel_length_m'])*(1-smooth((abs(-dx*ny+dy*nx)-e['channel_inner_half_width_m'])/(e['channel_outer_half_width_m']-e['channel_inner_half_width_m'])))
    exposure=1-(1-radial)*(1-channel);h=c['sea_level_m'];u=v=0
    for w in c['waves']:
        a0,a1,a2=w['exposure_response'];a=w['amplitude_m']*(a0*(1-exposure)**2+2*a1*exposure*(1-exposure)+a2*exposure**2)
        k=2*math.pi/w['wavelength_m'];omega=math.sqrt(c['gravity_m_s2']*k);nx,ny=w['direction']
        phase=k*(nx*(x-c['phase_origin_m'][0])+ny*(y-c['phase_origin_m'][1]))-omega*(t-c['simulation_time_origin_s'])+w['phase_offset_rad']
        h+=a*math.cos(phase);u+=a*omega*math.cos(phase)*nx;v+=a*omega*math.cos(phase)*ny
    return h,u,v,exposure

def reference(x,y,t,c):
    h,u,v,e=height(x,y,t,c);eps=1e-4
    hx=(height(x+eps,y,t,c)[0]-height(x-eps,y,t,c)[0])/(2*eps)
    hy=(height(x,y+eps,t,c)[0]-height(x,y-eps,t,c)[0])/(2*eps)
    ht=(height(x,y,t+eps,c)[0]-height(x,y,t-eps,c)[0])/(2*eps)
    n=np.array([-hx,-hy,1]);n/=np.linalg.norm(n)
    return np.array([h,*n,u,v,ht+u*hx+v*hy,hx,hy,ht,e])

def main():
    c,digest=g.load_config();schema=json.loads(SCHEMA.read_text());rejected=[]
    mutations=[('unknown',lambda d:d.update(unrecognized=1)),('nonfinite',lambda d:d['waves'][0].update(amplitude_m=float('nan'))),
        ('direction',lambda d:d['waves'][0].update(direction=[1,1])),('steepness',lambda d:d['waves'][0].update(steepness=.1)),
        ('wavelength',lambda d:d['waves'][0].update(wavelength_m=0)),('capacity',lambda d:d.update(waves=d['waves']*3)),
        ('blend_width',lambda d:d['exposure'].update(lagoon_outer_radius_m=20)),('responses',lambda d:d['waves'][0].update(exposure_response=[1,.5,1]))]
    before=[(p.read_bytes(),p.stat().st_mtime_ns) for p in (CPU,GPU)]
    run(['python',str(GEN),'--check'],cwd=ROOT);run(['python',str(GEN)],cwd=ROOT)
    assert before==[(p.read_bytes(),p.stat().st_mtime_ns) for p in (CPU,GPU)]
    points=[(x,y) for x in (-150.,-32.,-24.,-12.,0.,12.,24.,32.,75.,110.,1000.) for y in (-110.,0.,25.,60.,95.,110.)]
    times=[0.,.25,1.,2.,7.,11.,17.,31.];cases=list(itertools.product(points,times))
    payload=''.join(f'{x:.17g} {y:.17g} {t:.17g}\n' for (x,y),t in cases)
    expected=[reference(x,y,t,c) for (x,y),t in cases]
    with tempfile.TemporaryDirectory(prefix='seaplane-waves-host-') as folder:
        tmp=Path(folder)
        for label,mutate in mutations:
            bad=copy.deepcopy(c);mutate(bad);p=tmp/'bad.json';p.write_text(json.dumps(bad))
            try:g.load_config(p,SCHEMA)
            except ValueError:rejected.append(label)
            else:raise AssertionError('schema accepted '+label)
        bad_schema=copy.deepcopy(schema);bad_schema['silent_ignored_constraint']=True
        try:g.validate_schema(c,bad_schema)
        except ValueError:rejected.append('unsupported_schema_keyword')
        else:raise AssertionError('unsupported schema keyword accepted')
        changed=copy.deepcopy(c);changed['waves'][0]['amplitude_m']*=.9;p=tmp/'changed.json';p.write_text(json.dumps(changed))
        changed,changed_hash=g.load_config(p,SCHEMA)
        assert digest!=changed_hash and all(g.generate(changed,changed_hash,gpu)!=source.read_text() for source,gpu in [(CPU,False),(GPU,True)])
        float_text=CPU.read_text().replace('namespace SeaplaneWaterWaves','namespace SeaplaneWaterWavesFloat').replace('using FReal = double;','using FReal = float;')
        (tmp/'WaveEval.float.generated.h').write_text(float_text)
        conversion='inline F::FWaterWaveSnapshot ToFloat(const W::FWaterWaveSnapshot& S) {\n    F::FWaterWaveSnapshot O{}; O.SchemaVersion=S.SchemaVersion; O.WaveCount=S.WaveCount;\n    for (unsigned I=0; I<8; ++I) O.SchemaDigest[I]=S.SchemaDigest[I];\n'
        conversion+=''.join(f'    O.{f}=static_cast<float>(S.{f});\n' for f in g.SNAPSHOT_FIELDS)
        conversion+='    for (unsigned I=0; I<8; ++I) {\n'+''.join(f'        O.Waves[I].{f}=static_cast<float>(S.Waves[I].{f});\n' for f in g.WAVE_FIELDS)+'    }\n    return O;\n}\n'
        conversion+='inline void WriteSample(const W::FWaterWaveSample& O) { std::cout'+''.join(f" << ' ' << O.{f}" for f in g.SAMPLE_FIELDS)+'; }\n'
        (tmp/'wave_fields.generated.h').write_text(conversion)
        def compile_host(name,include):
            exe=tmp/(name+'.exe');batch=tmp/(name+'.cmd')
            batch.write_text('@echo off\ncall "'+str(VCVARS)+'" >nul\nif errorlevel 1 exit /b 1\n'+
                f'cl /nologo /std:c++17 /EHsc /W4 /WX /O2 /fp:precise /I"{include}" /I"{PUBLIC}" /I"{tmp}" /Fe:"{exe}" /Fo"{tmp}/" "{OUT/"wave_host.cpp"}"\n')
            run(['cmd.exe','/d','/c',str(batch)],cwd=tmp)
            return run([str(exe)],input=payload),sha(exe)
        output,exe_hash=compile_host('waves',PUBLIC);lines=output.splitlines();controls=lines.pop(0).split();assert controls[0]=='controls'
        assert len(lines)==len(expected);max_error=np.zeros(len(g.SAMPLE_FIELDS))
        for row,wanted in zip(lines,expected):
            actual=np.fromstring(row,sep=' ');assert actual.shape==wanted.shape and np.isfinite(actual).all()
            np.testing.assert_allclose(actual,wanted,rtol=1e-6,atol=1e-7)
            max_error=np.maximum(max_error,np.abs(actual-wanted))
        # Prove the finite-difference controls catch a missing exposure derivative.
        mutated=tmp/'mutated/Water';mutated.mkdir(parents=True)
        marker='HeightDx+=AdE*ExposureDx*C-A*W.WaveNumberPerM*W.DirectionX*Sin;'
        text=CPU.read_text();assert text.count(marker)==1
        (mutated/CPU.name).write_text(text.replace(marker,'HeightDx+=FReal(0)*AdE*ExposureDx*C-A*W.WaveNumberPerM*W.DirectionX*Sin;'))
        (mutated/REBASE.name).write_text(REBASE.read_text())
        try:compile_host('missing_exposure_derivative',mutated.parent)
        except RuntimeError as error:
            if 'wave host control failed' not in str(error):raise
            rejected.append('compiled_missing_exposure_derivative')
        else:raise AssertionError('normal mutation escaped finite-difference controls')
        shader=tmp/'wave_formula_validation.hlsl';shader.write_text('#include "WaveEval.generated.ush"\nRWStructuredBuffer<float4> Results : register(u0);\n[numthreads(1,1,1)] void main(uint3 Id:SV_DispatchThreadID) { FWaterWaveSnapshot S=SeaplaneWaveDefaults(); FWaterWaveSample O; bool Ok=SeaplaneWaveEvaluate(S,float(Id.x),float(Id.y),0.25,O); Results[0]=float4(O.HeightM,O.NormalX,O.NormalY,Ok ? 1 : 0); Results[1]=float4(O.VelocityX,O.VelocityY,O.VelocityZ,O.Exposure); }\n')
        dxil=tmp/'wave_formula_validation.dxil'
        run([str(DXC),'-T','cs_6_0','-E','main','-WX','-I',str(GPU.parent),'-Fo',str(dxil),str(shader)])
        dxil_hash=sha(dxil)
    paths=[CONFIG,SCHEMA,GEN,CPU,GPU,REBASE,Path(__file__),OUT/'wave_host.cpp']
    report=dict(schema_version=1,status='HOST_WAVE_SOURCE_PASS',acceptance_eligible=False,schema_sha256=digest,equation_sha256=g.equation_digest(),
        compiled_cpu=True,compiled_hlsl=True,gpu_executed=False,unreal_built=False,runtime_activated=False,
        golden_cases=len(cases),phase_times=times,max_golden_errors=dict(zip(g.SAMPLE_FIELDS,map(float,max_error))),
        host_controls=dict(count=int(controls[1]),max_finite_difference_error=float(controls[2]),
            max_boundary_continuity_difference=float(controls[3]),max_double_rebase_height_error_m=float(controls[4]),
            max_rebased_float_height_error_m=float(controls[5]),evaluate_100000_host_seconds=float(controls[6])),
        regeneration_no_diff=True,regeneration_preserves_mtime=True,mutation_controls_rejected=rejected,
        generated_coefficients=[dict(zip(g.WAVE_FIELDS,w)) for w in g.defaults(c)[1]],
        compilers=[dict(path=str(CL),sha256=sha(CL),output_sha256=exe_hash),dict(path=str(DXC),sha256=sha(DXC),output_sha256=dxil_hash)],
        limitations=['Zero horizontal-displacement heightfield, not full Gerstner; world-XY inverse is identity.',
            'Linear horizontal orbital velocity with vertical kinematic correction; no nonlinear potential-flow or bathymetry claim.',
            'Exposure dimensions are initial source knobs and require calibration to the accepted navigation/world geometry.',
            'Standalone HLSL compilation and float CPU emulation do not prove GPU numerical, production WPO/LOD/ring, material or stereo parity.',
            'Renderer must upload one schema, anchor and solver timestamp coherently; no subsystem, material, MPC or flight-kernel activation.',
            'Host timing is informational; no Unreal per-substep query performance acceptance.'],
        source_bindings=[dict(path=p.relative_to(ROOT).as_posix(),sha256=sha(p)) for p in paths])
    (OUT/'results.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8',newline='\n')
    print(json.dumps({k:v for k,v in report.items() if k not in ('source_bindings','limitations','generated_coefficients','compilers')},indent=2))

if __name__=='__main__':main()
