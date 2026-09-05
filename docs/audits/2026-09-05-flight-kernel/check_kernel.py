"""Host-only compilation/parity. No Unreal headers, engine process or gate output.

The reference is an independent SI/numpy transcription; longitudinal cases are
also compared to the previously committed plant analysis, including COM/rate signs.
"""
import argparse
import hashlib
import importlib.util
import itertools
import json
import math
from pathlib import Path
import re
import subprocess
import tempfile
import numpy as np

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[2]
SRC = ROOT/'unreal/SeaplaneVR/Source/SeaplaneVR'
HEADER = SRC/'Public/Flight/SeaplaneFlightKernel.h'
KERNEL = SRC/'Private/Flight/SeaplaneFlightKernel.cpp'
DATA = SRC/'Public/Flight/SeaplaneAircraftDataAsset.h'
PLAN = ROOT/'docs/audits/2026-09-05-planing-candidate/check_math.py'
VCVARS = Path('C:/Program Files (x86)/Microsoft Visual Studio/2022/BuildTools/VC/Auxiliary/Build/vcvars64.bat')
CL = VCVARS.parents[2]/'Tools/MSVC/14.44.35207/bin/Hostx64/x64/cl.exe'
FIELDS = re.findall(r'float (\w+) = 0;',HEADER.read_text().split('struct FTuningSnapshot')[1].split('enum class EWaterKind')[0])
spec=importlib.util.spec_from_file_location('old_plant_math',PLAN)
old=importlib.util.module_from_spec(spec);spec.loader.exec_module(old)
D = {k:float(np.float32(old.D[k])) for k in FIELDS}
PANELS = [tuple(float(np.float32(x)) for x in p[:6])+(p[6],) for p in old.PANELS]
CURVE = [tuple(float(np.float32(x)) for x in p) for p in old.CURVE]

def digest(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def vec(v): return np.array(v,dtype=float)
def unit(v): return v/np.linalg.norm(v) if np.dot(v,v)>1e-8 else None
def rotation(q):
    x,y,z,w=q
    return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],
        [2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],
        [2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])

