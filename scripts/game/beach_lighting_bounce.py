"""One temporary EF8 lower-hemisphere comparison; no asset saves."""
from pathlib import Path
import importlib.util,json,os,re,copy,traceback
import unreal as U
ROOT=Path(__file__).resolve().parents[2]
def module(n,p):
 s=importlib.util.spec_from_file_location(n,ROOT/p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def main(mode,run_id):
 L=module('_bounce_lighting','scripts/game/environment_lighting_finish.py');N=module('_bounce_nav','scripts/game/make_navigation_scene.py');O=module('_bounce_world','scripts/game/assign_production_cockpit.py')
 L.require(mode in ['BOUNCE_PREVIEW','BOUNCE_RESTORE','READ_UNLIT','READ_LIT'] and re.fullmatch('[a-z0-9-]{1,70}',run_id),'Scoped comparison required')
 out=ROOT/'gates/mcp'/run_id;L.require(not out.exists(),'Preserve receipts');out.mkdir(parents=True)
 baseline=L.read(ROOT/'gates/mcp/beach-lighting-inspect-1/result.json');r=dict(result='FAIL',mode=mode,pid=os.getpid(),saved=False)
 try:
  level=U.get_editor_subsystem(U.LevelEditorSubsystem);L.require(not level.is_in_play_in_editor() and N.world(U).get_outermost().get_path_name()==L.MAP,'Production editor required')
  L.require(baseline['pid']==os.getpid(),'Same inspected editor required')
  r['before']=L.inspect();r['world_before']=O.observe(U,N)
  if mode=='BOUNCE_PREVIEW':
   L.require(not O.dirty_package_names(U),'Clean baseline required');N.C.equal(baseline['after'],r['before'],'Inspected lighting unchanged');N.C.equal(baseline['world_after'],r['world_before'],'Inspected world unchanged')
   actor=next(a for a in U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors() if a.get_actor_label()=='Sky');sky=actor.get_component_by_class(U.SkyLightComponent)
   actor.modify();sky.modify();sky.set_editor_property('lower_hemisphere_color',U.LinearColor(.15,.13,.10,1));sky.recapture_sky();level.editor_set_game_view(True)
  elif mode=='BOUNCE_RESTORE':
   L.require(U.EditorLoadingAndSavingUtils.load_map(L.MAP),'Reload saved map failed');level.editor_set_game_view(False)
  else:
   L.require(not O.dirty_package_names(U),'Clean diagnostic required')
   U.SystemLibrary.execute_console_command(N.world(U),'viewmode unlit' if mode=='READ_UNLIT' else 'viewmode lit');level.editor_set_game_view(mode=='READ_UNLIT')
  r['after']=L.inspect();r['world_after']=O.observe(U,N)
  expected=copy.deepcopy(baseline['after'])
  if mode=='BOUNCE_PREVIEW':expected['sky']['lower_hemisphere_color']=r['after']['sky']['lower_hemisphere_color'];L.require(max(abs(a-b) for a,b in zip(expected['sky']['lower_hemisphere_color'],[.15,.13,.10,1]))<1e-6,'Fill readback differs')
  N.C.equal(expected,r['after'],'Only lower-hemisphere colour may change')
  N.C.equal(baseline['world_after'],r['world_after'],'No observed actor transform/material changes')
  r['dirty']=O.dirty_package_names(U);L.require(set(r['dirty'])<=({L.MAP} if mode=='BOUNCE_PREVIEW' else set()),'Unexpected dirty packages')
  r.update(result='BEACH_LIGHTING_'+mode+'_PASS',EF8_visual_cycles_used=2,AAA_accepted=False)
 except Exception as e:r.update(error=str(e),traceback=traceback.format_exc())
 (out/'result.json').write_text(json.dumps(r,indent=2,default=str)+'\n');L.require(r['result']!='FAIL',r.get('error','Comparison failed'))
 return json.dumps(dict(result=r['result'],receipt=str(out/'result.json')))
