"""Host comparison of saved instrument evidence; never claims pixel or device acceptance."""
from copy import deepcopy
import json
import math
from pathlib import Path
import re

ROOT=Path(__file__).resolve().parents[3]


def read(relative): return json.loads((ROOT/relative).read_text(encoding='utf-8-sig'))


def stable(value):
    if isinstance(value,dict): return {k:stable(v) for k,v in value.items()}
    if isinstance(value,list): return [stable(v) for v in value]
    if isinstance(value,str): return re.sub(r"(<Struct '(?:Color|LinearColor)') \(0x[0-9A-Fa-f]+\)",r'\1',value)
    return value


def equal(a,b,path='world'):
    assert type(a)==type(b),path+' type'
    if isinstance(a,dict):
        assert a.keys()==b.keys(),path+' keys'
        for k in a: equal(a[k],b[k],path+'.'+k)
    elif isinstance(a,list):
        assert len(a)==len(b),path+' length'
        for i,(x,y) in enumerate(zip(a,b)): equal(x,y,path+'.'+str(i))
    elif isinstance(a,float): assert math.isfinite(a) and math.isfinite(b) and abs(a-b)<=1e-6,path+' numeric'
    else: assert a==b,path+' value'


def main():
    run='gates/mcp/'
    created=read(run+'p2-instruments-import-2/result.json')
    assets=read(run+'p2-instruments-assets-fresh-1/result.json')
    applied=read(run+'p2-instruments-scene-apply-1/result.json')
    reopened=read(run+'p2-instruments-scene-fresh-1/result.json')
    assert created['result']=='SAVED_VERIFIED' and assets['result']=='AUDITED'
    assert created['pid']!=assets['pid'] and created['saved_assets']==assets['saved_assets']
    assert applied['result']=='SAVED_VERIFIED' and reopened['result']=='VERIFIED'
    assert applied['pid']!=reopened['pid'] and applied['map_sha256_after']==reopened['map_sha256_after']
    # GetComponents enumeration order is not a serialized component identity.
    for value in (applied,reopened): value['binding']['added_paths'].sort()
    equal(applied['binding'],reopened['binding'],'saved binding')
    before=read(run+'p2-instruments-scene-apply-1/world-after.json')
    after=read(run+'p2-instruments-scene-fresh-1/world-before.json')
    equal(stable(before),stable(after),'fresh world')
    cfg=read('scripts/game/instruments/panel.json')
    samples=[]
    for name in ('p2-instruments-runtime-1','p2-instruments-runtime-2','p2-instruments-simulated-view-1'):
        sample=read(run+name+'/result.json');t=sample['telemetry'];values=sample['readings'];meshes=sample['meshes']
        assert sample['ready'] and sample['data_valid'] and not sample['error']
        expected={'airspeed_knots':t['airspeed_mps']*3600/1852,'altitude_feet':t['altitude_m']/.3048,
                  'vertical_speed_fpm':t['velocity_world_mps'][2]*60/.3048,'heading_deg':t['heading_deg']%360,
                  'sideslip_deg':t['beta_deg']}
        assert all(abs(values[k]-v)<1e-5 for k,v in expected.items()),name+' telemetry'
        errors={}
        for g,key in zip(cfg['gauges'],('airspeed_knots','altitude_feet','vertical_speed_fpm','heading_deg','sideslip_deg')):
            angle=g['start_deg']+(g['end_deg']-g['start_deg'])*max(0,min(1,(values[key]-g['minimum'])/(g['maximum']-g['minimum'])))
            half=math.radians(angle)/2
            wanted=[math.sqrt(.75)*math.sin(half),0,-.5*math.sin(half),math.cos(half)]
            c=meshes['seaplane-instrument:'+g['name']]
            actual=c['quaternion_xyzw'];dot=abs(sum(a*b for a,b in zip(actual,wanted)))
            errors[g['name']]=abs(1-dot)
            assert errors[g['name']]<1e-9 and c['visible'] and not c['hidden_in_game'],name+' '+g['name']
        flag=meshes['seaplane-instrument:DataFlag'];assert not flag['visible'] and flag['hidden_in_game']
        samples.append({'run_id':name,'completed_seconds':t['completed_simulation_time_seconds'],
                        'readings':values,'quaternion_dot_errors':errors})
    result={'result':'SCOPED_DATA_AND_PRESERVATION_PASS','acceptance_eligible':False,
            'saved_assets_identical':7,'map_sha256':reopened['map_sha256_after'],
            'full_fresh_world_observation_equal':True,'samples':samples,
            'visual_result':'FAIL: lower VerticalSpeed,Heading,Sideslip needles absent in native SIE captures despite visible flags and expected rotations',
            'limits':['Moored snapshots only; no changing flight workload or headset acceptance',
                      'Import2 retains Panel and InstrumentDataFlag nearly-zero tangent warnings',
                      'The project is not packaged with these changes; previous p2-water-fog-1 package remains available']}
    path=ROOT/'gates/p2-instruments/evidence-comparison.json'
    assert not path.exists();path.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k!='samples'},indent=2))


if __name__=='__main__': main()
