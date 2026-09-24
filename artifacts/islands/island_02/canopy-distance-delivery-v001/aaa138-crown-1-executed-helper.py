"""Integrate18 qualified canopy meshes while preserving complete world/instances."""
from pathlib import Path
import json,gzip,re,os,copy,runpy,traceback
H=Path(__file__).parent;P=H.with_name('terrain-distance-delivery-v001');T=H.with_name('canopy-distance-v001');KEY='_island02_canopy_delivery1'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def norm(x):return json.loads(re.sub(r'0x[0-9A-Fa-f]+','ADDR',json.dumps(x)))
def main(N,mode,run_id):
 U=N.U;V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit');ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);observe=lambda:norm(O.observe(U,V));s=getattr(U,KEY,None);F=runpy.run_path(str(H.with_name('terrain-distance-v001')/'mesh-tools.py'));proof=read(T/'prepared.json');groups=read(T/'groups.json')
 assert os.getpid() in {read(p)['pid'] for p in (N.ROOT/'gates/mcp').glob('aaa138-canopy-distance-native-*/editor-process.json')}
 out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False);(out/'executed-helper.py').write_bytes(Path(__file__).read_bytes());r=dict(result='FAIL',mode=mode,pid=os.getpid(),whole_goal_accepted=False)
 def verify():
  N.clean_world();V.C.equal(observe(),s['after'],'Only18 declared noncolliding canopy meshes changed');saved=read((H if (H/'production-manifest.json').exists() else P)/'production-manifest.json')
  for name,key in [('L_IslandJourney_V1.umap','map_sha256'),('L_IslandJourney_V1_BuiltData.uasset','built_data_sha256')]:assert N.sha(N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps'/name)==saved[key]
 try:
  if mode=='OPEN':
   assert not s;N.clean_world();canonical=H if (H/'production-manifest.json').exists() else P;actual=observe();V.C.equal(actual,norm(json.loads(gzip.decompress((canonical/'production-world.json.gz').read_bytes()))),'Current canonical625world exact');saved=read(canonical/'production-manifest.json');assert len(proof)==len(groups)==18
   assert len(read(T/'reloaded-984.json'))==18
   for path,digest in saved['packages'].items():assert N.sha(N.ROOT/path)==digest,path
   for g in groups:
    q=proof[g['mesh']];assert N.sha(N.ROOT/q['package'])==q['sha256'];candidate=U.load_asset(q['candidate']);V.C.equal(F['facts'](N,candidate),q['after'],'Qualified saved tree metadata exact');c=U.find_object(None,g['component']);row=actual['actors'][g['actor']]['components'][g['component']];assert row['collision_enabled']=='<CollisionEnabled.NO_COLLISION: 0>' and row['collision_profile']=='NoCollision';assert c.get_instance_count()==g['instances'];assert c.static_mesh.get_path_name()==(q['candidate'] if canonical==H else g['mesh'])
   assert sum(g['instances'] for g in groups)==748;assert N.module('new_island_water_native').graph_proof(N,U.load_asset(saved['water']).get_editor_property('parent'))[0]==saved['water_graph_signature']
   s=dict(pid=os.getpid(),before=actual,after=copy.deepcopy(actual),selected='Original',saved=canonical==H,camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view());setattr(U,KEY,s);r.update(result='CANOPY_DELIVERY_CURRENT_VERIFIED',canonical=str(canonical),actors=625,groups=18,instances=748,noncolliding_groups=18);N.write(H/('inspection-'+str(os.getpid())+'.json'),r)
  else:
   assert s and s['pid']==os.getpid();verify()
   if mode=='APPLY':
    assert not s['saved'] and s['selected']=='Original'
    for g in groups:
     c=U.find_object(None,g['component']);assert c.set_static_mesh(U.load_asset(proof[g['mesh']]['candidate']));s['after']['actors'][g['actor']]['components'][g['component']]['mesh']=c.static_mesh.get_path_name()
    s['selected']='Candidate';r.update(result='CANOPY_DELIVERY_CANDIDATE_ASSIGNED',groups=18,instances=748)
   elif mode=='RESTORE':
    assert not s['saved'];assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);s.update(after=copy.deepcopy(s['before']),selected='Original');r['result']='CANOPY_DELIVERY_PREVIEW_RESTORED'
   elif mode=='CHECK_ROUTES':r.update(runpy.run_path(str(H/'routes.py'))['run'](N,s,H,out))
   elif mode=='PROMOTE':
    assert s['selected']=='Candidate' and not s['saved'];assert read(H/'routes-Candidate.json')['result']=='EDITOR_ARCH_AND_TURN_CLEAR';assert read(H/'preservation.json')['result']=='INTEGRATED_PRESERVATION_PASS';old=read(P/'production-manifest.json');file=N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap';backup=H/'JourneyBeforeCanopyDistance.umap.rollback';assert not backup.exists();backup.write_bytes(file.read_bytes());assert N.sha(backup)==old['map_sha256']
    assert level.save_current_level();assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);V.C.equal(observe(),s['after'],'Only18 canopy substitutions saved/reopened; instances/overrides/fullworld exact');N.clean_world();built=N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1_BuiltData.uasset';assert N.sha(built)==old['built_data_sha256'];(H/'production-world.json.gz').write_bytes(gzip.compress(json.dumps(observe()).encode(),mtime=0))
    saved=copy.deepcopy(old);saved.update(result='CANOPY_DISTANCE_PRODUCTION_SAVED_REOPENED',map_sha256=N.sha(file),canopy_meshes={g['component']:proof[g['mesh']]['candidate'] for g in groups},packages={**old['packages'],**{q['package']:q['sha256'] for q in proof.values()}},prior_production=str(P/'production-manifest.json'),package_pending=True,canopy_render_source=str(T/'prepared.json'),whole_goal_accepted=False);saved.pop('package',None);saved.pop('package_sha256',None);N.write(H/'production-manifest.json',saved);s.update(before=copy.deepcopy(s['after']),selected='Original',saved=True);r.update(result=saved['result'],map_sha256=saved['map_sha256'],actors=625)
   elif mode.startswith('VIEW_'):
    name=mode.removeprefix('VIEW_').lower();cfg=read(H.with_name('massing-v035')/'runtime-config.json');cfg['review_cameras_local_m']=read(H/'views.json');r.update(N.capture_view(cfg,out,name))
   elif mode=='CLOSE':
    assert s['selected']=='Original';ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);N.clean_world();r['result']='CANOPY_DELIVERY_CLOSED';N.write(out/'result.json',r);U.SystemLibrary.execute_console_command(ed.get_editor_world(),'QUIT_EDITOR');return json.dumps(r)
   else:raise ValueError(mode)
  verify();N.write(out/'result.json',r);return json.dumps(r)
 except Exception:r['error']=traceback.format_exc();N.write(out/'result.json',r);raise
