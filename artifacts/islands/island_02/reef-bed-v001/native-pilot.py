"""Append source-verified limestone instances to four inspected existing HISM groups."""
from pathlib import Path
import json,gzip,copy,os,runpy,traceback
H=Path(__file__).parent;KEY='_island02_reef_bed1'

def main(N,mode,run_id):
 U=N.U;V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit');F=N.module('place_foliage_rollout');W=N.module('new_island_water_native');ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);observe=lambda:O.observe(U,V);proof=json.loads((H/'baseline.json').read_text())['saved'];content=N.ROOT/'unreal/SeaplaneVR/Content';s=getattr(U,KEY,None);owners=[json.loads(p.read_text(encoding='utf-8-sig')) for p in (N.ROOT/'gates/mcp').glob('aaa46-reef-bed-*/editor-process.json')];assert sum(o['pid']==os.getpid() for o in owners)==1
 if mode in ('MOTION_STATUS','MOTION_CANCEL'):
  assert s and s.get('motion',{}).get('run_id')==run_id
  if mode.endswith('_CANCEL') and s['motion']['active']:s['motion']['finish']('Explicit cancellation')
  return json.dumps(s['motion']['record'])
 assert not s or not s.get('motion',{}).get('active')
 out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False);(out/'executed-helper.py').write_bytes(Path(__file__).read_bytes());r=dict(result='FAIL',pid=os.getpid(),mode=mode,whole_goal_accepted=False)
 def verify():
  N.clean_world(False);V.C.equal(observe(),s['after'],'Only four verified HISM tails may change');assert N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1.umap')==s.get('saved_map_sha',proof['map_sha256']);assert N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1_BuiltData.uasset')==proof['built_data_sha256'];assert W.graph_proof(N,U.load_asset(proof['parent']))[0]==proof['signature']
 def poses():
  source=json.loads((H/'source-manifest.json').read_text());assert N.sha(H/'placements.json')==source['placements_sha256'];assert N.sha(Path(source['source']))==source['sha256'];rows=json.loads((H/'placements.json').read_text())['rows'];p=json.loads((H.with_name('massing-v035')/'runtime-config.json').read_text());wq=U.Rotator(pitch=0,yaw=p['world_transform']['yaw_deg'],roll=0).quaternion()
  return {v:[U.Transform(N.local_world(p,x['position_m']),(wq*U.Quat(*x['quaternion_xyzw'])).rotator(),U.Vector(*x['scale'])) for x in rows if x['variant']==v] for v in ('0','1','2','3')}
 def scope(enabled):
  actual=observe();expected=copy.deepcopy(s['before']);wanted=poses();errors={}
  for group in s['groups']:
   c=U.find_object(None,group['component']);v=group['variant'];n=group['count'];assert c.get_instance_count()==n+(len(wanted[v]) if enabled else 0);assert c.static_mesh.get_path_name()==group['mesh'] and c.get_material(0).get_path_name()==group['material'];assert c.get_collision_enabled()==U.CollisionEnabled.NO_COLLISION and not c.get_editor_property('generate_overlap_events') and not c.get_editor_property('cast_shadow')
   for k,value in group['extra'].items():assert str(c.get_editor_property(k))==value,k
   old=s['before']['actors'][group['actor']]['components'][group['component']];live=actual['actors'][group['actor']]['components'][group['component']];V.C.equal(live['instance_local_transforms'][:n],old['instance_local_transforms'],'Original reef instance prefix exact')
   if enabled:errors[v]=N.module('place_groundcover').verify_generated_poses([F.observed_pose(c.get_instance_transform(i,True)) for i in range(n,c.get_instance_count())],[F.observed_pose(t) for t in wanted[v]])
   row=expected['actors'][group['actor']]['components'][group['component']]
   for key in ('instance_count','instance_local_transforms','instance_transforms_sha256'):row[key]=live[key]
  V.C.equal(actual,expected,'593 actors exact except four independently verified appended populations');s['after']=expected;return dict(result='REEF_BED_SCOPE_VERIFIED',actors=593,groups=4,old_stones=599,added_stones=278 if enabled else 0,stones=877 if enabled else 599,pose_errors=errors,all_other_observed_fields_exact=True)
 def select(enabled):
  assert s['selected'] in ('Original','ReefBed01');wanted=poses()
  for group in s['groups']:
   c=U.find_object(None,group['component']);n=group['count'];count=len(wanted[group['variant']]);assert c.get_instance_count() in (n,n+count)
   if enabled and c.get_instance_count()==n:
    c.get_owner().modify();c.modify();c.add_instances(wanted[group['variant']],False,True,False)
   elif not enabled and c.get_instance_count()!=n:
    c.get_owner().modify();c.modify();assert c.remove_instances(list(range(n+count-1,n-1,-1)))
  result=scope(enabled);s['selected']='ReefBed01' if enabled else 'Original';verify();return result
 try:
  if mode=='INSPECT':
   assert not s;N.clean_world();world=observe();V.C.equal(world,json.loads(gzip.decompress((H/'world-baseline.json.gz').read_bytes())),'Exact saved AAA45 world');groups=[]
   for key,a in world['actors'].items():
    if not a['label'].startswith('Island02_ReefShelf_'):continue
    c=F.live_hism(U.find_object(None,key));groups.append(dict(actor=key,component=c.get_path_name(),variant=a['label'][-1],mesh=c.static_mesh.get_path_name(),material=c.get_material(0).get_path_name(),count=c.get_instance_count(),extra={k:str(c.get_editor_property(k)) for k in ('instancing_random_seed','instance_start_cull_distance','instance_end_cull_distance','bounds_scale','cast_dynamic_shadow')}))
   assert len(groups)==4 and sum(x['count'] for x in groups)==599;s=dict(pid=os.getpid(),before=world,after=world,groups=groups,selected='Original',camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view());setattr(U,KEY,s);N.write(H/'groups.json',groups);(H/'world-before.json.gz').write_bytes(gzip.compress(json.dumps(world).encode(),mtime=0));verify();r.update(result='REEF_BED_NATIVE_INSPECTED',groups=groups,remove_api=U.HierarchicalInstancedStaticMeshComponent.remove_instances.__doc__)
  elif mode=='LOAD_SAVED':
   assert not s;N.clean_world();saved=json.loads((H/'saved-candidate.json').read_text());assert saved['pid']!=os.getpid();world=observe();V.C.equal(world,json.loads(gzip.decompress((H/'world-candidate.json.gz').read_bytes())),'Exact saved ReefBed01 world');s=dict(pid=os.getpid(),before=json.loads(gzip.decompress((H/'world-before.json.gz').read_bytes())),after=world,groups=json.loads((H/'groups.json').read_text()),selected='ReefBed01',saved=True,saved_map_sha=saved['map_sha256'],camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view());setattr(U,KEY,s);check=scope(True);verify();N.write(out/'reopened-scope.json',check);r.update(saved,result='REEF_BED_FRESH_EDITOR_VERIFIED',pid=os.getpid(),save_pid=saved['pid'],mode=mode);N.write(H/'saved-manifest.json',r)
  else:
   assert s and s['pid']==os.getpid();verify()
   if mode in ('APPLY','SELECT_ORIGINAL'):
    r.update(select(mode=='APPLY'));r['selected']=s['selected']
   elif mode=='SCOPE_PROOF':
    r.update(scope(s['selected']=='ReefBed01'));verify();(out/'world-observed.json.gz').write_bytes(gzip.compress(json.dumps(observe()).encode(),mtime=0))
   elif mode=='INSPECT_ROCK_MATERIAL':
    material=U.load_asset(s['groups'][0]['material']);sig,graph=W.graph_proof(N,material);meshes=[]
    for group in s['groups']:
     m=U.load_asset(group['mesh']);box=m.get_bounding_box();meshes.append(dict(variant=group['variant'],mesh=group['mesh'],triangles=m.get_num_triangles(0),bounds_cm=[N.xyz(box.min),N.xyz(box.max)]))
    N.write(H/'native-rock-inspection.json',dict(material=material.get_path_name(),signature=sig,graph=graph,meshes=meshes));r.update(result='REEF_ROCK_MATERIAL_INSPECTED',signature=sig,meshes=meshes)
   elif mode=='TIMING_START':return runpy.run_path(str(H/'perf.py'))['start'](N,s,out,run_id,observe,select,True)
   elif mode=='MOTION_START':return runpy.run_path(str(H/'motion.py'))['start'](N,s,out,run_id,observe)
   elif mode.startswith('VIEW_'):
    views=json.loads((N.ROOT/'scripts/game/new_island_art_views.json').read_text())['views'];views.update(bowl_waterline=dict(position=[0,145,1.4],target=[0,238,20]),shelf_detail=dict(position=[4,217,2.2],target=[18,226,-.6]),interior_oblique=dict(position=[-24,116,68],target=[0,187,-3]),reef_bed=dict(position=[-22,173,13],target=[-48,179,-7]));name={'VIEW_OVERHEAD':'lagoon_overhead','VIEW_BOWL':'bowl_waterline','VIEW_SHELF':'shelf_detail','VIEW_OBLIQUE':'interior_oblique','VIEW_BED':'reef_bed','VIEW_BACK':'beach_to_water'}[mode];p=json.loads((H.with_name('massing-v035')/'runtime-config.json').read_text());p['review_cameras_local_m']=views;r.update(N.capture_view(p,out,name));r['selected']=s['selected']
   elif mode=='RESTORE':
    assert not s.get('saved');assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);s.update(after=copy.deepcopy(s['before']),selected='Original');verify();N.clean_world();r['result']='REEF_BED_ORIGINAL_RESTORED'
   elif mode=='SAVE':
    assert s['selected']=='ReefBed01' and not s.get('saved');assert json.loads((H/'visual-review.json').read_text())['decision']=='retain_working_revision';N.write(out/'scope.json',scope(True));mapfile=content/'SeaplaneVR/Maps/L_IslandJourney_V1.umap';backup=H/'JourneyBeforeReefBed.umap.rollback';assert not backup.exists();backup.write_bytes(mapfile.read_bytes());assert N.sha(backup)==proof['map_sha256'];assert level.save_current_level();N.clean_world();source=json.loads((H/'source-manifest.json').read_text());saved={k:proof[k] for k in ('built_data_sha256','tree_source_sha256','tree_derivatives','grass_source_file','grass_source_sha256','actors','plants','pebbles','beach_grass','upper_grass','material','parent','signature','bed_materials')};saved.update(result='REEF_BED_SAVED_REOPEN_REQUIRED',pid=os.getpid(),source_file=source['source'],source_sha256=source['sha256'],reef_stones=877,map=N.MAP,map_sha256=N.sha(mapfile),prior_map_sha256=proof['map_sha256'],material_bindings=0,all_other_observed_fields_exact=True,new_packages={});s.update(saved=True,saved_map_sha=saved['map_sha256']);verify();N.write(H/'saved-candidate.json',saved);(H/'world-candidate.json.gz').write_bytes(gzip.compress(json.dumps(observe()).encode(),mtime=0));r.update(saved)
   elif mode=='CLOSE':
    assert s.get('saved') or s['selected']=='Original';N.clean_world();verify();ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);r['result']='REEF_BED_CLOSED';N.write(out/'result.json',r);U.SystemLibrary.execute_console_command(ed.get_editor_world(),'QUIT_EDITOR');return json.dumps(r)
   else:raise ValueError(mode)
  N.write(out/'result.json',r);return json.dumps(r)
 except Exception:r['error']=traceback.format_exc();N.write(out/'result.json',r);raise
