"""Exact saved canopy trial and reversible LOD diagnostics through official MCP."""
from pathlib import Path
import json,gzip,os,traceback,runpy,copy
H=Path(__file__).parent;C=H.with_name('canopy-fill-v001');KEY='_island02_foliage_edge1'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def main(N,mode,run_id):
 U=N.U;ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);O=N.module('assign_production_cockpit');V=N.module('make_navigation_scene');observe=lambda:O.observe(U,V);s=getattr(U,KEY,None);canonical=N.MAP;trial=read(C/'root-trial-manifest.json');target=trial['map']
 if mode in ('MOTION_STATUS','PERF_STATUS','MOTION_CANCEL'):
  assert s and s.get('motion',{}).get('run_id')==run_id
  if mode=='MOTION_CANCEL' and s['motion']['active']:s['motion']['finish']('Explicit cancellation')
  return json.dumps(s['motion']['record'])
 assert not s or not s.get('motion',{}).get('active')
 out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False);(out/'executed-helper.py').write_bytes(Path(__file__).read_bytes());r=dict(result='FAIL',pid=os.getpid(),mode=mode,production_promoted=False)
 assert sum(read(f)['pid']==os.getpid() for f in (N.ROOT/'gates/mcp').glob('aaa65-foliage-edge-native-*/editor-process.json'))==1
 def verify():
  N.MAP=s['map'];N.clean_world(False);V.C.equal(observe(),s['after'],'Exact foliage diagnostic scene');assert N.sha(N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap')==trial['production_map_sha256']
 def cv():return {k:U.SystemLibrary.get_console_variable_int_value(k) for k in ('foliage.DitheredLOD','foliage.ForceLOD','r.AntiAliasingMethod','r.MSAACount')}
 def command(k,v):U.SystemLibrary.execute_console_command(ed.get_editor_world(),k+' '+str(v))
 try:
  if mode=='INSPECT':
   assert not s;N.clean_world();before=observe();V.C.equal(before,json.loads(gzip.decompress((C/'world-baseline.json.gz').read_bytes())),'AAA63 production exact');s=dict(pid=os.getpid(),before=before,after=before,map=canonical,camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view(),cv=cv());setattr(U,KEY,s);r.update(result='FOLIAGE_EDGE_INSPECTED',console=s['cv'],actors=len(before['actors']));N.write(H/('inspection-'+str(os.getpid())+'.json'),r)
  else:
   assert s and s['pid']==os.getpid();verify()
   if mode=='LOAD':
    assert s['map']==canonical;assert N.sha(N.ROOT/'unreal/SeaplaneVR/Content'/(target[6:]+'.umap'))==trial['map_sha256'];assert U.EditorLoadingAndSavingUtils.load_map(target);s.update(map=target,after=observe());N.MAP=target;V.C.equal(s['after'],json.loads(gzip.decompress((C/'world-root-trial.json.gz').read_bytes())),'Rooted trial exact');N.clean_world();groups=[]
    for a in U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors():
     if not a.get_actor_label().startswith('Island02_Canopy_'):continue
     for c in a.get_components_by_class(U.HierarchicalInstancedStaticMeshComponent):
      mats=[]
      for m in c.get_materials():mats.append(dict(path=m.get_path_name(),dither=bool(m.get_editor_property('dithered_lod_transition'))))
      groups.append(dict(actor=a.get_path_name(),label=a.get_actor_label(),component=c.get_path_name(),mesh=c.static_mesh.get_path_name(),count=c.get_instance_count(),lod_scale=c.get_lod_distance_scale(),materials=mats))
    N.write(H/'groups.json',groups);r.update(result='FOLIAGE_EDGE_TRIAL_LOADED',groups=len(groups),plants=sum(g['count'] for g in groups))
   elif mode=='INSPECT_SMALL_MATERIALS':
    assert s['map']==target;W=N.module('new_island_water_native');rows={}
    for g in read(H/'groups.json'):
     if 'small_tree' not in g['label']:continue
     for row in g['materials']:
      src=row['path'];mat=U.load_asset(src);sig,graph=W.graph_proof(N,mat);rows[src]=dict(signature=sig,graph=graph,dither=bool(mat.get_editor_property('dithered_lod_transition')),max_wpo=float(mat.get_editor_property('max_world_position_offset_displacement')))
    assert len(rows)==3;s['materials']=rows;N.write(H/'small-materials-before.json',rows);r.update(result='SMALL_FOLIAGE_MATERIALS_INSPECTED',materials=len(rows))
   elif mode=='PREPARE_SMALL':
    assert s.get('materials') and not s.get('copies');W=N.module('new_island_water_native');s['copies']={};proof={}
    for i,(src,row) in enumerate(s['materials'].items()):
     assert W.graph_proof(N,U.load_asset(src))[0]==row['signature'];dest='/Game/SeaplaneVR/Islands/Island02/FoliageEdge_V1Trial/M_SmallEdge01_'+str(i);assert not U.EditorAssetLibrary.does_asset_exist(dest);mat=U.EditorAssetLibrary.duplicate_asset(src,dest);assert mat;mat.set_editor_property('dithered_lod_transition',False);errors=list(U.MaterialEditingLibrary.recompile_material(mat));assert not errors,errors;assert U.EditorAssetLibrary.save_loaded_asset(mat,False);sig,graph=W.graph_proof(N,mat);norm=json.loads(json.dumps(graph).replace(mat.get_path_name(),src));V.C.equal(norm,row['graph'],'Original graph and surface settings exact');assert float(mat.get_editor_property('max_world_position_offset_displacement'))==row['max_wpo'];assert not mat.get_editor_property('dithered_lod_transition');s['copies'][src]=mat.get_path_name();proof[src]=dict(candidate=mat.get_path_name(),signature=sig,sha256=N.sha(N.ROOT/'unreal/SeaplaneVR/Content'/(dest[6:]+'.uasset')),compile_errors=errors)
    N.write(H/'small-prepared.json',proof);r.update(result='SMALL_FOLIAGE_COPIES_SAVED',materials=3)
   elif mode in ('SELECT_SMALL','SELECT_ORIGINAL'):
    assert s['map']==target and s.get('copies');expected=json.loads(gzip.decompress((C/'world-root-trial.json.gz').read_bytes()));mapping=s['copies'] if mode=='SELECT_SMALL' else {}
    for g in read(H/'groups.json'):
     if 'small_tree' not in g['label']:continue
     c=U.find_object(None,g['component']);c.get_owner().modify();c.modify()
     for i,row in enumerate(g['materials']):c.set_material(i,U.load_asset(mapping.get(row['path'],row['path'])))
     row=expected['actors'][g['actor']]['components'][g['component']]
     for key in ('materials','override_materials'):row[key]=[mapping.get(p,p) for p in row[key]]
    s.update(after=expected,selected='SmallEdge01' if mapping else 'Original');verify();r.update(result='SMALL_FOLIAGE_SELECTED',selected=s['selected'],groups=3,plants=589,bindings=9);N.write(H/'selection.json',r)
   elif mode=='PREPARE_MID':
    assert s['map']==target and s.get('selected')=='Original';sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem);s.setdefault('mid_copies',{});proof=read(H/'mid-prepared.json') if (H/'mid-prepared.json').exists() else {};done=0
    for g in read(H/'groups.json'):
     if 'small_tree' in g['label'] or g['mesh'] in s['mid_copies']:continue
     old=U.load_asset(g['mesh']);screens=list(sub.get_lod_screen_sizes(old));dest='/Game/SeaplaneVR/Islands/Island02/FoliageEdge_V1Trial/'+old.get_name()+'_MidHold01';assert not U.EditorAssetLibrary.does_asset_exist(dest);mesh=U.EditorAssetLibrary.duplicate_asset(g['mesh'],dest);assert mesh;assert sub.set_lod_screen_sizes(mesh,screens[:2]+[0.0,0.0]);assert U.EditorAssetLibrary.save_loaded_asset(mesh,False);assert [mesh.get_num_triangles(i) for i in range(4)]==[old.get_num_triangles(i) for i in range(4)];assert list(sub.get_lod_screen_sizes(mesh))==screens[:2]+[0.0,0.0];assert [mesh.get_material(i) for i in range(4)]==[old.get_material(i) for i in range(4)];s['mid_copies'][g['mesh']]=mesh.get_path_name();proof[g['mesh']]=dict(candidate=mesh.get_path_name(),sha256=N.sha(N.ROOT/'unreal/SeaplaneVR/Content'/(dest[6:]+'.uasset')),screens_before=screens,screens_after=list(sub.get_lod_screen_sizes(mesh)),triangles=[mesh.get_num_triangles(i) for i in range(4)]);N.write(H/'mid-prepared.json',proof);done+=1
     if done==3:break
    r.update(result='MID_HOLD_COPIES_SAVED',materials_unchanged=True,completed=len(s['mid_copies']))
   elif mode=='PREPARE_FAR':
    assert s['map']==target and s.get('selected')=='Original';assert read(H/'duplicate-lods.json')['result']=='ALL18_FAR_LODS_SOURCE_AND_NATIVE_IDENTICAL';sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem);s.setdefault('mesh_copies',{});proof=read(H/'far-prepared.json') if (H/'far-prepared.json').exists() else {};done=0
    for g in read(H/'groups.json'):
     if 'small_tree' in g['label'] or g['mesh'] in s['mesh_copies']:continue
     old=U.load_asset(g['mesh']);screens=list(sub.get_lod_screen_sizes(old));assert screens==next(x['screens'] for x in read(H/'lod-info.json') if x['mesh']==g['mesh']);dest='/Game/SeaplaneVR/Islands/Island02/FoliageEdge_V1Trial/'+old.get_name()+'_FarHold01';assert not U.EditorAssetLibrary.does_asset_exist(dest);mesh=U.EditorAssetLibrary.duplicate_asset(g['mesh'],dest);assert mesh;assert sub.set_lod_screen_sizes(mesh,screens[:3]+[0.0]);assert U.EditorAssetLibrary.save_loaded_asset(mesh,False);assert [mesh.get_num_triangles(i) for i in range(4)]==[old.get_num_triangles(i) for i in range(4)];assert list(sub.get_lod_screen_sizes(mesh))==screens[:3]+[0.0];assert [mesh.get_material(i) for i in range(4)]==[old.get_material(i) for i in range(4)];s['mesh_copies'][g['mesh']]=mesh.get_path_name();proof[g['mesh']]=dict(candidate=mesh.get_path_name(),sha256=N.sha(N.ROOT/'unreal/SeaplaneVR/Content'/(dest[6:]+'.uasset')),screens_before=screens,screens_after=list(sub.get_lod_screen_sizes(mesh)),triangles=[mesh.get_num_triangles(i) for i in range(4)]);N.write(H/'far-prepared.json',proof);done+=1
     if done==3:break
    r.update(result='FAR_HOLD_COPIES_SAVED',materials_unchanged=True,completed=len(s['mesh_copies']))
   elif mode in ('SELECT_FAR','SELECT_MID','RESTORE_FAR'):
    copies=s.get('mid_copies') if mode=='SELECT_MID' else s['mesh_copies'];assert s['map']==target and len(copies)==18;expected=json.loads(gzip.decompress((C/'world-root-trial.json.gz').read_bytes()));use=mode!='RESTORE_FAR'
    for g in read(H/'groups.json'):
     if 'small_tree' in g['label']:continue
     c=U.find_object(None,g['component']);c.get_owner().modify();c.modify();path=copies[g['mesh']] if use else g['mesh'];c.set_static_mesh(U.load_asset(path));expected['actors'][g['actor']]['components'][g['component']]['mesh']=path
    s.update(after=expected,selected=('MidHold01' if mode=='SELECT_MID' else 'FarHold01') if use else 'Original');verify();r.update(result='FAR_HOLD_SELECTED',selected=s['selected'],bindings=18,plants=748);N.write(H/'far-selection.json',r)
   elif mode=='LOD_INFO':
    sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem);rows=[]
    for g in read(H/'groups.json'):
     c=U.find_object(None,g['component']);mesh=c.static_mesh;rows.append(dict(label=g['label'],component=g['component'],mesh=g['mesh'],count=g['count'],triangles=[mesh.get_num_triangles(i) for i in range(mesh.get_num_lods())],screens=list(sub.get_lod_screen_sizes(mesh)),forced=c.get_editor_property('forced_lod_model')))
    N.write(H/'lod-info.json',rows);r.update(result='FOLIAGE_EDGE_LODS_INSPECTED',groups=rows)
   elif mode=='VERIFY_MID':
    r.update(runpy.run_path(str(H/'verify-native.py'))['verify'](N,H))
   elif mode.startswith('VIEW_'):
    p=read(H.with_name('massing-v035')/'runtime-config.json');views=read(N.ROOT/'scripts/game/new_island_art_views.json')['views'];views.update(read(H.with_name('cliff-cage-v063')/'native-config.json')['camera_overrides']);views.update(canopy_detail=dict(position=[77,196,72],target=[65,224,48]),leaf_close=dict(position=[72,198,53],target=[65,204,53]));name={'VIEW_CANOPY':'canopy_detail','VIEW_LEAF':'leaf_close','VIEW_INNER':'inner_wall'}[mode];p['review_cameras_local_m']=views;N.MAP=s['map'];r.update(N.capture_view(p,out,name))
   elif mode=='SAVE_TRIAL':
    assert s['map']==target and s['selected']=='MidHold01' and cv()==s['cv'];assert read(H/'visual-review.json')['decision']=='retain_separate_trial';assert len(read(H/'mid-geometry-proof.json'))==18
    dest='/Game/SeaplaneVR/Islands/Island02/FoliageEdge_V1Trial/L_FoliageEdge01';assert not U.EditorAssetLibrary.does_asset_exist(dest);expected=json.loads(json.dumps(s['after']).replace(target,dest).replace('.L_CanopyFill02:', '.L_FoliageEdge01:'));assert U.EditorLoadingAndSavingUtils.save_map(ed.get_editor_world(),dest);assert U.EditorLoadingAndSavingUtils.load_map(dest);s.update(map=dest,after=expected);N.MAP=dest;verify();N.clean_world();(H/'world-trial.json.gz').write_bytes(gzip.compress(json.dumps(observe()).encode(),mtime=0));folder=N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Islands/Island02/FoliageEdge_V1Trial';record=dict(result='FOLIAGE_EDGE_TRIAL_SAVED_REOPENED',pid=os.getpid(),map=dest,map_sha256=N.sha(folder/'L_FoliageEdge01.umap'),packages={f.name:N.sha(f) for f in folder.iterdir() if f.suffix in ('.uasset','.umap')},actors=594,plants=1337,changed_mesh_bindings=18,production_promoted=False,production_map_sha256=trial['production_map_sha256']);N.write(H/'trial-manifest.json',record);r.update(record)
   elif mode=='LOAD_SAVED':
    assert s['map']==canonical;record=read(H/'trial-manifest.json');folder=N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Islands/Island02/FoliageEdge_V1Trial'
    for name,digest in record['packages'].items():assert N.sha(folder/name)==digest,name
    assert U.EditorLoadingAndSavingUtils.load_map(record['map']);s.update(map=record['map'],after=json.loads(gzip.decompress((H/'world-trial.json.gz').read_bytes())),selected='MidHold01');N.MAP=s['map'];verify();N.clean_world();sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem)
    for src,row in read(H/'mid-prepared.json').items():
     mesh=U.load_asset(row['candidate']);assert list(sub.get_lod_screen_sizes(mesh))==row['screens_after'];assert [mesh.get_num_triangles(i) for i in range(4)]==row['triangles'];old=U.load_asset(src);assert [mesh.get_material(i) for i in range(4)]==[old.get_material(i) for i in range(4)]
    assert cv()==s['cv'];r.update(result='FOLIAGE_EDGE_FRESH_VERIFIED',saved_pid=record['pid'],map_sha256=record['map_sha256'],packages=len(record['packages']),actors=594,plants=1337);N.write(H/('fresh-'+str(os.getpid())+'.json'),r)
   elif mode=='POSE52':
    assert s['map']==target;frame=read(Path('D:/SeaplaneVR-Authoring/new-island/art-native/aaa64-rooted-orbit-motion-3/native-052.json'));p=frame['cameraLocation'];rot=frame['cameraRotation'];ed.set_level_viewport_camera_info(U.Vector(p['x'],p['y'],p['z']),U.Rotator(pitch=rot['pitch'],yaw=rot['yaw'],roll=rot['roll']));level.editor_set_game_view(True);r.update(result='FOLIAGE_EDGE_EXACT_POSE_SET',frame=frame)
   elif mode in ('DITHER_OFF','FORCE_LOD0','DIAG_RESTORE'):
    for k in ('foliage.DitheredLOD','foliage.ForceLOD'):command(k,s['cv'][k])
    if mode=='DITHER_OFF':command('foliage.DitheredLOD',0)
    if mode=='FORCE_LOD0':command('foliage.ForceLOD',0)
    r.update(result='FOLIAGE_EDGE_DIAGNOSTIC_SET',console=cv())
   elif mode=='PERF_ABAB':
    assert s['map']==target and s['selected']=='MidHold01';assert cv()==s['cv']
    def select(name):
     expected=json.loads(gzip.decompress((C/'world-root-trial.json.gz').read_bytes()))
     for g in read(H/'groups.json'):
      if 'small_tree' in g['label']:continue
      c=U.find_object(None,g['component']);path=s['mid_copies'][g['mesh']] if name=='MidHold01' else g['mesh'];c.set_static_mesh(U.load_asset(path));expected['actors'][g['actor']]['components'][g['component']]['mesh']=path
     s.update(after=expected,selected=name);V.C.equal(observe(),expected,'Only18 mesh bindings in timing phase')
    return runpy.run_path(str(H/'perf.py'))['start'](N,s,out,run_id,observe,select,True)
   elif mode=='MOTION_ORBIT':
    assert s['map']==target;N.MAP=target;s.update(review_name='orbit',review_config=read(C/'motion-configs.json')['orbit']);return runpy.run_path(str(C/'motion.py'))['start'](N,s,out,run_id,observe)
   elif mode=='RESTORE':
    for k in ('foliage.DitheredLOD','foliage.ForceLOD'):command(k,s['cv'][k])
    assert U.EditorLoadingAndSavingUtils.load_map(canonical);s.update(map=canonical,after=observe());N.MAP=canonical;V.C.equal(s['after'],s['before'],'Production restored');N.clean_world();r['result']='FOLIAGE_EDGE_RESTORED'
   elif mode=='CLOSE':
    assert s['map']==canonical;assert cv()==s['cv'];N.clean_world();ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);r['result']='FOLIAGE_EDGE_OWNER_CLOSED';N.write(out/'result.json',r);U.SystemLibrary.execute_console_command(ed.get_editor_world(),'QUIT_EDITOR');return json.dumps(r)
   else:raise ValueError(mode)
   verify()
  N.write(out/'result.json',r);return json.dumps(r)
 except Exception:r['error']=traceback.format_exc();N.write(out/'result.json',r);raise
 finally:N.MAP=canonical
