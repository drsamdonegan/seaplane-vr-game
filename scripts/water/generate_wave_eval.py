"""Generate CPU/HLSL from one validated schema and one scalar equation body.

The small schema validator implements only the keywords used by wave_schema.json,
rejects unsupported validation keywords, nonfinite numbers and unknown fields.
No third-party package, engine, timestamp or authoring application is required.
"""
import argparse
import hashlib
import json
import math
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
CPU=Path('unreal/SeaplaneVR/Source/SeaplaneVR/Public/Water/WaveEval.generated.h')
GPU=Path('unreal/SeaplaneVR/Shaders/Private/WaveEval.generated.ush')
MAX_WAVES=8
SNAPSHOT_FIELDS=['SeaLevelM','TimeOriginSeconds','PhaseOriginX','PhaseOriginY','LagoonCenterX','LagoonCenterY',
    'LagoonInnerRadiusM','LagoonOuterRadiusM','ChannelStartX','ChannelStartY','ChannelDirectionX','ChannelDirectionY',
    'ChannelLengthM','ChannelInnerHalfWidthM','ChannelOuterHalfWidthM']
WAVE_FIELDS=['DirectionX','DirectionY','AmplitudeM','WaveNumberPerM','AngularFrequencyRadps','Steepness',
    'PhaseOffsetRad','CalmResponse','ChannelResponse','OpenResponse']
SAMPLE_FIELDS=['HeightM','NormalX','NormalY','NormalZ','VelocityX','VelocityY','VelocityZ','HeightDx','HeightDy','HeightDt','Exposure']

def validate_schema(value,schema,path='$'):
    supported={'$schema','title','type','additionalProperties','required','properties','const','items','minItems','maxItems','minimum','maximum','exclusiveMinimum'}
    if set(schema)-supported:raise ValueError(f'{path}: unsupported schema keyword')
    kind=schema['type']
    okay={'object':lambda:isinstance(value,dict),'array':lambda:isinstance(value,list),
        'number':lambda:type(value) in (int,float) and math.isfinite(value),
        'integer':lambda:type(value) is int,'string':lambda:isinstance(value,str)}[kind]()
    if not okay:raise ValueError(f'{path}: expected finite {kind}')
    if 'const' in schema and value!=schema['const']:raise ValueError(f'{path}: unsupported value')
    if kind=='object':
        if set(schema['required'])-set(value):raise ValueError(f'{path}: missing field')
        if schema.get('additionalProperties') is False and set(value)-set(schema['properties']):raise ValueError(f'{path}: unknown field')
        for key,item in value.items():validate_schema(item,schema['properties'][key],path+'.'+key)
    if kind=='array':
        if not schema.get('minItems',0)<=len(value)<=schema.get('maxItems',len(value)):raise ValueError(f'{path}: capacity')
        for i,item in enumerate(value):validate_schema(item,schema['items'],f'{path}[{i}]')
    if kind in ('number','integer'):
        if abs(value)>1e12:raise ValueError(f'{path}: outside supported numerical domain')
        for key,invalid in [('minimum',lambda x:value<x),('maximum',lambda x:value>x),('exclusiveMinimum',lambda x:value<=x)]:
            if key in schema and invalid(schema[key]):raise ValueError(f'{path}: range')

def load_config(path=HERE/'waves.json',schema_path=HERE/'wave_schema.json'):
    config=json.loads(Path(path).read_text());schema=json.loads(Path(schema_path).read_text())
    validate_schema(config,schema)
    e=config['exposure']
    if e['lagoon_outer_radius_m']<=e['lagoon_inner_radius_m'] or e['channel_outer_half_width_m']<=e['channel_inner_half_width_m']:
        raise ValueError('exposure intervals must have positive width')
    for d in [e['channel_direction']]+[w['direction'] for w in config['waves']]:
        if abs(sum(x*x for x in d)-1)>1e-6:raise ValueError('directions must already be normalized')
    for w in config['waves']:
        r=w['exposure_response']
        if not r[0]<=r[1]<=r[2]:raise ValueError('calm/channel/open responses must be nondecreasing')
        if w['wavelength_m']<.1 or w['amplitude_m']>10:raise ValueError('initial wave profile physical bounds')
        if math.sqrt(config['gravity_m_s2']*2*math.pi/w['wavelength_m'])>100:raise ValueError('angular frequency exceeds initial snapshot bounds')
    if sum(2*math.pi*w['amplitude_m']/w['wavelength_m'] for w in config['waves'])>.3:
        raise ValueError('initial small-slope profile exceeds aggregate k*a bound')
    canonical=json.dumps(dict(schema=schema,config=config),sort_keys=True,separators=(',',':'),allow_nan=False).encode()
    return config,hashlib.sha256(canonical).hexdigest()

