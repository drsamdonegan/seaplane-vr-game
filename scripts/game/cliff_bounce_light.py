"""Serial Unreal MCP: bounded global ground-bounce approximation for the cliff recesses."""
from pathlib import Path
import copy,gzip,json,os,re,traceback,importlib.util
import unreal as U
ROOT=Path(__file__).resolve().parents[2]
spec=importlib.util.spec_from_file_location('_bounce_binding',ROOT/'scripts/game/cliff_material_finish.py');B=importlib.util.module_from_spec(spec);spec.loader.exec_module(B)
A,S,N,O,F=B.A,B.S,B.N,B.O,B.F
PROFILE=ROOT/'scripts/game/cliff_bounce_light.json'

def main(mode,run_id):
    S.require(mode in ['INSPECT','PREVIEW','RESTORE','SAVE','AUDIT','CLOSE'] and re.fullmatch('cliff-bounce-[a-z0-9-]{1,60}',run_id),'Bounded ground-bounce operation')
    out=ROOT/'gates/mcp'/run_id;S.require(not out.exists(),'Preserve evidence');out.mkdir(parents=True)
    r=dict(result='FAIL',pid=os.getpid(),mode=mode,AAA_accepted=False)
    try:
        p=S.read(PROFILE);base=ROOT/p['baseline'];baseline=json.loads(gzip.decompress((base/'world-after.json.gz').read_bytes()))
        pins=p.get('saved_packages',S.read(base/'result.json')['packages']);S.require(A.packages()==pins,'Exact protected asset set')
        level=U.get_editor_subsystem(U.LevelEditorSubsystem)
        S.require(N.world(U).get_outermost().get_path_name()==S.MAP and not level.is_in_play_in_editor(),'Production editor, no PIE')
        S.require(set(O.dirty_package_names(U))<=({S.MAP} if p['stage']=='PREVIEW' else set()),'Only owned lighting preview dirt')
        before=O.observe(U,N);S.compare_world(before,baseline,N.C);F.world_file(out/'world-before.json.gz',before)
        L=F.module('_bounce_global_lighting','environment_lighting_finish.py');lighting=L.inspect();sky=U.load_object(None,p['component'])
        S.require(isinstance(sky,U.SkyLightComponent),'Inspected global skylight')
        expected=p['colour'] if p['stage'] in ['PREVIEW','SAVED'] else [0,0,0,1]
        S.require(max(abs(x-y) for x,y in zip(lighting['sky']['lower_hemisphere_color'],expected))<1e-6,'Known lower hemisphere colour')
        S.require(lighting['sky']['lower_hemisphere_is_black'] and lighting['sky']['intensity']==1 and not lighting['sky']['real_time_capture'],'Original sky calibration')
        if mode=='INSPECT':
            S.require(p['stage']=='DEFINED','Inspect before editing');p.update(stage='INSPECTED',lighting=lighting);r['lighting']=lighting
        else:
            normal=copy.deepcopy(lighting);normal['sky']['lower_hemisphere_color']=p['lighting']['sky']['lower_hemisphere_color'];S.require(normal==p['lighting'],'Only the declared hemisphere colour may differ')
        if mode=='PREVIEW':
            S.require(p['stage']=='INSPECTED','Inspected lighting only');sky.modify();sky.set_editor_property('lower_hemisphere_color',U.LinearColor(*p['colour']));sky.recapture_sky();p['stage']='PREVIEW'
        elif mode=='RESTORE':
            S.require(p['stage']=='PREVIEW','Only owned preview');sky.modify();sky.set_editor_property('lower_hemisphere_color',U.LinearColor(0,0,0,1));sky.recapture_sky()
            S.require(level.save_current_level(),'Restore saved lighting');p.update(stage='RESTORED',saved_packages=A.packages())
        elif mode=='SAVE':
            S.require(p['stage']=='PREVIEW' and p.get('visual_improved'),'Reviewed global lighting required');S.require(level.save_current_level(),'Explicit lighting save');p.update(stage='SAVED',save_pid=os.getpid(),saved_packages=A.packages())
        elif mode=='AUDIT':
            S.require(p['stage']=='SAVED' and p['save_pid']!=os.getpid(),'Fresh saved skylight required');U.log('CLIFF_BOUNCE_VALIDITY_BEGIN '+run_id);U.SystemLibrary.execute_console_command(N.world(U),'DumpUnbuiltLightInteractions');U.log('CLIFF_BOUNCE_VALIDITY_END '+run_id)
        elif mode=='CLOSE':S.require(not O.dirty_package_names(U),'Clean editor before close')
        level.editor_set_game_view(True)
        after=O.observe(U,N);S.compare_world(after,baseline,N.C);F.world_file(out/'world-after.json.gz',after)
        r['lighting_after']=L.inspect();normal=copy.deepcopy(r['lighting_after']);normal['sky']['lower_hemisphere_color']=p['lighting']['sky']['lower_hemisphere_color'];S.require(normal==p['lighting'],'All other global lighting, post, fog and material settings unchanged')
        packages=A.packages()
        S.require(all(packages.get(k)==v for k,v in pins.items() if k!='SeaplaneVR/Maps/L_IslandJourney_V1.umap'),'Every non-map package unchanged')
        r.update(result='CLIFF_BOUNCE_'+mode+'_PASS',stage=p['stage'],packages=packages,dirty=O.dirty_package_names(U));F.write(PROFILE,p)
        if mode=='CLOSE':U.SystemLibrary.execute_console_command(N.world(U),'QUIT_EDITOR')
    except Exception as e:r.update(error=str(e),traceback=traceback.format_exc())
    F.write(out/'result.json',r);S.require(r['result']!='FAIL',r.get('error','Bounce operation failed'))
    return json.dumps(dict(result=r['result'],pid=os.getpid(),receipt=str(out/'result.json')))
