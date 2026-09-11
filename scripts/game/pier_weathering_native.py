"""Scoped multi-slot timber material review; iron and gameplay stay untouched."""
from pathlib import Path
import copy,gzip,importlib.util,json,os,re,traceback
import unreal as U
ROOT=Path(__file__).resolve().parents[2]
spec=importlib.util.spec_from_file_location('_pier_weather_shared',ROOT/'scripts/game/cliff_material_finish.py');B=importlib.util.module_from_spec(spec);spec.loader.exec_module(B)
A,S,N,O,F=B.A,B.S,B.N,B.O,B.F
PROFILE=ROOT/'scripts/game/pier_weathering.json'

def path(p,original):
    v=p['destination']+'/'+p['mapping'][original];return v+'.'+v.rsplit('/',1)[1]

def bind(p,candidate):
    for t in p['targets']:
        c=U.load_object(None,t['component']);c.modify()
        if candidate:
            for i,m in enumerate(t['materials']):
                if m in p['mapping']:c.set_material(i,U.load_asset(path(p,m)))
        else:c.set_editor_property('override_materials',[U.load_asset(m) if m else None for m in t['overrides']])

def verify(p,base):
    now=O.observe(U,N);normal=copy.deepcopy(now)
    for t in p.get('targets',[]):
        row=normal['actors'][t['actor']]['components'][t['component']];old=base['actors'][t['actor']]['components'][t['component']]
        expected=[path(p,m) if m in p['mapping'] else m for m in t['materials']] if p['stage'] in ['PREVIEW','SAVED'] else t['materials']
        S.require(row['materials']==expected,'Exact timber slots with iron retained')
        for k in ['materials','override_materials']:row[k]=old[k]
    S.compare_world(normal,base,N.C);return now

def main(mode,run_id):
    if mode.startswith('MOTION_'):
        return B.B.module('_pier_weather_motion','cliff_material_motion.py').main(mode[7:],run_id,PROFILE,verify)
    S.require(mode in ['INSPECT','BUILD','PREVIEW','REFINE','RESTORE','SAVE','AUDIT','CLOSE','COST_BEACH','COST_CLOSE'] and re.fullmatch('[a-z0-9-]{1,75}',run_id),'Declared pier operation')
    p=S.read(PROFILE);out=Path(p['native_evidence_storage_root'])/run_id;S.require(not out.exists(),'Fresh evidence');out.mkdir(parents=True)
    r=dict(result='FAIL',mode=mode,pid=os.getpid(),AAA_accepted=False)
    try:
        base=json.loads(gzip.decompress((ROOT/p['baseline']/'world-after.json.gz').read_bytes()));pins=S.read(ROOT/p['baseline']/'result.json')['packages'];packages=A.packages();expected=p.get('saved_packages',pins)
        S.require(all(packages.get(k)==v for k,v in expected.items()),'Exact protected packages')
        S.require(all(k.startswith(p['destination'][6:]+'/') for k in set(packages)-set(pins)),'Only declared new pier materials')
        level=U.get_editor_subsystem(U.LevelEditorSubsystem);S.require(N.world(U).get_outermost().get_path_name()==S.MAP and not level.is_in_play_in_editor(),'Production editor without PIE')
        S.require(set(O.dirty_package_names(U))<=({S.MAP} if p['stage']=='PREVIEW' else set()),'Only declared material preview dirty')
        before=verify(p,base);F.world_file(out/'world-before.json.gz',before)
        builder=B.B.module('_pier_weather_builder','build_pier_weathering.py')
        if mode=='INSPECT':
            S.require(p['stage']=='DEFINED','Fresh pier inspection');p['targets']=[]
            for ap,a in before['actors'].items():
                for cp,c in a.get('components',{}).items():
                    if c.get('observable_render_eligible') and any(m in p['mapping'] for m in c.get('materials',[])):
                        p['targets'].append(dict(actor=ap,component=cp,mesh=c['mesh'],materials=c['materials'],overrides=c['override_materials']))
            S.require(len(p['targets'])>=14 and {m for t in p['targets'] for m in t['materials'] if m in p['mapping']}==set(p['mapping']),'Current fixed and moving timber coverage')
            r['inputs']=builder.inspect(p,S,F);r['targets']=p['targets'];p['stage']='INSPECTED';level.editor_set_game_view(True)
        elif mode=='BUILD':
            S.require(p['stage']=='INSPECTED','Inspect before build');r['materials']=builder.main(p,S,F);p['stage']='BUILT'
        elif mode=='PREVIEW':
            S.require(p['stage']=='BUILT','Built candidate');bind(p,True);p['stage']='PREVIEW';level.editor_set_game_view(True)
        elif mode=='REFINE':
            S.require(p['stage']=='PREVIEW','Existing preview');r['materials']=builder.refine(p,S,F)
        elif mode.startswith('COST_'):
            return B.B.module('_pier_weather_cost','cliff_material_cost.py').main(mode[5:].lower(),run_id,p,base,out,verify,lambda name:bind(p,name=='candidate'))
        elif mode=='RESTORE':
            S.require(p['stage']=='PREVIEW','Existing preview');bind(p,False);p['stage']='RESTORED';S.require(level.save_current_level(),'Save restored materials');p['saved_packages']=A.packages()
        elif mode=='SAVE':
            S.require(p['stage']=='PREVIEW' and p.get('visual_improved') and p.get('cost_verified'),'Reviewed and measured timber');S.require(level.save_current_level(),'Save reviewed pier');p.update(stage='SAVED',saved_packages=A.packages(),save_pid=os.getpid())
        elif mode=='AUDIT':
            S.require(p['stage']=='SAVED' and p['save_pid']!=os.getpid(),'Fresh saved scene');level.editor_set_game_view(True);U.SystemLibrary.execute_console_command(N.world(U),'DumpUnbuiltLightInteractions')
        elif mode=='CLOSE':S.require(not O.dirty_package_names(U),'Save or restore before close')
        F.world_file(out/'world-after.json.gz',verify(p,base));after=A.packages()
        S.require(all(after.get(k)==v for k,v in p.get('saved_packages',expected).items()),'Protected content preserved after operation')
        F.write(PROFILE,p)
        r.update(result='PIER_WEATHER_'+mode+'_PASS',packages=after,actors=len(before['actors']),dirty=O.dirty_package_names(U),stage=p['stage'])
        if mode=='CLOSE':U.SystemLibrary.execute_console_command(N.world(U),'QUIT_EDITOR')
    except Exception as e:r.update(error=str(e),traceback=traceback.format_exc())
    F.write(out/'result.json',r);S.require(r['result']!='FAIL',r.get('error','Pier operation failed'));return json.dumps(dict(result=r['result'],receipt=str(out/'result.json'),pid=os.getpid()))