def defaults(c):
    e=c['exposure'];values=[c['sea_level_m'],c['simulation_time_origin_s'],*c['phase_origin_m'],*e['lagoon_center_m'],
        e['lagoon_inner_radius_m'],e['lagoon_outer_radius_m'],*e['channel_start_m'],*e['channel_direction'],
        e['channel_length_m'],e['channel_inner_half_width_m'],e['channel_outer_half_width_m']]
    waves=[]
    for w in c['waves']:
        k=2*math.pi/w['wavelength_m'];omega=math.sqrt(c['gravity_m_s2']*k)
        waves.append([*w['direction'],w['amplitude_m'],k,omega,w['steepness'],w['phase_offset_rad'],*w['exposure_response']])
    return values,waves

# This body is emitted once into each language. Only scalar type, references and
# standard math names change; coefficients, order, branches and derivatives do not.
COMMON=r'''
inline FReal SeaplaneWaveSmooth(FReal T) NOEXCEPT
{
    if (T<=0) return 0;
    if (T>=1) return 1;
    return T*T*T*(T*(T*6-15)+10);
}
inline FReal SeaplaneWaveSmoothDerivative(FReal T) NOEXCEPT
{
    if (T<=0 || T>=1) return 0;
    return 30*T*T*(T-1)*(T-1);
}
inline FReal SeaplaneWaveWrap(FReal Phase) NOEXCEPT
{
    return Phase-SeaplaneWaveTwoPi*WaveFloor(Phase/SeaplaneWaveTwoPi);
}
inline bool SeaplaneWaveValidate(SNAPSHOT_ARG S) NOEXCEPT
{
    if (S.SchemaVersion!=1 || S.WaveCount<1 || S.WaveCount>SeaplaneWaveMaxCount) return false;
    for (WUInt I=0; I<8; ++I) if (S.SchemaDigest[I]!=SeaplaneWaveSchemaDigest[I]) return false;
    SNAPSHOT_FINITE_CHECKS
    if (S.LagoonInnerRadiusM<=0 || S.LagoonOuterRadiusM<=S.LagoonInnerRadiusM || S.ChannelLengthM<=0
        || S.ChannelInnerHalfWidthM<=0 || S.ChannelOuterHalfWidthM<=S.ChannelInnerHalfWidthM
        || WaveAbs(S.ChannelDirectionX*S.ChannelDirectionX+S.ChannelDirectionY*S.ChannelDirectionY-1)>FReal(0.00001)) return false;
    FReal SlopeBound=0;
    for (WUInt I=0; I<S.WaveCount; ++I)
    {
        FWaveComponent W=S.Waves[I];
        WAVE_FINITE_CHECKS
        if (WaveAbs(W.DirectionX*W.DirectionX+W.DirectionY*W.DirectionY-1)>FReal(0.00001)
            || W.AmplitudeM<0 || W.AmplitudeM>10 || W.WaveNumberPerM<=0 || W.WaveNumberPerM>100
            || W.AngularFrequencyRadps<=0 || W.AngularFrequencyRadps>100 || W.Steepness!=0
            || W.CalmResponse<0 || W.CalmResponse>W.ChannelResponse || W.ChannelResponse>W.OpenResponse
            || W.OpenResponse>1) return false;
        SlopeBound+=W.AmplitudeM*W.WaveNumberPerM;
    }
    return SlopeBound<=FReal(0.3);
}
inline FWaterWaveSample SeaplaneWaveZero() NOEXCEPT
{
    FWaterWaveSample O;
    SAMPLE_ZERO
    O.NormalZ=1;
    return O;
}
inline bool SeaplaneWaveEvaluate(SNAPSHOT_ARG S, FReal X, FReal Y, FReal SimulationTimeSeconds,
    SAMPLE_OUT O) NOEXCEPT
{
    O=SeaplaneWaveZero();
    if (!SeaplaneWaveValidate(S) || !WaveFinite(X) || !WaveFinite(Y) || !WaveFinite(SimulationTimeSeconds)
        || WaveAbs(X)>FReal(1e12) || WaveAbs(Y)>FReal(1e12) || WaveAbs(SimulationTimeSeconds)>FReal(1e12)) return false;
    FReal DX=X-S.LagoonCenterX, DY=Y-S.LagoonCenterY;
    FReal Radius=WaveSqrt(DX*DX+DY*DY);
    FReal Width=S.LagoonOuterRadiusM-S.LagoonInnerRadiusM;
    FReal T=(Radius-S.LagoonInnerRadiusM)/Width;
    FReal Radial=SeaplaneWaveSmooth(T), RadialDx=0, RadialDy=0;
    if (Radius>0)
    {
        FReal Derivative=SeaplaneWaveSmoothDerivative(T)/(Width*Radius);
        RadialDx=Derivative*DX; RadialDy=Derivative*DY;
    }
    DX=X-S.ChannelStartX; DY=Y-S.ChannelStartY;
    FReal Along=(DX*S.ChannelDirectionX+DY*S.ChannelDirectionY)/S.ChannelLengthM;
    FReal CrossChannel=-DX*S.ChannelDirectionY+DY*S.ChannelDirectionX;
    FReal SideWidth=S.ChannelOuterHalfWidthM-S.ChannelInnerHalfWidthM;
    FReal Side=(WaveAbs(CrossChannel)-S.ChannelInnerHalfWidthM)/SideWidth;
    FReal Ramp=SeaplaneWaveSmooth(Along), Lateral=1-SeaplaneWaveSmooth(Side);
    FReal RampDerivative=SeaplaneWaveSmoothDerivative(Along)/S.ChannelLengthM;
    FReal LateralDerivative=-SeaplaneWaveSmoothDerivative(Side)/SideWidth;
    if (CrossChannel<0) LateralDerivative=-LateralDerivative;
    FReal Channel=Ramp*Lateral;
    FReal ChannelDx=RampDerivative*S.ChannelDirectionX*Lateral-Ramp*LateralDerivative*S.ChannelDirectionY;
    FReal ChannelDy=RampDerivative*S.ChannelDirectionY*Lateral+Ramp*LateralDerivative*S.ChannelDirectionX;
    FReal Exposure=Radial+Channel-Radial*Channel;
    FReal ExposureDx=(1-Channel)*RadialDx+(1-Radial)*ChannelDx;
    FReal ExposureDy=(1-Channel)*RadialDy+(1-Radial)*ChannelDy;
    FReal LocalX=X-S.PhaseOriginX, LocalY=Y-S.PhaseOriginY;
    FReal Time=SimulationTimeSeconds-S.TimeOriginSeconds;
    FReal Height=S.SeaLevelM, HeightDx=0, HeightDy=0, HeightDt=0, U=0, V=0;
    for (WUInt I=0; I<S.WaveCount; ++I)
    {
        FWaveComponent W=S.Waves[I];
        FReal Calm=1-Exposure;
        FReal A=W.AmplitudeM*(W.CalmResponse*Calm*Calm+2*W.ChannelResponse*Exposure*Calm+W.OpenResponse*Exposure*Exposure);
        FReal AdE=2*W.AmplitudeM*((W.ChannelResponse-W.CalmResponse)*Calm+(W.OpenResponse-W.ChannelResponse)*Exposure);
        FReal Phase=SeaplaneWaveWrap(W.WaveNumberPerM*(W.DirectionX*LocalX+W.DirectionY*LocalY)-W.AngularFrequencyRadps*Time+W.PhaseOffsetRad);
        FReal C=WaveCos(Phase), Sin=WaveSin(Phase);
        Height+=A*C;
        HeightDx+=AdE*ExposureDx*C-A*W.WaveNumberPerM*W.DirectionX*Sin;
        HeightDy+=AdE*ExposureDy*C-A*W.WaveNumberPerM*W.DirectionY*Sin;
        HeightDt+=A*W.AngularFrequencyRadps*Sin;
        U+=A*W.AngularFrequencyRadps*C*W.DirectionX;
        V+=A*W.AngularFrequencyRadps*C*W.DirectionY;
    }
    FReal NormalLength=WaveSqrt(1+HeightDx*HeightDx+HeightDy*HeightDy);
    O.HeightM=Height; O.NormalX=-HeightDx/NormalLength; O.NormalY=-HeightDy/NormalLength; O.NormalZ=1/NormalLength;
    O.VelocityX=U; O.VelocityY=V; O.VelocityZ=HeightDt+U*HeightDx+V*HeightDy;
    O.HeightDx=HeightDx; O.HeightDy=HeightDy; O.HeightDt=HeightDt; O.Exposure=Exposure;
    SAMPLE_FINITE_CHECKS
    return true;
}
'''

