"""Serial material-only attribution on the accepted coast; no production save."""
from pathlib import Path
import json,gzip,re,os,copy,traceback,runpy
H=Path(__file__).parent;P=H.with_name('coastal-boulders-v001');KEY='_island02_substrate1'
DEST='/Game/SeaplaneVR/Islands/Island02/SubstrateLight_V1Trial'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def norm(w):return json.loads(re.sub(r'0x[0-9A-Fa-f]+','ADDR',json.dumps(w)))
def main(N,mode,run_id):
 U=N.U;V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit');W=N.module('new_island_water_native');E=U.MaterialEditingLibrary;ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);observe=lambda:O.observe(U,V);s=getattr(U,KEY,None)
 assert read(N.ROOT/'gates/mcp/aaa88-substrate-native-1/editor-process.json')['pid']==os.getpid()
 out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False);(out/'executed-helper.py').write_bytes(Path(__file__).read_bytes());r=dict(result='FAIL',mode=mode,pid=os.getpid(),whole_goal_accepted=False)
 def verify():
  N.clean_world(False);V.C.equal(norm(observe()),norm(s['after']),'Only declared transient rock override');assert N.sha(N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap')==read(P/'production-manifest.json')['map_sha256']
 try:
  if mode=='OPEN':
   assert not s;N.clean_world();actual=observe();V.C.equal(norm(actual),norm(json.loads(gzip.decompress((P/'production-world.json.gz').read_bytes()))),'Canonical AAA85 exact')
   actor=next(a for a in actual['actors'].values() if a['label']=='Island02_Continuous69_Diagnostic');cp=next(k for k,c in actor['components'].items() if c.get('mesh'));c=U.find_object(None,cp);mi=c.get_material(0);parent=mi.get_editor_property('parent');sig,graph=W.graph_proof(N,parent)
   s=dict(pid=os.getpid(),before=actual,after=copy.deepcopy(actual),camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view(),component=cp,source=mi.get_path_name(),parent=parent.get_path_name(),signature=sig,selected='Original');setattr(U,KEY,s)
   N.write(H/'inspection.json',dict(source=s['source'],parent=s['parent'],signature=sig,graph=graph,component=actor));r.update(result='SUBSTRATE_OPENED',source=s['source'],parent=s['parent'],signature=sig,actors=len(actual['actors']))
  else:
   assert s and s['pid']==os.getpid();verify();c=U.find_object(None,s['component']);row=s['after']['actors'][c.get_owner().get_path_name()]['components'][s['component']];before=s['before']['actors'][c.get_owner().get_path_name()]['components'][s['component']]
   if mode.startswith('BED_'):
    label=mode.removeprefix('BED_');assert label in ('ROCK','RESTORE');assert s['selected']=='Original';paths=list(before['override_materials']);materials=list(before['materials'])
    if label=='ROCK':paths[3]=before['materials'][0];materials[3]=before['materials'][0]
    c.set_editor_property('override_materials',[U.load_asset(p) if p else None for p in paths]);row['override_materials']=paths;row['materials']=materials;r.update(result='BED_SLOT_DIAGNOSTIC',label=label)
   elif mode=='WATER_PREPARE':r.update(runpy.run_path(str(H/'water-study.py'))['prepare'](N))
   elif mode.startswith('WATER_'):
    variant=mode.removeprefix('WATER_');assert variant in ('SELECT','RESTORE');a=next(a for a in s['before']['actors'].values() if a['label']=='GEN_Sea');cp=next(k for k,v in a['components'].items() if v.get('mesh'));wc=U.find_object(None,cp);wb=s['before']['actors'][wc.get_owner().get_path_name()]['components'][cp];wr=s['after']['actors'][wc.get_owner().get_path_name()]['components'][cp];paths=wb['override_materials'] if variant=='RESTORE' else [read(H/'water-material.json')['material']];wc.set_editor_property('override_materials',[U.load_asset(p) if p else None for p in paths]);wr['override_materials']=paths;wr['materials']=wb['materials'] if variant=='RESTORE' else paths;r.update(result='TRANSIENT_WATER_SELECTED',variant=variant)
   elif mode.startswith('PREPARE_'):
    variant=mode.removeprefix('PREPARE_');assert variant in ('WET','HALF');source=U.load_asset(s['parent']);sig,original=W.graph_proof(N,source);assert sig==s['signature'];matches=[n for n in original['nodes'] if 'exp(-d/float3(220,650,1100))' in n.get('properties',{}).get('code','')];assert len(matches)==1;node=matches[0];oldcode=node['properties']['code'];code=oldcode.replace('*exp(-d/float3(220,650,1100))','' if variant=='WET' else '*exp(-d/float3(440,1300,2200))')
    path=DEST+'/M_Substrate'+variant;assert not U.EditorAssetLibrary.does_asset_exist(path);parent=U.EditorAssetLibrary.duplicate_asset(source.get_path_name(),path);nodes={n.get_name():n for n in E.get_material_expressions(parent)};nodes[node['node'].split(':')[-1]].set_editor_property('code',code)
    new_sig,graph=W.graph_proof(N,parent);expected=json.loads(json.dumps(original).replace(source.get_path_name(),parent.get_path_name()));next(n for n in expected['nodes'] if n['node'].split(':')[-1]==node['node'].split(':')[-1])['properties']['code']=code;V.C.equal(graph,expected,'Only submerged absorption code changes');errors=E.recompile_material(parent);assert errors is not None and not list(errors),str(errors);assert U.EditorAssetLibrary.save_loaded_asset(parent,False)
    mi=U.EditorAssetLibrary.duplicate_asset(s['source'],DEST+'/MI_Substrate'+variant);assert mi;E.set_material_instance_parent(mi,parent);E.update_material_instance(mi);assert U.EditorAssetLibrary.save_loaded_asset(mi,False)
    proof=dict(variant=variant,material=mi.get_path_name(),parent=parent.get_path_name(),signature=new_sig,graph=graph,source_signature=sig,old_code=oldcode,code=code,compile_errors=list(errors),dry_invariant='d=max(-P.z,0): wet=1 and exponential=1 at/above water. All other nodes exact.');N.write(H/('material-'+variant+'.json'),proof);r.update(result='SUBSTRATE_TRIAL_SAVED_UNASSIGNED',variant=variant,signature=new_sig)
   elif mode.startswith('FIELD_'):
    variant=mode.removeprefix('FIELD_');paths=list(before['override_materials']);materials=list(before['materials'])
    if variant!='RESTORE':
     proof=read(H/('material-'+variant+'.json'));assert W.graph_proof(N,U.load_asset(proof['parent']))[0]==proof['signature'];paths=list(before['override_materials']);paths.extend([None]*max(0,1-len(paths)));paths[0]=proof['material'];materials[0]=proof['material']
    c.set_editor_property('override_materials',[U.load_asset(p) if p else None for p in paths]);row['override_materials']=paths;row['materials']=materials;s['selected']='Original' if variant=='RESTORE' else variant;r.update(result='SUBSTRATE_TRANSIENT_SELECTED',variant=s['selected'])
   elif mode.startswith('VIEW_'):
    name=mode.removeprefix('VIEW_').lower();p=read(H.with_name('massing-v035')/'runtime-config.json');p['review_cameras_local_m']=read(N.ROOT/'scripts/game/new_island_art_views.json')['views'];p['review_cameras_local_m'].update(read(H/'views.json'));r.update(N.capture_view(p,out,name));r['selected']=s['selected']
   elif mode=='CLOSE':
    assert s['selected']=='Original';V.C.equal(norm(s['after']),norm(s['before']),'Full world restored');assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);verify();N.clean_world();ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);r['result']='SUBSTRATE_RESTORED_CLOSED';N.write(out/'result.json',r);U.SystemLibrary.execute_console_command(ed.get_editor_world(),'QUIT_EDITOR');return json.dumps(r)
   else:raise ValueError(mode)
  verify();N.write(out/'result.json',r);return json.dumps(r)
 except Exception:r['error']=traceback.format_exc();N.write(out/'result.json',r);raise
