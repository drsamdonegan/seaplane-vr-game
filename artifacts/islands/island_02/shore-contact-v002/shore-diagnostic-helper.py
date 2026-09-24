"""Fresh shore-contact diagnosis over verified TreeBreeze02."""
from pathlib import Path
import json,gzip,os,copy,traceback
H=Path(__file__).parent;P=H.with_name('tree-breeze-v001');KEY='_island02_shore_contact2'

def main(N,mode,run_id):
 U=N.U;E=U.MaterialEditingLibrary;W=N.module('new_island_water_native');R=N.module('probe_production_water');V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit');ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);observe=lambda:O.observe(U,V);saved=json.loads((P/'saved-manifest.json').read_text());content=N.ROOT/'unreal/SeaplaneVR/Content';s=getattr(U,KEY,None)
 out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False);(out/'executed-helper.py').write_bytes(Path(__file__).read_bytes());r=dict(result='FAIL',mode=mode,pid=os.getpid(),whole_goal_accepted=False)
 def verify():
  assert s and s['pid']==os.getpid();N.clean_world(False);V.C.equal(observe(),s['after'],'Exact current destination world');assert N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1.umap')==saved['map_sha256'];assert N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1_BuiltData.uasset')==saved['built_data_sha256']
 try:
  if mode=='INSPECT':
   assert not s;N.clean_world();world=observe();V.C.equal(world,json.loads(gzip.decompress((P/'world-candidate.json.gz').read_bytes())),'Current TreeBreeze02 world');s=dict(pid=os.getpid(),before=world,after=copy.deepcopy(world),camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view(),groups=[],materials={});setattr(U,KEY,s)
   for actor,a in world['actors'].items():
    if a['label']!='Island02_Continuous69_Diagnostic':continue
    for path,c in a['components'].items():
     if not c.get('mesh'):continue
     s['groups'].append(dict(actor=actor,component=path,label=a['label'],mesh=c['mesh'],materials=c['materials']))
     for src in c['materials']:
      if src in s['materials']:continue
      mi=U.load_asset(src);mat=mi.get_editor_property('parent');sig,graph=W.graph_proof(N,mat);params={}
      for kind in ('scalar','vector','texture'):params[kind]={str(n):R.encode(getattr(E,'get_material_instance_'+kind+'_parameter_value')(mi,n)) for n in getattr(E,'get_'+kind+'_parameter_names')(mi)}
      s['materials'][src]=dict(parent=mat.get_path_name(),signature=sig,graph=graph,parameters=params)
   assert len(s['groups'])==1;N.write(H/'groups.json',s['groups']);N.write(H/'materials.json',s['materials']);(H/'world-before.json.gz').write_bytes(gzip.compress(json.dumps(world).encode(),mtime=0));verify();r.update(result='SHORE_CONTACT_CURRENT_INSPECTED',actors=593,groups=s['groups'],material_count=len(s['materials']));N.write(H/'inspection.json',r)
  else:
   verify()
   if mode.startswith('VIEW_'):
    p=json.loads((H.with_name('massing-v035')/'runtime-config.json').read_text());views=dict(beach_detail=dict(position=[7,225,3.4],target=[-23,234,2]),contact_close=dict(position=[-25,232,2.7],target=[-25,235,2]),stone_close=dict(position=[35,213,1.05],target=[37,217,-1]),reef_broad=dict(position=[-4,181,14],target=[30,217,-1]),arch_water=dict(position=[5,180,1.5],target=[0,60,4]));p['review_cameras_local_m']=views;name={'VIEW_BEACH':'beach_detail','VIEW_CONTACT':'contact_close','VIEW_STONE':'stone_close','VIEW_BROAD':'reef_broad','VIEW_ARCH':'arch_water'}[mode];r.update(N.capture_view(p,out,name));r.update(camera=views[name])
   elif mode=='CLOSE':
    N.clean_world();ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);r.update(result='SHORE_CONTACT_CLOSED');N.write(out/'result.json',r);U.SystemLibrary.execute_console_command(ed.get_editor_world(),'QUIT_EDITOR');return json.dumps(r)
   else:raise ValueError(mode)
  N.write(out/'result.json',r);return json.dumps(r)
 except Exception:r['error']=traceback.format_exc();N.write(out/'result.json',r);raise
