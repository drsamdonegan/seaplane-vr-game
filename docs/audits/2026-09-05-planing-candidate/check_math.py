"""Host-only longitudinal analysis of the source candidate. Never an Unreal gate.

Reads the actual candidate UPROPERTY defaults and panel table. The independent SI
equation transcription models flat water, rigid-body pitch/heave/surge and the
unchanged smoke inputs. No collision, roll, yaw, wave or callback timing claims.
"""
import csv
import hashlib
import json
import math
from pathlib import Path
import re
import numpy as np
from scipy.integrate import solve_ivp

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parent
SRC = ROOT/'unreal/SeaplaneVR/Source/SeaplaneVR'
HEADER = SRC/'Public/Flight/SeaplaneAircraftDataAsset.h'
text = HEADER.read_text()
D = {k:float(v) for k,v in re.findall(r'\bfloat\s+(\w+)\s*=\s*([-+\d.]+)f\s*;',text)}
panels = re.findall(r'FSeaplaneWaterPanel\(FVector\(([-\d.]+)f, ([-\d.]+)f, ([-\d.]+)f\), ([-\d.]+)f, ([-\d.]+)f, ([-\d.]+)f, (true|false)\)',text)
PANELS = [tuple(map(float,p[:6]))+(p[6]=='true',) for p in panels]
curve_block=re.search(r'PlaningLiftCurve\s*=\s*\{(.*?)\};',text,re.S).group(1)
CURVE=[tuple(map(float,p)) for p in re.findall(r'FVector2D\(([-\d.]+)f, ([-\d.]+)f\)',curve_block)]
assert len(PANELS)==10 and len(CURVE)==6
IYY=D['MassKg']*(8.2**2+1.4**2)/12  # Existing one-box COM/inertia assumption, not readback.


def clamp(v,a,b):return max(a,min(b,v))


def coefficient(angle):
    previous=(0.,0.)
    for key in CURVE:
        if angle<=key[0] and key[0]>previous[0]:
            return previous[1]+(key[1]-previous[1])*(angle-previous[0])/(key[0]-previous[0])
        previous=key
    return previous[1]


def water(state, pressure=True):
    _,z,vx,vz,theta,rate=state
    s,c=math.sin(theta),math.cos(theta)
    fx=fz=moment=buoy=planing=drag=volume=wet_area=0.
    max_pressure_power=0.;wet=clamped=0
    for px,py,pz,vol,height,area,eligible in PANELS:
        rx,rz=px*c-pz*s,px*s+pz*c
        depth=-(z+rz)
        if depth<=0:continue
        wet+=1
        im=clamp(depth/height,0,1); contact=clamp(depth/D['PlaningWettingDepthM'],0,1)
        scale=vol/D['WaterReferenceVolumeM3']
        ux,uz=vx-rate*rz,vz+rate*rx
        lift=D['WaterDensity']*9.81*vol*im
        damping=-D['ProbeDampingNsPerM']*scale*contact*uz
        px_force=0.;pz_force=max(0.,lift+damping)
        form=scale*im*(D['WaterLinearDragNsPerM']*abs(ux)+.5*D['WaterDensity']*D['WaterQuadDragCdA']*ux*ux)
        px_force-=math.copysign(form,ux)
        a=area*contact
        uf=ux*c+uz*s;incoming=ux*s-uz*c
        pressure_force=0.
        if pressure and eligible and uf>0 and incoming>0 and c>0:
            pressure_force=.5*D['WaterDensity']*uf*uf*a*coefficient(math.degrees(math.atan2(incoming,uf)))
            px_force-=s*pressure_force;pz_force+=c*pressure_force
            max_pressure_power=max(max_pressure_power,pressure_force*(-s*ux+c*uz))
        friction=.5*D['WaterDensity']*D['PlaningSkinFrictionCd']*a*ux*ux
        px_force-=math.copysign(friction,ux)
        size=math.hypot(px_force,pz_force)
        if size>D['MaxProbeForceN']:
            clamped+=1;px_force*=D['MaxProbeForceN']/size;pz_force*=D['MaxProbeForceN']/size
        fx+=px_force;fz+=pz_force;moment+=rx*pz_force-rz*px_force
        buoy+=lift;planing+=c*pressure_force;drag+=form+friction;volume+=vol*im;wet_area+=a
    return dict(fx=fx,fz=fz,moment=moment,buoyancy_n=buoy,planing_lift_n=planing,
        drag_n=drag,displaced_volume_m3=volume,wetted_area_m2=wet_area,wet_panels=wet,
        clamped_panels=clamped,max_pressure_relative_power_w=max_pressure_power)


def controls(t):
    if t<3:return 0.,0.
    if t<12:return 1.,0.
    if t<45:return 1.,.35
    return 0.,.05


