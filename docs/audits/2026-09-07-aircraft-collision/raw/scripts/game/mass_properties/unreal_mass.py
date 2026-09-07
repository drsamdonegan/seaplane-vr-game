"""Inspect, apply and audit exactly one aircraft DataAsset using serial Unreal MCP."""
from pathlib import Path
import hashlib
import importlib.util
import json
import os
import re
import shutil
import traceback
import unreal as U
ROOT=Path(__file__).resolve().parents[3]
ASSET='/Game/SeaplaneVR/Fixtures/Journey/DA_JourneyFixtureAircraft'
KEY=ASSET[6:]+'.uasset'
PROFILE='docs/vr/aircraft-mass-v1.json'
PREFLIGHT='p3-mass-preflight-1'
APPLY='p3-mass-apply-2'
FAILED_APPLY='p3-mass-apply-1'

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def write(p,v):Path(p).write_bytes((json.dumps(v,indent=2)+'\n').encode())
def module(name,path):
    s=importlib.util.spec_from_file_location(name,ROOT/path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def xyz(v):return [float(v.x),float(v.y),float(v.z)]
def quat(q):return [float(q.x),float(q.y),float(q.z),float(q.w)]
def snake(name):return re.sub(r'([a-z0-9])([A-Z])',r'\1_\2',re.sub(r'([A-Z]+)([A-Z][a-z])',r'\1_\2',name)).lower()
def mass_data(data):
    p=data.get_editor_property('mass_properties')
    return {'enabled':bool(p.get_editor_property('enabled')),'version':int(p.get_editor_property('version')),
        'reference_mass_kg':float(p.get_editor_property('reference_mass_kg')),
        'center_of_mass_body_m':xyz(p.get_editor_property('center_of_mass_body_m')),
        'principal_inertia_kgm2':xyz(p.get_editor_property('principal_inertia_kgm2')),
        'principal_axes_body':quat(p.get_editor_property('principal_axes_body'))}
def design(data):
    header=(ROOT/'unreal/SeaplaneVR/Source/SeaplaneVR/Public/Flight/SeaplaneAircraftDataAsset.h').read_text(encoding='utf-8')
    body=header[header.index('class SEAPLANEVR_API USeaplaneAircraftDataAsset'):]
    fields=re.findall(r'UPROPERTY\([^\n]+\)\s+(\w+(?:<\w+>)?)\s+(\w+)\s*(?:=|;)',body)
    assert len(fields)>40,'Incomplete aircraft property inventory'
    value={}
    for typ,name in fields:
        key=snake(name);v=data.get_editor_property(key)
        if typ=='float':value[key]=float(v)
        elif typ=='int32':value[key]=int(v)
        elif typ=='FVector':value[key]=xyz(v)
        elif typ=='TObjectPtr<UStaticMesh>':value[key]=v.get_path_name() if v else None
        elif typ=='TArray<FVector>':value[key]=[xyz(p) for p in v]
        elif typ=='TArray<FIntVector>':value[key]=[[int(p.x),int(p.y),int(p.z)] for p in v]
        elif typ=='FSeaplaneMassProperties':value[key]=mass_data(data)
        elif typ=='FSeaplanePowerplantDesign':
            names=re.findall(r'UPROPERTY\([^\n]+\) (?:double|int32) (\w+)\s*=',header[:header.index('class SEAPLANEVR_API USeaplaneAircraftDataAsset')])
            value[key]={snake(n):float(v.get_editor_property(snake(n))) for n in names}
        elif typ=='TArray<FSeaplaneWaterPanel>':
            value[key]=[{**{k:float(p.get_editor_property(k)) for k in ('volume_m3','height_m','area_m2')},'offset_m':xyz(p.get_editor_property('offset_m')),'planing':bool(p.get_editor_property('planing')),'planing_normal_body':xyz(p.get_editor_property('planing_normal_body'))} for p in v]
        elif typ=='TArray<FVector2D>':value[key]=[[float(p.x),float(p.y)] for p in v]
        else:raise AssertionError('Unhandled aircraft property '+typ+' '+name)
    return value

def main(mode,run_id):
    assert mode in ('PREFLIGHT','APPLY','AUDIT') and re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]{0,69}',run_id or '')
    run=ROOT/'gates/mcp'/run_id;run.mkdir(parents=True,exist_ok=False)
    r={'schema':'aircraft-mass-asset-v1','mode':mode,'run_id':run_id,'pid':os.getpid(),'result':'FAIL',
       'mutation_started':False,'whole_game_acceptance':False,'script_sha256':sha(__file__),'profile_sha256':sha(ROOT/PROFILE)}
    try:
        C=module('_mass_base','scripts/game/audit_gangway_pose_fixture.py')
        N=module('_mass_nav','scripts/game/make_navigation_scene.py')
        O=module('_mass_world','scripts/game/assign_production_cockpit.py')
        N.clean(U);assert Path(U.Paths.project_dir()).resolve()==(ROOT/'unreal/SeaplaneVR').resolve()
        assert N.world(U).get_outermost().get_path_name()==C.PRODUCTION
        before=C.files();write(run/'content-before.json',before)
        expected=read(ROOT/C.BASELINE)['content_after'] if mode!='AUDIT' else read(ROOT/'gates/mcp'/APPLY/'content-after.json')
        if mode=='APPLY':
            failed=read(ROOT/'gates/mcp'/FAILED_APPLY/'result.json')
            assert failed['result']=='FAIL' and failed['mutation_started'] and failed['error']=='Mass DataAsset readback mismatch'
            assert {k:v for k,v in before.items() if k!=KEY}=={k:v for k,v in expected.items() if k!=KEY}
        else:assert before==expected,'Saved Content baseline mismatch'
        data=U.load_asset(ASSET);assert isinstance(data,U.SeaplaneAircraftDataAsset)
        old=design(data);write(run/'data-before.json',old)
        profile=read(ROOT/PROFILE);assert old['mass_kg']==profile['mass_kg']==1400
        if mode=='PREFLIGHT':assert not old['mass_properties']['enabled'],'Already enabled'
        elif mode=='APPLY':
            assert run_id==APPLY and read(ROOT/'gates/mcp'/PREFLIGHT/'result.json')['result']=='VERIFIED'
            assert old==read(ROOT/'gates/mcp'/FAILED_APPLY/'data-after.json'),'Failed saved state changed'
            initial=read(ROOT/'gates/mcp'/PREFLIGHT/'data-before.json')
            assert {k:v for k,v in old.items() if k!='mass_properties'}=={k:v for k,v in initial.items() if k!='mass_properties'}
            shutil.copy2(C.CONTENT/KEY,run/'DA_JourneyFixtureAircraft.before.uasset')
            m=U.SeaplaneMassProperties()
            m.set_editor_property('enabled',True);m.set_editor_property('version',1)
            m.set_editor_property('reference_mass_kg',profile['mass_kg'])
            m.set_editor_property('center_of_mass_body_m',U.Vector(*profile['centre_of_mass_body_m']))
            m.set_editor_property('principal_inertia_kgm2',U.Vector(*profile['principal_inertia_kg_m2']))
            # Unreal Python Quat positional construction narrows to float. Set the
            # reflected double fields explicitly, then require exact readback.
            q=U.Quat()
            for field,value in zip(('x','y','z','w'),profile['principal_axes_quaternion_xyzw']):q.set_editor_property(field,value)
            assert quat(q)==profile['principal_axes_quaternion_xyzw'],'Reflected quaternion precision differs'
            m.set_editor_property('principal_axes_body',q)
            r['mutation_started']=True;data.set_editor_property('mass_properties',m)
            assert old['aero_moment_reference_m']==profile['aero_moment_reference_m']==[0,0,0]
            assert U.EditorAssetLibrary.save_loaded_asset(data,False),'Data asset save failed'
        new=design(data);write(run/'data-after.json',new)
        assert {k:v for k,v in old.items() if k!='mass_properties'}=={k:v for k,v in new.items() if k!='mass_properties'}
        if mode!='PREFLIGHT':
            target={'enabled':True,'version':1,'reference_mass_kg':1400,
                'center_of_mass_body_m':profile['centre_of_mass_body_m'],'principal_inertia_kgm2':profile['principal_inertia_kg_m2'],
                'principal_axes_body':profile['principal_axes_quaternion_xyzw']}
            assert new['mass_properties']==target,'Mass DataAsset readback mismatch'
        worlds=dict(C.WORLDS)
        worlds['/Game/SeaplaneVR/Maps/L_JourneyRecoveryFixture']='docs/audits/2026-09-07-tachometer/raw/gates/mcp/p3-tachometer-audit-1/L_JourneyRecoveryFixture.after.json'
        r['maps']={}
        for path,baseline in worlds.items():
            if N.world(U).get_outermost().get_path_name()!=path:assert U.EditorLoadingAndSavingUtils.load_map(path)
            N.clean(U);world=O.observe(U,N);N.C.equal(world,read(ROOT/baseline),'Complete unchanged saved world '+path)
            planes=list(U.GameplayStatics.get_all_actors_of_class(N.world(U),U.SeaplaneJourneyAircraft))
            assert len(planes)==1 and planes[0].get_editor_property('data')==data,'DataAsset binding differs'
            write(run/(path.rsplit('/',1)[-1]+'.world.json'),world)
            r['maps'][path]={'sha256':before[path[6:]+'.umap'],'data':data.get_path_name()}
        assert U.EditorLoadingAndSavingUtils.load_map(C.PRODUCTION);N.clean(U)
        after=C.files();write(run/'content-after.json',after)
        allowed={KEY} if mode=='APPLY' else set()
        changed={k for k in before.keys()|after.keys() if before.get(k)!=after.get(k)}
        assert changed==allowed,'Unexpected saved Content changes '+str(changed)
        r.update(result='SAVED_VERIFIED' if mode=='APPLY' else 'VERIFIED',protected_unchanged=True,
                 allowed_content_changes=sorted(allowed),content_packages=len(after),asset_sha256=after[KEY])
    except Exception as e:r.update(error=str(e),traceback=traceback.format_exc())
    write(run/'result.json',r);assert r['result']!='FAIL',r.get('error','Mass asset failed')+'; '+str(run/'result.json')
    return json.dumps(r)