def reference(c):
    R=rotation(c['q']); origin=vec(c['p']); com=vec(c['com']); vel=vec(c['v']); omega=vec(c['w'])
    vb=R.T@vel; wb=R.T@omega; speed=np.linalg.norm(vb); dynamic=.5*D['AirDensity']*speed**2
    alpha=math.atan2(-vb[2],max(vb[0],.1)) if speed>.5 else 0.
    beta=math.atan2(vb[1],max(vb[0],.1)) if speed>.5 else 0.
    pitch,roll,yaw,throttle,engine=[float(np.float32(x)) for x in c['command']]
    thrust=throttle*D['ThrustMaxN']*max(.1,1-D['ThrustFalloff']*np.clip(speed/max(D['ThrustVRefMps'],1),0,1)) if engine else 0.
    fb=vec([thrust,0,0]); mb=vec([0,0,0]); lift=0.
    if speed>.5:
        vhat=vb/speed; cl=np.clip(D['CL0']+D['CLAlphaPerRad']*alpha,-D['CLMax'],D['CLMax'])
        lift=dynamic*D['WingAreaM2']*cl
        lift_dir=unit(np.cross(vhat,[0,1,0])); lift_dir=vec([0,0,1]) if lift_dir is None else lift_dir
        fb+=lift_dir*lift-vhat*(dynamic*D['WingAreaM2']*(D['CD0']+D['InducedK']*cl*cl))
        fb[1]+=dynamic*D['WingAreaM2']*D['CYBeta']*beta
        deflection=math.radians(D['MaxControlDeflectionDeg']); rsb=D['WingSpanM']/(2*speed);rsc=D['WingChordM']/(2*speed)
        mb[0]=dynamic*D['WingAreaM2']*D['WingSpanM']*(D['ClBeta']*beta+D['ClP']*D['RollTorqueSign']*wb[0]*rsb+D['ClDeltaA']*roll*deflection)
        mb[1]=dynamic*D['WingAreaM2']*D['WingChordM']*(D['Cm0']+D['CmAlpha']*alpha+D['CmQ']*D['PitchTorqueSign']*wb[1]*rsc+D['CmDeltaE']*pitch*deflection)
        mb[2]=dynamic*D['WingAreaM2']*D['WingSpanM']*(D['CnBeta']*beta+D['CnR']*D['YawTorqueSign']*wb[2]*rsb+D['CnDeltaR']*yaw*deflection)
    hydro=vec([0,0,0]); torque=vec([0,0,0]); totals=np.zeros(6);wet=clamps=0; records=[]
    if c['kind']==1:
        normal=vec(c['normal']); water_v=vec(c['water_v']); height=c['height']+(c['t']-c['reference_time'])*water_v[2]
        forward=R[:,0];bottom=R[:,2]
        for x,y,z,volume,h,area,planing in PANELS:
            p=origin+R@vec([x,y,z]);arm=p-com;relative=vel+np.cross(omega,arm)-water_v;depth=height-p[2]
            force=vec([0,0,0]);moment=vec([0,0,0]);im=wetarea=buoy=damping=planlift=form=skin=power=0.;clamped=False
            if depth>0:
                wet+=1;im=np.clip(depth/max(h,.01),0,1);contact=np.clip(depth/max(D['PlaningWettingDepthM'],.01),0,1)
                scale=volume/max(D['WaterReferenceVolumeM3'],.01);buoy=D['WaterDensity']*9.81*volume*im
                damping=-D['ProbeDampingNsPerM']*scale*contact*np.dot(relative,normal)
                force=normal*max(0,buoy+damping);horizontal=relative-normal*np.dot(relative,normal);s=np.linalg.norm(horizontal)
                if s>1e-4:
                    form=scale*im*(D['WaterLinearDragNsPerM']*s+.5*D['WaterDensity']*D['WaterQuadDragCdA']*s*s)
                    force-=horizontal/s*form
                uf=np.dot(relative,forward); incoming=-np.dot(relative,bottom);wetarea=area*contact
                if planing and uf>0 and incoming>0 and np.dot(bottom,normal)>0:
                    coeff=np.interp(math.degrees(math.atan2(incoming,uf)),*np.array(CURVE).T)
                    pressure=.5*D['WaterDensity']*uf*uf*wetarea*coeff
                    force+=bottom*pressure;planlift=pressure*np.dot(bottom,normal);power=pressure*np.dot(bottom,relative)
                if s>1e-4:
                    skin=.5*D['WaterDensity']*D['PlaningSkinFrictionCd']*wetarea*s*s
                    force-=horizontal/s*skin
                longitudinal=unit(forward-normal*np.dot(forward,normal))
                if longitudinal is not None:
                    lateral=horizontal-longitudinal*np.dot(horizontal,longitudinal)
                    force-=lateral*D['WaterLinearDragNsPerM']*scale*im*max(0,D['WaterLateralDragMultiplier']-1)
                magnitude=np.linalg.norm(force)
                if magnitude>D['MaxProbeForceN']:
                    clamped=True;clamps+=1;force*=D['MaxProbeForceN']/magnitude
                moment=np.cross(arm,force);hydro+=force;torque+=moment
                totals[:5]+=vec([buoy,planlift,form+skin,volume*im,wetarea]);totals[5]=max(totals[5],im)
            records.extend([*p,*arm,*relative,*force,*moment,depth,im,wetarea,buoy,damping,planlift,form,skin,power,int(depth>0),int(clamped)])
    world_force=R@fb+hydro;world_torque=R@(mb*vec([D['RollTorqueSign'],D['PitchTorqueSign'],D['YawTorqueSign']]))+torque
    return np.array([speed,alpha,beta,thrust,lift,*world_force,*world_torque,*hydro,*torque,*totals,wet,clamps,len(PANELS) if c['kind'] else 0,*records])

def case(**kw):
    c=dict(t=7.,dt=1/90,p=[0,0,0],com=[0,0,0],v=[0,0,0],w=[0,0,0],q=[0,0,0,1],
        command=[0,0,0,0,0],kind=1,height=0.,reference_time=0.,normal=[0,0,1],water_v=[0,0,0])
    c.update(kw);return c

