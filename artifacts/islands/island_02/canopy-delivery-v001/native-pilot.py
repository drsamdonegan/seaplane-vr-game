"""Deliver verified rooted canopy additions and mature distant LOD policy via serial MCP."""
from pathlib import Path
import json,gzip,os,traceback,runpy,copy
H=Path(__file__).parent;C=H.with_name('canopy-fill-v001');F=H.with_name('foliage-edge-v001');KEY='_island02_canopy_delivery1'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def world(p):return json.loads(gzip.decompress(p.read_bytes()))
def main(N,mode,run_id):
 U=N.U;V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit');ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);observe=lambda:O.observe(U,V);s=getattr(U,KEY,None);content=N.ROOT/'unreal/SeaplaneVR/Content';mapfile=content/'SeaplaneVR/Maps/L_IslandJourney_V1.umap';proof=read(H/'baseline.json')['saved'];source=read(H/'source-manifest.json')
 if mode in ('MOTION_STATUS','MOTION_CANCEL'):
  assert s and s.get('motion',{}).get('run_id')==run_id
  if mode.endswith('CANCEL') and s['motion']['active']:s['motion']['finish']('Explicit cancellation')
  return json.dumps(s['motion']['record'])
 assert not s or not s.get('motion',{}).get('active')
 assert sum(read(f)['pid']==os.getpid() for f in (N.ROOT/'gates/mcp').glob('aaa66-canopy-delivery-native-*/editor-process.json'))==1
 out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False);(out/'executed-helper.py').write_bytes(Path(__file__).read_bytes());r=dict(result='FAIL',pid=os.getpid(),mode=mode,whole_goal_accepted=False)
 def cv():return {k:U.SystemLibrary.get_console_variable_int_value(k) for k in ('foliage.DitheredLOD','foliage.ForceLOD','r.AntiAliasingMethod','r.MSAACount')}
 def verify():
  N.clean_world(False);V.C.equal(observe(),s['after'],'Exact scoped canopy delivery world');assert cv()==dict(zip(('foliage.DitheredLOD','foliage.ForceLOD','r.AntiAliasingMethod','r.MSAACount'),(1,-1,3,4)));assert N.sha(mapfile)==s.get('saved_map_sha',proof['map_sha256']);assert N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1_BuiltData.uasset')==proof['built_data_sha256']
 def assets():
  assert N.sha(Path(source['source']))==source['source_sha256'];assert read(F/'fresh-2424.json')['result']=='FOLIAGE_EDGE_FRESH_VERIFIED';sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem);packages={}
  for name,digest in read(F/'trial-manifest.json')['packages'].items():
   path='SeaplaneVR/Islands/Island02/FoliageEdge_V1Trial/'+name;assert N.sha(content/path)==digest;packages[path]=digest
  for src,row in read(F/'mid-prepared.json').items():
   mesh=U.load_asset(row['candidate']);assert list(sub.get_lod_screen_sizes(mesh))==row['screens_after'];assert [mesh.get_num_triangles(i) for i in range(4)]==row['triangles'];assert [mesh.get_material(i) for i in range(4)]==[U.load_asset(src).get_material(i) for i in range(4)]
  return packages
 try:
  if mode in ('INSPECT','LOAD_SAVED'):
   assert not s;N.clean_world();w=observe();s=dict(pid=os.getpid(),before=world(H/'world-baseline.json.gz'),after=w,applied=False,saved=False,camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view());setattr(U,KEY,s)
   if mode=='INSPECT':V.C.equal(w,s['before'],'Exact AAA63 production world')
   else:
    saved=read(H/'saved-candidate.json');assert saved['pid']!=os.getpid();s.update(saved=True,applied=True,saved_map_sha=saved['map_sha256']);V.C.equal(w,world(H/'world-candidate.json.gz'),'Fresh saved canopy production');V.C.equal(w,world(H/'world-expected.json.gz'),'Reviewed trial and saved production exact');saved.update(result='CANOPY_DELIVERY_FRESH_EDITOR_VERIFIED',save_pid=saved['pid'],pid=os.getpid());N.write(H/'saved-manifest.json',saved)
   verify();r.update(result='CANOPY_DELIVERY_INSPECTED',packages=len(assets()),actors=594,saved=s['saved']);N.write(H/('inspection-'+str(os.getpid())+'.json'),r)
  else:
   assert s and s['pid']==os.getpid();verify()
   if mode=='APPLY':
    assert not s['applied'];assets();p=read(H.with_name('massing-v035')/'runtime-config.json');by={}
    for row in source['placements']:by.setdefault(row['component'],[]).append(row)
    for component,rows in by.items():
     c=U.find_object(None,component);assert c.static_mesh.get_path_name()==rows[0]['mesh'];c.get_owner().modify();c.modify();start=c.get_instance_count();transforms=[U.Transform(N.local_world(p,row['location_m']),U.Rotator(pitch=0,yaw=p['world_transform']['yaw_deg']+row['yaw_deg'],roll=0),U.Vector(*row['scale'])) for row in rows];ids=c.add_instances(transforms,True,True,False);assert list(ids)==list(range(start,start+len(rows)));assert c.get_editor_property('num_custom_data_floats')==2
     for offset,row in enumerate(rows):
      for j,key in enumerate(('root_width_delta','root_depth_local_cm')):assert c.set_custom_data_value(start+offset,j,row[key],offset==len(rows)-1 and j==1)
    trial=read(F/'trial-manifest.json')['map'];copies=read(F/'mid-prepared.json')
    for g in read(F/'groups.json'):
     if 'small_tree' in g['label']:continue
     path=g['component'].replace(trial,N.MAP).replace('/Game/SeaplaneVR/Islands/Island02/CanopyFill_V1Trial/L_CanopyFill02',N.MAP).replace('.L_CanopyFill02:', '.L_IslandJourney_V1:');c=U.find_object(None,path);assert c.static_mesh.get_path_name()==g['mesh'];c.get_owner().modify();c.modify();c.set_static_mesh(U.load_asset(copies[g['mesh']]['candidate']))
    s.update(applied=True,after=world(H/'world-expected.json.gz'));verify();r.update(result='CANOPY_DELIVERY_APPLIED_UNSAVED',added=175,mesh_bindings=18,plants=1337)
   elif mode=='MOTION_APPROACH':
    s.update(review_name='approach',review_config=read(H/'motion-configs.json')['approach']);return runpy.run_path(str(C/'motion.py'))['start'](N,s,out,run_id,observe)
   elif mode=='VIEW_AERIAL':
    p=read(H.with_name('massing-v035')/'runtime-config.json');p['review_cameras_local_m']=dict(aerial=dict(position=[0,345,125],target=[0,165,20]));r.update(N.capture_view(p,out,'aerial'))
   elif mode=='SAVE':
    assert s['applied'] and not s['saved'];assert read(H/'visual-review.json')['decision']=='deliver_retained_canopy';packages=assets();backup=H/'JourneyBeforeCanopyDelivery.umap.rollback';assert not backup.exists();backup.write_bytes(mapfile.read_bytes());assert N.sha(backup)==proof['map_sha256'];assert level.save_current_level();s.update(saved=True,saved_map_sha=N.sha(mapfile));assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);verify();N.clean_world();saved=copy.deepcopy(proof);saved.update(result='CANOPY_DELIVERY_SAVED_REOPEN_REQUIRED',pid=os.getpid(),map_sha256=s['saved_map_sha'],prior_map_sha256=proof['map_sha256'],new_packages=packages,canopy_source=source['source'],canopy_source_sha256=source['source_sha256'],plants=1337,added_plants=175,changed_mesh_bindings=18);N.write(H/'saved-candidate.json',saved);(H/'world-candidate.json.gz').write_bytes(gzip.compress(json.dumps(observe()).encode(),mtime=0));r.update(result=saved['result'],map_sha256=saved['map_sha256'])
   elif mode=='RESTORE':
    assert not s['saved'];assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);s.update(applied=False,after=s['before']);verify();r['result']='CANOPY_DELIVERY_RESTORED'
   elif mode=='CLOSE':
    assert s['saved'] or not s['applied'];verify();N.clean_world();ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);r['result']='CANOPY_DELIVERY_CLOSED';N.write(out/'result.json',r);U.SystemLibrary.execute_console_command(ed.get_editor_world(),'QUIT_EDITOR');return json.dumps(r)
   else:raise ValueError(mode)
   verify()
  N.write(out/'result.json',r);return json.dumps(r)
 except Exception:r['error']=traceback.format_exc();N.write(out/'result.json',r);raise
