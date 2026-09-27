"""One unassigned distant branch asset; controlled, reversible home pilot."""
from pathlib import Path
import json,gzip,re,os,copy,runpy,array,traceback
H=Path(__file__).parent;KEY='_distant_branches_190';DEST='/Game/SeaplaneVR/Islands/Island02/DistantBranches_V1Trial/SM_Island02_DistantBranches01'

def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def normal(x):return json.loads(re.sub(r'0x[0-9A-Fa-f]+','ADDR',json.dumps(x)))

def main(N,mode,run_id):
 U=N.U;V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit');I=N.module('import_s21');ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem)
 assert os.getpid()==read(N.ROOT/'gates/mcp/aaa190-distant-branches-native-2/editor-process.json')['pid']
 T=runpy.run_path(str(H.with_name('terrain-distance-v001')/'mesh-tools.py'));B=runpy.run_path(str(H.with_name('canopy-distance-v001')/'mesh-tools.py'));s=getattr(U,KEY,None)
 if mode in ['STATUS','CANCEL']:
  assert s
  if mode=='CANCEL':
   for k in ['timing','motion']:
    if s.get(k,{}).get('active'):s[k]['finish']('Explicit cancellation')
  return json.dumps({k:s[k]['record'] for k in ['timing','motion'] if k in s})
 assert not s or not any(s.get(k,{}).get('active') for k in ['timing','motion']);N.clean_world(mode=='OPEN');out=H/run_id;out.mkdir(exist_ok=False);(out/'executed-helper.py').write_bytes(Path(__file__).read_bytes());result=dict(mode=mode,pid=os.getpid())
 spec=read(H.with_name('near-leaf-family-v001')/'family-inputs.json')[0]
 def observe():return normal(O.observe(U,V))
 def verify():
  V.C.equal(observe(),s['after'],'Only declared canonical home mesh binding changes');assert N.sha(N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap')=='7dd1ae6abcef653c3a1b4846b6880a99966d77bce6043e8f55ad1a863c0c42c7'
 def select(variant):
  assert variant in ['baseline','pilot'];expected=copy.deepcopy(s['before']);c=U.find_object(None,spec['component']);mesh=U.load_asset(spec['mesh'] if variant=='baseline' else DEST)
  if variant=='pilot':assert read(H/'native-verification.json')['result']=='DISTANT_BRANCH_SOURCE_NATIVE_PASS'
  if c.static_mesh!=mesh:assert c.set_static_mesh(mesh)
  expected['actors'][c.get_owner().get_path_name()]['components'][spec['component']]['mesh']=mesh.get_path_name();s.update(after=expected,selected=variant);verify()
 try:
  if mode=='OPEN':
   assert not s;before=observe();expected=normal(json.loads(gzip.decompress((H.with_name('sky-streak-v001')/'production-world.json.gz').read_bytes())));V.C.equal(before,expected,'Fresh delivered H182 world');s=dict(before=before,after=before,selected='baseline',camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view());setattr(U,KEY,s)
   original=U.load_asset(spec['mesh']);V.C.equal(T['facts'](N,original),spec['native_facts'],'Exact original metadata');material=U.find_object(None,spec['component']).get_material(2);assert not material.get_editor_property('two_sided'),'Coincident opposite faces require existing one-sided effective material'
   N.write(H/'material-inspection.json',dict(path=material.get_path_name(),two_sided=material.get_editor_property('two_sided'),blend_mode=str(material.get_editor_property('blend_mode'))));verify();result.update(result='DISTANT_BRANCH_RUNTIME_OPEN',plants=U.find_object(None,spec['component']).get_instance_count())
  elif mode=='INSPECT_PARTIAL':
   assert s and s['selected']=='baseline';verify();mesh=U.load_asset(DEST);assert mesh
   N.write(H/'partial-inspection.json',dict(facts=T['facts'](N,mesh),signatures=[B['signature'](N,mesh,i) for i in range(4)],dirty_content=[p.get_path_name() for p in U.EditorLoadingAndSavingUtils.get_dirty_content_packages()]));result.update(result='PARTIAL_BRANCH_IMPORT_INSPECTED')
  elif mode=='CHECK_SAVED':
   assert s and s['selected']=='baseline';verify();record=read(H/'native-import.json');assert N.sha(Path(record['asset']))==record['sha256'];mesh=U.load_asset(DEST);V.C.equal(T['facts'](N,mesh),record['after'],'Fresh saved branch metadata exact');V.C.equal([B['signature'](N,mesh,i) for i in range(4)],read(H/'aaa190-recover/candidate-signatures.json'),'Fresh saved full render buffers exact');result.update(result='DISTANT_BRANCH_FRESH_SAVED_VERIFIED',sha256=record['sha256']);N.write(H/'fresh-saved-verification.json',result);verify()
  elif mode in ['IMPORT','RECOVER']:
   assert s and s['selected']=='baseline';verify();manifest=read(H/'manifest.json');assert read(H/'surface-summary.json')['result']=='SAVED_DISTANT_BRANCH_POSITIONAL_BOUND_VERIFIED';export=read(H/'export-1/manifest.json');assert N.sha(H/'DistantBranches01.blend')==export['blend_sha256']==manifest['blend_sha256'];ex=export['rows'][0];assert ex['lod']==1 and N.sha(N.ROOT/ex['fbx'])==ex['fbx_sha256']
   original=U.load_asset(spec['mesh']);before=T['facts'](N,original);V.C.equal(before,spec['native_facts'],'Source metadata exact');old=[B['signature'](N,original,i) for i in range(4)];N.write(out/'original-signatures.json',old)
   if mode=='RECOVER':
    inspected=read(H/'partial-inspection.json');mesh=U.load_asset(DEST);V.C.equal(T['facts'](N,mesh),inspected['facts'],'Recover only inspected partial asset');V.C.equal([B['signature'](N,mesh,i) for i in range(4)],inspected['signatures'],'Partial buffers exact')
   else:
    assert not U.EditorAssetLibrary.does_asset_exist(DEST);mesh=U.EditorAssetLibrary.duplicate_asset(spec['mesh'],DEST);assert mesh;N.module('import_navigation_runtime').common.enable_interchange_fbx();assert sub.import_lod(mesh,1,str(N.ROOT/ex['fbx']))==1
   assert len(mesh.get_editor_property('static_materials'))==4
   for i in range(4):
    mesh.set_material(i,original.get_material(i));sub.set_lod_build_settings(mesh,i,sub.get_lod_build_settings(original,i))
    for sec in range(mesh.get_num_sections(i)):sub.enable_section_collision(mesh,False,i,sec)
   assert sub.set_lod_screen_sizes(mesh,before['screen_sizes'])
   for key in ['positive_bounds_extension','negative_bounds_extension']:mesh.set_editor_property(key,original.get_editor_property(key))
   after=T['facts'](N,mesh);expected=copy.deepcopy(before);expected['path']=mesh.get_path_name();expected['triangles'][1]=ex['triangles'];N.write(out/'metadata.json',dict(before=before,after=after));V.C.equal(after,expected,'Only held distant triangle count changes')
   actual=[B['signature'](N,mesh,i) for i in range(4)];N.write(out/'candidate-signatures.json',actual)
   for i in [0,2,3]:V.C.equal(actual[i],old[i],'Other LOD full buffers exact')
   for slot in [0,3]:V.C.equal(next(x for x in actual[1]['sections'] if x['slot']==slot),next(x for x in old[1]['sections'] if x['slot']==slot),'Exact distant trunk/leaf render buffers')
   ac,oc=actual[1]['colors'],old[1]['colors'];assert ac['valid']==oc['valid'];assert not ac['valid'] or (ac['uniform'] is not None and ac['uniform']==oc['uniform']);buffers=[]
   for sec in range(mesh.get_num_sections(1)):
    vs,ix,ns,uvs,ts=U.ProceduralMeshLibrary.get_section_from_static_mesh(mesh,1,sec);files={}
    for key,typ,values in [('positions','f',(v for p in vs for v in [p.x,p.y,p.z])),('indices','I',ix),('normals','f',(v for p in ns for v in [p.x,p.y,p.z])),('uvs','f',(v for p in uvs for v in [p.x,p.y]))]:
     f=out/f'section{sec}-{key}.bin';f.write_bytes(array.array(typ,values).tobytes());files[key]=dict(path=str(f),sha256=N.sha(f))
    buffers.append(dict(section=sec,slot=sub.get_lod_material_slot(mesh,1,sec),triangles=len(ix)//3,vertices=len(vs),files=files))
   assert U.EditorAssetLibrary.save_loaded_asset(mesh,False);asset=N.ROOT/'unreal/SeaplaneVR/Content'/(DEST[6:]+'.uasset');record=dict(result='DISTANT_BRANCH_IMPORTED_SAVED_UNASSIGNED',before=before,after=after,other_lods_exact=True,far_leaves_trunk_exact=True,buffers=buffers,asset=str(asset),sha256=N.sha(asset),production_accepted=False);N.write(H/'native-import.json',record);verify();result.update(result=record['result'],triangles=after['triangles'])
  elif mode.startswith('SELECT_'):
   assert s;verify();select(mode[7:].lower());result.update(result='DISTANT_BRANCH_PREVIEW_SELECTED',selected=s['selected'])
  elif mode.startswith('POSE_'):
   assert s;verify();name=mode[5:].lower();v=read(H/'views.json')[name];p=U.Vector(*v['position_cm'])
   if 'target_cm' in v:rot=U.MathLibrary.find_look_at_rotation(p,U.Vector(*v['target_cm']))
   else:
    pitch,yaw,roll=v['rotation_deg'];rot=U.Rotator(pitch=pitch,yaw=yaw,roll=roll)
   ed.set_level_viewport_camera_info(p,rot);level.editor_set_game_view(True);level.editor_invalidate_viewports();result.update(result='POSE_SET',position_cm=N.xyz(p),rotation=[rot.pitch,rot.yaw,rot.roll])
  elif mode=='TIMING':
   assert s and s['selected']=='baseline';verify();return runpy.run_path(str(H/'perf.py'))['start'](N,s,out,run_id,verify,select)
  elif mode=='INSPECT_WIND':
   assert s and s['selected']=='baseline';verify();W=N.module('new_island_water_native');rows={}
   component=U.find_object(None,spec['component']);assert not component.get_material(2).get_editor_property('two_sided'),'Effective component branch material must be one-sided'
   for path in [component.get_material(i).get_path_name() for i in range(component.get_num_materials())]:
    mat=U.load_asset(path);signature,graph=W.graph_proof(N,mat);rows[path]=dict(signature=signature,graph=graph,max_displacement=str(mat.get_editor_property('max_world_position_offset_displacement')))
   N.write(H/'current-wind-materials.json',rows);verify();result.update(result='CURRENT_WIND_GRAPHS_INSPECTED',materials=len(rows))
  elif mode=='LOG':
   assert s;verify();p,r=ed.get_level_viewport_camera_info();marker='AAA190_FOLIAGE_FRAME '+run_id+' '+s['selected'];U.log(marker);U.SystemLibrary.execute_console_command(ed.get_editor_world(),'foliage.LogFoliageFrame');level.editor_invalidate_viewports();result.update(result='NATIVE_FOLIAGE_FRAME_REQUESTED',marker=marker,camera=dict(position_cm=N.xyz(p),rotation_deg=[r.pitch,r.yaw,r.roll]),selection=s['selected'])
  elif mode=='MOTION':
   assert s;verify();return runpy.run_path(str(H/'motion.py'))['start'](N,s,out,run_id,observe)
  elif mode=='CLOSE':
   assert s;select('baseline');assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);N.clean_world();verify();ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);result.update(result='DISTANT_BRANCH_PRODUCTION_RESTORED_CLOSED');N.write(out/'result.json',result);U.SystemLibrary.execute_console_command(ed.get_editor_world(),'QUIT_EDITOR');return json.dumps(result)
  else:raise ValueError(mode)
  N.write(out/'result.json',result);return json.dumps(result)
 except Exception:result.update(error=traceback.format_exc());N.write(out/'result.json',result);raise