def equation_digest():
    layout=json.dumps([MAX_WAVES,SNAPSHOT_FIELDS,WAVE_FIELDS,SAMPLE_FIELDS],separators=(',',':'))
    return hashlib.sha256((COMMON+layout).encode()).hexdigest()

def generate(config,digest,gpu=False):
    values,waves=defaults(config);words=[int(digest[i:i+8],16) for i in range(0,64,8)]
    prefix=f'// Generated by scripts/water/generate_wave_eval.py. Do not edit.\n// Schema/config SHA256: {digest}\n// Model: zero horizontal displacement; not nonlinear Gerstner. Units: metres, seconds.\n'
    prefix+=f'// Shared scalar equations/layout SHA256: {equation_digest()}\n// Equation version: 1; coefficient array order is authored wave order.\n'
    if gpu:
        prefix+='#ifndef SEAPLANE_WAVE_EVAL_GENERATED\n#define SEAPLANE_WAVE_EVAL_GENERATED\n#define FReal float\n#define WUInt uint\n'
        prefix+='float WaveSin(float X) { return sin(X); }\nfloat WaveCos(float X) { return cos(X); }\nfloat WaveSqrt(float X) { return sqrt(X); }\nfloat WaveFloor(float X) { return floor(X); }\nfloat WaveAbs(float X) { return abs(X); }\nbool WaveFinite(float X) { return isfinite(X); }\n'
    else:
        prefix+='#pragma once\n#include <cmath>\n#include <cstdint>\n#include <type_traits>\nnamespace SeaplaneWaterWaves\n{\nusing FReal = double;\nusing WUInt = std::uint32_t;\n'
        for name,fn in [('Sin','sin'),('Cos','cos'),('Sqrt','sqrt'),('Floor','floor'),('Abs','abs')]:prefix+=f'inline FReal Wave{name}(FReal X) noexcept {{ return std::{fn}(X); }}\n'
        prefix+='inline bool WaveFinite(FReal X) noexcept { return std::isfinite(X); }\n'
    prefix+='static const WUInt SeaplaneWaveMaxCount=8;\nstatic const FReal SeaplaneWaveTwoPi=FReal(6.283185307179586476925286766559);\n'
    prefix+='static const WUInt SeaplaneWaveEquationVersion=1;\n'
    prefix+='static const WUInt SeaplaneWaveSchemaDigest[8]={'+','.join(f'0x{w:08x}u' for w in words)+'};\n'
    prefix+='struct FWaveComponent\n{\n'+''.join(f'    FReal {f};\n' for f in WAVE_FIELDS)+'};\n'
    prefix+='struct FWaterWaveSample\n{\n'+''.join(f'    FReal {f};\n' for f in SAMPLE_FIELDS)+'};\n'
    prefix+='struct FWaterWaveSnapshot\n{\n    WUInt SchemaVersion, WaveCount, SchemaDigest[8];\n'+''.join(f'    FReal {f};\n' for f in SNAPSHOT_FIELDS)+'    FWaveComponent Waves[8];\n'
    if not gpu:prefix+='    bool Evaluate(FReal WorldXM, FReal WorldYM, FReal SimulationTimeSeconds, FWaterWaveSample& Out) const noexcept;\n'
    prefix+='};\n'
    body=COMMON.replace('NOEXCEPT','' if gpu else 'noexcept').replace('SNAPSHOT_ARG','FWaterWaveSnapshot' if gpu else 'const FWaterWaveSnapshot&').replace('SAMPLE_OUT','out FWaterWaveSample' if gpu else 'FWaterWaveSample&')
    body=body.replace('SNAPSHOT_FINITE_CHECKS','\n    '.join(f'if (!WaveFinite(S.{f}) || WaveAbs(S.{f})>FReal(1e12)) return false;' for f in SNAPSHOT_FIELDS))
    body=body.replace('WAVE_FINITE_CHECKS','\n        '.join(f'if (!WaveFinite(W.{f}) || WaveAbs(W.{f})>FReal(1e12)) return false;' for f in WAVE_FIELDS))
    body=body.replace('SAMPLE_ZERO','\n    '.join(f'O.{f}=0;' for f in SAMPLE_FIELDS))
    body=body.replace('SAMPLE_FINITE_CHECKS','\n    '.join(f'if (!WaveFinite(O.{f})) {{ O=SeaplaneWaveZero(); return false; }}' for f in SAMPLE_FIELDS))
    suffix='\ninline FWaterWaveSnapshot SeaplaneWaveDefaults()'+('' if gpu else ' noexcept')+'\n{\n'
    suffix+='    FWaterWaveSnapshot S = '+('(FWaterWaveSnapshot)0;' if gpu else '{};')+'\n    S.SchemaVersion=1; S.WaveCount='+str(len(waves))+';\n'
    suffix+='    for (WUInt I=0; I<8; ++I) S.SchemaDigest[I]=SeaplaneWaveSchemaDigest[I];\n'
    for field,value in zip(SNAPSHOT_FIELDS,values):suffix+=f'    S.{field}=FReal({value:.17g});\n'
    for i,wave in enumerate(waves):
        for field,value in zip(WAVE_FIELDS,wave):suffix+=f'    S.Waves[{i}].{field}=FReal({value:.17g});\n'
    suffix+='    return S;\n}\n'
    if gpu:suffix+='\n#undef FReal\n#undef WUInt\n#endif\n'
    else:
        suffix+='\ninline bool FWaterWaveSnapshot::Evaluate(FReal X, FReal Y, FReal Time, FWaterWaveSample& Out) const noexcept\n{ return SeaplaneWaveEvaluate(*this,X,Y,Time,Out); }\n'
        suffix+='static_assert(std::is_trivially_copyable_v<FWaterWaveSnapshot>);\nstatic_assert(std::is_trivially_copyable_v<FWaterWaveSample>);\n}\n'
    return '\n'.join(line.rstrip() for line in (prefix+body+suffix).splitlines())+'\n'

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--config',type=Path,default=HERE/'waves.json');parser.add_argument('--output-root',type=Path,default=ROOT);parser.add_argument('--check',action='store_true');args=parser.parse_args()
    config,digest=load_config(args.config)
    for relative,gpu in [(CPU,False),(GPU,True)]:
        path=args.output_root/relative;data=generate(config,digest,gpu).encode()
        if args.check:
            if not path.exists() or path.read_bytes()!=data:raise SystemExit(f'STALE generated source: {relative}')
        elif not path.exists() or path.read_bytes()!=data:
            path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(data)
    print(json.dumps(dict(schema_sha256=digest,wave_count=len(config['waves']),check=args.check)))

if __name__=='__main__':main()