def forces(t,state,pressure=True):
    _,_,vx,vz,theta,rate=state
    s,c=math.sin(theta),math.cos(theta)
    v=math.hypot(vx,vz);vb_x=vx*c+vz*s;vb_z=-vx*s+vz*c
    alpha=math.atan2(-vb_z,max(vb_x,.1)) if v>.5 else 0.
    throttle,pitch=controls(t)
    thrust=throttle*D['ThrustMaxN']*max(.1,1-D['ThrustFalloff']*clamp(v/D['ThrustVRefMps'],0,1))
    fx,fz=thrust*c,thrust*s-D['MassKg']*9.81
    lift=moment=0.
    if v>.5:
        qs=.5*D['AirDensity']*v*v*D['WingAreaM2']
        cl=clamp(D['CL0']+D['CLAlphaPerRad']*alpha,-D['CLMax'],D['CLMax'])
        lift=qs*cl;drag=qs*(D['CD0']+D['InducedK']*cl*cl)
        fx+=-vz/v*lift-vx/v*drag;fz+=vx/v*lift-vz/v*drag
        # Positive nose-up rate; paired sign conversions cancel in rate damping.
        q=-D['PitchTorqueSign']*rate
        moment=-D['PitchTorqueSign']*qs*D['WingChordM']*(D['Cm0']+D['CmAlpha']*alpha+
            D['CmQ']*q*D['WingChordM']/(2*v)+D['CmDeltaE']*pitch*math.radians(D['MaxControlDeflectionDeg']))
    hydro=water(state,pressure)
    fx+=hydro['fx'];fz+=hydro['fz'];moment+=hydro['moment']
    # Existing UPrimitiveComponent angular damping 0.05/s, using the box inertia.
    moment-=.05*IYY*rate
    return (fx,fz,moment),dict(speed_mps=v,altitude_m=state[1],pitch_deg=math.degrees(theta),
        alpha_deg=math.degrees(alpha),lift_n=lift,thrust_n=thrust,**hydro)


def run(pressure=True):
    def rhs(t,state):
        (fx,fz,m),_=forces(t,state,pressure)
        return state[2],state[3],fx/D['MassKg'],fz/D['MassKg'],state[5],m/IYY
    # Integrate each input boundary explicitly; do not smooth the test's step commands.
    state=np.array([0.,1.,0.,0.,0.,0.]);samples=[]
    for a,b in [(0.,3.),(3.,12.),(12.,45.),(45.,170.)]:
        sol=solve_ivp(rhs,(a,b),state,rtol=1e-7,atol=1e-9,max_step=1/180,dense_output=True)
        assert sol.success and np.isfinite(sol.y).all()
        for t in np.arange(a,b,.1):
            y=sol.sol(t);_,tel=forces(t,y,pressure)
            samples.append(dict(t=float(t),x_m=float(y[0]),**tel))
        state=sol.y[:,-1]
    reached=[r for r in samples if r['t']<=60 and r['speed_mps']>=40 and r['altitude_m']>=100]
    landed=[r for r in samples if r['t']>50 and r['altitude_m']<3 and reached and r['t']>reached[0]['t']]
    airborne=[r for r in samples if r['t']>3 and r['wet_panels']==0 and r['altitude_m']>2]
    return dict(target_reached_s=reached[0]['t'] if reached else None,returned_below3m_s=landed[0]['t'] if landed else None,
        first_airborne_s=airborne[0]['t'] if airborne else None,first_airborne_x_m=airborne[0]['x_m'] if airborne else None,
        maximum_speed_mps=max(r['speed_mps'] for r in samples),maximum_altitude_m=max(r['altitude_m'] for r in samples),
        minimum_altitude_m=min(r['altitude_m'] for r in samples),maximum_pitch_deg=max(r['pitch_deg'] for r in samples),
        clamped_panel_samples=sum(r['clamped_panels'] for r in samples)),samples


def main():
    # Independent physical invariants, not comparisons with copied expected force numbers.
    assert D['CLMax']==1.4 and D['WingAreaM2']==17.85 and D['MassKg']==1400 and D['ThrustMaxN']==8000
    assert 28<math.sqrt(2*D['MassKg']*9.81/(D['AirDensity']*D['WingAreaM2']*D['CLMax']))<34
    assert all(not p[6] for p in PANELS[:4])
    for speed in (0.,5.,10.,20.,40.,80.):
        dry=water((0,10,speed,0,0,0));assert dry['fx']==dry['fz']==dry['moment']==0
        rest=water((0,0,speed,0,0,0));assert rest['planing_lift_n']==0
        for trim in (-10.,0.,5.,15.):
            for vz in (-2.,0.,2.):
                r=water((0,0,speed,vz,math.radians(trim),0))
                assert r['max_pressure_relative_power_w']<=1e-9
    # Displacement cannot disappear because of speed; release must come from heave/trim.
    volumes=[water((0,0,v,0,.08,0))['displaced_volume_m3'] for v in (0,10,40,100)]
    assert max(volumes)==min(volumes)
    # Positive pitch input maps to nose-up torque, while paired q/sign conversion opposes rate.
    for rate in (-1.,1.):
        q=-D['PitchTorqueSign']*rate
        moment=-D['PitchTorqueSign']*D['CmQ']*q
        assert moment*rate<0
    assert -D['PitchTorqueSign']*D['CmDeltaE']>0
    report,samples=run()
    path=OUT/'trajectory.csv'
    with path.open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=list(samples[0]));w.writeheader();w.writerows(samples)
    paths=[HEADER,SRC/'Private/Water/SeaplaneHydrodynamicsComponent.cpp',SRC/'Private/Flight/SeaplaneFlightModelComponent.cpp',Path(__file__),path]
    result=dict(schema_version=1,acceptance_eligible=False,kind='independent longitudinal SI model, not Unreal execution',
        physical_invariants='PASS',simulation_prediction=report,
        unchanged_open_loop_smoke_prediction='FAIL: floor penetration after steep impact; do not promote target reach alone',
        panel_count=len(PANELS),inertia_yy_assumed_kg_m2=IYY,
        limitations=['No engine collision, mass/inertia readback, roll/yaw, waves, XR or integration bridge.',
            'Equation transcription requires source review; this does not compile or execute the C++.',
            'Current smoke schedule retained, including cutoff at45s; wall/solver clock mismatch remains unresolved.'],
        source_bindings=[dict(path=str(p),sha256=hashlib.sha256(p.read_bytes()).hexdigest()) for p in paths])
    (OUT/'results.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(result,indent=2))


if __name__=='__main__':main()
