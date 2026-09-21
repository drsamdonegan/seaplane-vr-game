"""Review compact shrub meshes, optionally with the fifty ledge translations."""
from pathlib import Path
import json,gzip,re,os,traceback,copy,runpy,math,array,hashlib
H=Path(__file__).parent;P=H.with_name('shrub-detail-delivery-v001');KEY='_island02_compact_shrub1'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def norm(w):return json.loads(re.sub(r'0x[0-9A-Fa-f]+','ADDR',json.dumps(w)))
def main(N,mode,run_id):
 U=N.U;V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit');observe=lambda:norm(O.observe(U,V));ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);s=getattr(U,KEY,None)
 assert read(N.ROOT/'gates/mcp/aaa107-compact-shrub-1/editor-process.json')['pid']==os.getpid()
 if mode in ('MOTION_STATUS','MOTION_CANCEL'):
  assert s and s.get('motion',{}).get('run_id')==run_id
  if mode=='MOTION_CANCEL' and s['motion']['active']:s['motion']['finish']('Explicit cancellation')
  return json.dumps(s['motion']['record'])
 assert not s or not s.get('motion',{}).get('active');out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False);(out/'executed-helper.py').write_bytes(Path(__file__).read_bytes());r=dict(result='FAIL',mode=mode,pid=os.getpid(),whole_goal_accepted=False);manifest=read(H.with_name('ledge-grouping-v001')/'source-manifest.json');rows=manifest['placements'];assert len(rows)==50
 groups={}
 for row in rows:groups.setdefault(row['component'],{})[row['index']]=row
 def verify():
  N.clean_world(False);assert not U.EditorLoadingAndSavingUtils.get_dirty_content_packages();w=observe()
  if s['selected']:
   for a,actor in w['actors'].items():
    for cp,c in actor['components'].items():
     if cp not in groups:continue
     before=s['before']['actors'][a]['components'][cp]
     index=before['mesh'].split('.')[-1][-2:];assert c['mesh']==read(H/('native-import-'+index+'.json'))['mesh'];c['mesh']=before['mesh']
     for i,(actual,old) in enumerate(zip(c['instance_local_transforms'],before['instance_local_transforms'])):
      expected=old[:]
      if s.get('grouped') and i in groups[cp]:
       x,y,z=groups[cp][i]['local_after'];expected[:3]=[234000+100*(.8*x+.6*y),312000+100*(-.6*x+.8*y),z*100]
      assert max(abs(x-y) for x,y in zip(actual,expected))<2e-9,(cp,i,actual,expected)
     c['instance_local_transforms']=before['instance_local_transforms'];c['instance_transforms_sha256']=before['instance_transforms_sha256']
  V.C.equal(w,s['before'],'Only three compact mesh references and optional fifty specified translations');assert N.sha(N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap')==read(P/'production-manifest.json')['map_sha256']
  for cp in groups:
   c=U.find_object(None,cp);assert c.get_collision_enabled()==U.CollisionEnabled.NO_COLLISION and abs(c.get_lod_distance_scale()-.2)<1e-7 and c.get_editor_property('forced_lod_model')==0
 def select(enabled,grouped=False):
  camera=ed.get_level_viewport_camera_info();game=level.editor_get_game_view()
  assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);s.update(selected=False,grouped=False);verify()
  if enabled:
   assert N.sha(H/'CompactShrubs01.blend')==read(H/'manifest.json')['blend_sha256']
   for cp in groups:
    c=U.find_object(None,cp);index=c.static_mesh.get_name()[-2:];assert read(H/('native-verification-'+index+'.json'))['result']=='COMPACT_SOURCE_NATIVE_PASS';mesh=U.load_asset(read(H/('native-import-'+index+'.json'))['mesh']);c.get_owner().modify();c.modify();assert c.set_static_mesh(mesh)
   if grouped:
    for row in rows:
     c=U.find_object(None,row['component']);x,y,z=row['local_after'];t=c.get_instance_transform(row['index'],False);t.translation=U.Vector(234000+100*(.8*x+.6*y),312000+100*(-.6*x+.8*y),z*100);assert c.update_instance_transform(row['index'],t,False,True,True)
  s.update(selected=enabled,grouped=grouped);verify();s['after']=observe();ed.set_level_viewport_camera_info(*camera);level.editor_set_game_view(game)
 try:
  if mode=='OPEN':
   assert not s;N.clean_world();w=observe();V.C.equal(w,norm(json.loads(gzip.decompress((P/'production-world.json.gz').read_bytes()))),'Fresh saved world exact');s=dict(before=w,after=w,selected=False,camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view());setattr(U,KEY,s);r.update(result='COMPACT_BASELINE_INSPECTED',actors=len(w['actors']));N.write(H/'inspection.json',r)
  else:
   assert s;verify()
   if mode in ('SELECT','GROUP'):
    select(True,mode=='GROUP');r.update(result='COMPACT_SHRUB_PREVIEW_SELECTED',relocated=50 if s['grouped'] else 0,mesh_instances=420);(H/'preview-world.json.gz').write_bytes(gzip.compress(json.dumps(s['after']).encode(),mtime=0))
   elif mode.startswith('IMPORT_'):r.update(runpy.run_path(str(H/'native-import.py'))['main'](N,mode[-2:],out))
   elif mode=='RESTORE':select(False);r.update(result='LEDGE_GROUP_PRODUCTION_RESTORED')
   elif mode.startswith('VIEW_'):
    name=mode.removeprefix('VIEW_').lower();p=read(H.with_name('massing-v035')/'runtime-config.json');p['review_cameras_local_m']=read(H/'views.json');r.update(N.capture_view(p,out,name))
   elif mode=='CONTACT':
    assert s['selected'] and s['grouped'];actors=U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors();terrain=next(a for a in actors if a.get_actor_label()=='Island02_Continuous69_Diagnostic');ignore=[a for a in actors if a!=terrain];probe=N.module('probe_journey_spawn');proof=[]
    for row in rows:
     c=U.find_object(None,row['component']);pos=c.get_instance_transform(row['index'],True).translation;hit=probe.hit_record(U,U.SystemLibrary.line_trace_single_by_profile(ed.get_editor_world(),U.Vector(pos.x,pos.y,15000),U.Vector(pos.x,pos.y,-1500),U.Name('PhysicsActor'),True,ignore,U.DrawDebugTrace.NONE,False));assert hit['blocking_hit'];err=abs(hit['impact_point_cm'][2]/100-row['ground_m']);assert err<.002;proof.append(dict(component=row['component'],index=row['index'],ground_error_m=err,hit=hit))
    N.write(H/'native-contact.json',dict(result='SOURCE_NATIVE_CENTRE_CONTACT_PASS',rows=proof,maximum_ground_error_m=max(p['ground_error_m'] for p in proof),scope='Fifty terrain centre rays agree with source. Source foundation vertices checked separately; not collision sweep/WPO containment.'));r.update(result='SOURCE_NATIVE_CENTRE_CONTACT_PASS',relocated=50)
   elif mode=='TIMING_START':
    grouped=s.get('grouped',False)
    return runpy.run_path(str(H/'perf.py'))['start'](N,s,out,run_id,observe,lambda enabled:select(enabled,enabled and grouped),True)
   elif mode=='MOTION_START_WALL':
    assert s['selected'];s['motion_kind']='wall';return runpy.run_path(str(H/'motion.py'))['start'](N,s,out,run_id,observe)
   elif mode=='FRESH':
    sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem);R=N.module('probe_production_water');stable=lambda v:re.sub(r'0x[0-9A-Fa-f]+','ADDR',R.encode(v));proof=[]
    for index in ('00','01','02'):
     rec=read(H/('native-import-'+index+'.json'));m=U.load_asset(rec['mesh']);meta=rec['metadata_before'];assert m.get_num_lods()==4
     assert N.sha(N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Islands/Island02/CompactShrubs_V1Trial'/('SM_Island02_CompactShrubs01_'+index+'.uasset'))==rec['asset_sha256']
     assert stable(m.get_bounds())==rec['bounds_after'];assert list(sub.get_lod_screen_sizes(m))==meta['screens'];assert [stable(sub.get_lod_build_settings(m,i)) for i in range(4)]==meta['build'];assert [m.get_material(i).get_path_name() for i in range(3)]==meta['materials']
     for lod in rec['lods']:
      for section in lod['sections']:
       i=section['section'];data=U.ProceduralMeshLibrary.get_section_from_static_mesh(m,lod['lod'],i);assert sub.get_lod_material_slot(m,lod['lod'],i)==section['slot']
       for key,typ,values in [('positions','f',(x for p in data[0] for x in (p.x,p.y,p.z))),('normals','f',(x for p in data[2] for x in (p.x,p.y,p.z))),('uvs','f',(x for p in data[3] for x in (p.x,p.y))),('indices','I',data[1])]:assert hashlib.sha256(array.array(typ,values).tobytes()).hexdigest()==section['files'][key]['sha256']
     proof.append(dict(mesh=rec['mesh'],all_lod_buffers_exact=True))
    custom=[]
    for cp in groups:
     c=U.find_object(None,cp);values=list(c.get_editor_property('per_instance_sm_custom_data'));assert all(v==0 for v in values);custom.append(dict(component=cp,values=len(values),all_zero=True))
    r.update(result='COMPACT_ASSETS_FRESH_VERIFIED',meshes=proof,custom_data=custom);N.write(H/'fresh-native-verification.json',r)
   elif mode=='CLOSE':
    select(False);N.clean_world();ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);r['result']='COMPACT_RESTORED_CLOSED';N.write(out/'result.json',r);U.SystemLibrary.execute_console_command(ed.get_editor_world(),'QUIT_EDITOR');return json.dumps(r)
   else:raise ValueError(mode)
  verify();N.write(out/'result.json',r);return json.dumps(r)
 except Exception:r['error']=traceback.format_exc();N.write(out/'result.json',r);raise