def cases():
    out=[]
    # Meaningful wet/dry, incidence, release, pitch-rate and speed combinations.
    for speed,z,pitch,heave in itertools.product((0.,.49,.51,20.,40.,80.),(-.5,.2,10.),(-12.,0.,6.,18.),(-2.,0.,2.)):
        angle=math.radians(pitch)
        out.append(case(p=[0,0,z],com=[0,0,z],v=[speed,0,heave],q=[0,-math.sin(angle/2),0,math.cos(angle/2)],command=[.35,0,0,1,1]))
    # Deterministic general-axis cases exercise lateral drag, offset COM, world origin and moving water.
    for i in range(96):
        axis=unit(vec([math.sin(i+.3),math.cos(i*.7),.4])); angle=(i-48)*.03
        q=[*(axis*math.sin(angle/2)),math.cos(angle/2)];p=[i*.37,-i*.23,(i%7-3)*.4]
        out.append(case(t=i*.19,p=p,com=(vec(p)+vec([.23,-.07,.11])).tolist(),q=q,
            v=[10+i*.75,math.sin(i)*8,math.cos(i*.3)*3],w=[math.sin(i)*.15,math.cos(i*.7)*.2,math.sin(i*.3)*.1],
            command=[math.sin(i)*.6,math.cos(i)*.5,math.sin(i*.6)*.4,.8,i%2],
            kind=0 if i%11==0 else 1,height=.12,reference_time=3.,water_v=[.4,-.6,.02]))
    return out

def inputs(items):
    half=[4.1,.6,.7]
    setup=[*[D[k] for k in FIELDS],*half,len(PANELS),len(CURVE)]
    for p in PANELS:setup.extend([*p[:6],int(p[6])])
    for k in CURVE:setup.extend(k)
    lines=[' '.join(map(str,setup))]
    for c in items:
        values=[c['t'],c['dt'],*c['p'],*c['com'],*c['v'],*c['w'],*c['q'],*c['command'],c['kind'],c['height'],c['reference_time'],*c['normal'],*c['water_v']]
        lines.append(' '.join(map(str,values)))
    return '\n'.join(lines)+'\n'

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--mutation-controls',action='store_true');args=parser.parse_args()
    assert len(FIELDS)==38 and len(PANELS)==10 and len(CURVE)==6
    copier=(SRC/'Private/Flight/SeaplaneFlightSnapshots.cpp').read_text()
    assert all(f'Candidate.{k}=Data.{k};' in copier for k in FIELDS)
    pure=HEADER.read_text()+KERNEL.read_text()
    assert not re.search(r'\b(UObject|TArray|GetWorld|FBodyInstance|AddForce|AddTorqueInRadians)\s*[<(*]',pure)
    assert 'SampleWater(Water,P.PositionWorldM,SimulationTimeSeconds,Surface)' in pure
    # Scalar/vector outputs also agree with the already committed longitudinal plant analysis.
    longitudinal=0
    for speed,z,angle,rate in itertools.product((5.,20.,40.),(-.1,.3,4.),(-.1,.1),(-.1,0.,.1)):
        c=case(t=15,p=[0,0,z],com=[0,0,z],v=[speed,0,.2],w=[0,-rate,0],q=[0,-math.sin(angle/2),0,math.cos(angle/2)],command=[.35,0,0,1,1])
        reference_out=reference(c);(fx,fz,m),_=old.forces(15,(0,z,speed,.2,angle,rate))
        np.testing.assert_allclose(reference_out[[5,7,9]],[fx,fz+old.D['MassKg']*9.81,-(m+.05*old.IYY*rate)],rtol=2e-6,atol=.003)
        longitudinal+=1
    items=cases();expected=[reference(c) for c in items];fixture_text=inputs(items)
    mutation_results=[]
    with tempfile.TemporaryDirectory(prefix='seaplane-kernel-host-') as directory:
        tmp=Path(directory);(tmp/'tuning_fields.generated.h').write_text('inline void ReadTuningScalars(SeaplaneFlightKernel::FTuningSnapshot& D) {\n'+''.join(f'    std::cin >> D.{k};\n' for k in FIELDS)+'}\n')
        def compile_run(kernel_path,label):
            exe=tmp/(label+'.exe');batch=tmp/(label+'.cmd')
            batch.write_text('@echo off\ncall "'+str(VCVARS)+'" >nul\nif errorlevel 1 exit /b 1\n'+
                f'cl /nologo /std:c++17 /EHsc /W4 /WX /Od /fp:precise /I"{SRC/"Public"}" /I"{tmp}" /Fe:"{exe}" /Fo"{tmp}/" "{OUT/"kernel_host.cpp"}" "{kernel_path}"\n',encoding='utf-8')
            build=subprocess.run(['cmd.exe','/d','/c',str(batch)],cwd=tmp,capture_output=True,text=True)
            if build.returncode:raise RuntimeError(build.stdout+build.stderr)
            run=subprocess.run([str(exe)],input=fixture_text,capture_output=True,text=True)
            if run.returncode:raise RuntimeError(run.stdout+run.stderr)
            lines=run.stdout.splitlines();assert lines.pop(0)=='controls PASS' and len(lines)==len(items)
            return [np.fromstring(line,sep=' ') for line in lines],digest(exe)
        observed,exe_hash=compile_run(KERNEL,'kernel')
        max_ratio=0.;max_absolute=0.;max_force_error=0.;max_torque_error=0.;values=0
        for i,(a,b) in enumerate(zip(observed,expected)):
            assert a.shape==b.shape and np.isfinite(a).all()
            error=np.abs(a-b);tolerance=.003+5e-5*np.abs(b)
            if np.any(error>tolerance):raise AssertionError(f'case {i}: fields {np.flatnonzero(error>tolerance).tolist()}')
            max_ratio=max(max_ratio,float(np.max(error/tolerance)));max_absolute=max(max_absolute,float(np.max(error)));values+=len(a)
            max_force_error=max(max_force_error,float(np.max(error[5:8])))
            max_torque_error=max(max_torque_error,float(np.max(error[8:11])))
            # Water pressure must be passive relative to local incoming flow.
            for n in range(int(a[25])):assert a[26+n*26+23]<=1e-5
            assert np.array_equal(a[23:26],b[23:26])
        if args.mutation_controls:
            original=KERNEL.read_text()
            for name,before,after in [('pitch_sign','D.PitchTorqueSign*MomentB.Y','-D.PitchTorqueSign*MomentB.Y'),
                ('water_pressure','const float Pressure=0.5f*D.WaterDensity','const float Pressure=0.55f*D.WaterDensity')]:
                assert original.count(before)==1
                mutated=tmp/(name+'.cpp');mutated.write_text(original.replace(before,after))
                try:
                    changed,_=compile_run(mutated,name)
                    rejected=any(a.shape!=b.shape or np.any(np.abs(a-b)>.003+5e-5*np.abs(b)) for a,b in zip(changed,expected))
                except RuntimeError as err:
                    if 'kernel host control failed' not in str(err):raise
                    rejected=True
                assert rejected;mutation_results.append(dict(name=name,rejected=True))
    bindings=[DATA,HEADER,KERNEL,SRC/'Public/Flight/SeaplaneFlightSnapshots.h',SRC/'Private/Flight/SeaplaneFlightSnapshots.cpp',
        SRC/'Private/Flight/SeaplaneFlightModelComponent.cpp',SRC/'Private/Water/SeaplaneHydrodynamicsComponent.cpp',PLAN,Path(__file__),OUT/'kernel_host.cpp']
    report=dict(schema_version=1,acceptance_eligible=False,status='HOST_PARITY_PASS',
        compiled_kernel=True,unreal_built=False,kernel_runtime_wired=False,case_count=len(items),compared_values=values,
        longitudinal_comparisons=longitudinal,invalid_and_invariant_controls='PASS',mutation_controls=mutation_results,
        comparison=dict(absolute_tolerance=.003,relative_tolerance=5e-5,max_absolute_error=max_absolute,max_error_fraction_of_tolerance=max_ratio,
            max_aggregate_force_error_n=max_force_error,max_aggregate_torque_error_nm=max_torque_error),
        compiler=dict(path=str(CL),sha256=digest(CL),flags='/std:c++17 /EHsc /W4 /WX /Od /fp:precise',executable_sha256=exe_hash),
        fixture_sha256=hashlib.sha256(fixture_text.encode()).hexdigest(),
        limitations=['Independent host math transcription and standard compiler; no Unreal ABI, UHT, Chaos force pairing, solver-clock or lifetime proof.',
            'Water snapshot supports only flat or explicitly disabled; future waves must preserve pure per-panel SampleWater boundary.',
            'GT snapshot copier is source-reviewed/all-field-checked but awaits Unreal compilation.',
            'Existing callback remains the only active path. Atomic adapter integration must remove its force submission.',
            'No aircraft takeoff, collision, manual control, XR, graphics or device acceptance.'],
        source_bindings=[dict(path=str(p.relative_to(ROOT)).replace('\\','/'),sha256=digest(p)) for p in bindings])
    (OUT/'results.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8',newline='\n')
    print(json.dumps({k:v for k,v in report.items() if k not in ('source_bindings','limitations')},indent=2))

if __name__=='__main__':main()
