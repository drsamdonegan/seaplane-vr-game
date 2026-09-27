"""Unassigned near-leaf prototype and reversible single-group native preview."""
from pathlib import Path
import json, gzip, re, os, copy, runpy, traceback, array
H=Path(__file__).parent
KEY='_near_leaf_187'
DEST='/Game/SeaplaneVR/Islands/Island02/NearLeafGeometry_V1Trial/SM_Island02_NearLeafGeometry02'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def normal(x):return json.loads(re.sub(r'0x[0-9A-Fa-f]+','ADDR',json.dumps(x)))
def main(N,mode,run_id):
 U=N.U;sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem);ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem)
 V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit');I=N.module('import_s21')
 T=runpy.run_path(str(H.with_name('terrain-distance-v001')/'mesh-tools.py'))
 B=runpy.run_path(str(H.with_name('canopy-distance-v001')/'mesh-tools.py'))
 cfg=read(H/'config.json');assert os.getpid()==read(N.ROOT/'gates/mcp/aaa187-near-leaf-native-1/editor-process.json')['pid']
 s=getattr(U,KEY,None)
 if mode in ('MOTION_STATUS','MOTION_CANCEL'):
  assert s and s.get('motion')
  if mode=='MOTION_CANCEL' and s['motion']['active']:s['motion']['finish']('Explicit cancellation')
  return json.dumps(s['motion']['record'])
 assert not s or not s.get('motion',{}).get('active')
 N.clean_world(mode=='OPEN');out=H/run_id;out.mkdir(exist_ok=False)
 (out/'executed-helper.py').write_bytes(Path(__file__).read_bytes());r=dict(mode=mode,pid=os.getpid())
 def observe():return normal(O.observe(U,V))
 def verify():
  V.C.equal(observe(),s['after'],'Only single declared canopy mesh preview')
  assert N.sha(N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap')=='7dd1ae6abcef653c3a1b4846b6880a99966d77bce6043e8f55ad1a863c0c42c7'
 def select(candidate):
  c=U.find_object(None,s['component']);target=DEST if candidate else cfg['native_mesh'];mesh=U.load_asset(target)
  assert mesh
  if c.static_mesh!=mesh:assert c.set_static_mesh(mesh)
  s['after']=copy.deepcopy(s['before']);s['after']['actors'][s['actor']]['components'][s['component']]['mesh']=mesh.get_path_name();s['selected']=candidate;verify()
 try:
  if mode=='OPEN':
   assert not s;before=observe();expected=normal(json.loads(gzip.decompress((H.with_name('sky-streak-v001')/'production-world.json.gz').read_bytes())))
   V.C.equal(before,expected,'Fresh full delivered production world')
   actor,a=next((p,a) for p,a in before['actors'].items() if a['label']=='NAV_Veg_SM_Veg_broadleaf_a_00')
   component,row=next((p,c) for p,c in a['components'].items() if c.get('instance_count'))
   c=U.find_object(None,component);assert row['mesh']==cfg['native_mesh'] and row['instance_count']==281
   s=dict(before=before,after=before,actor=actor,component=component,selected=False,camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view());setattr(U,KEY,s)
   mesh=c.static_mesh;facts=T['facts'](N,mesh);s['facts']=facts
   positions=[]
   for i in range(c.get_instance_count()):
    t=c.get_instance_transform(i,world_space=True);positions.append(dict(index=i,transform=t.export_text(),position=N.xyz(t.translation),scale=N.xyz(t.scale3d)))
   N.write(H/'inspection.json',dict(actor=actor,component=component,properties=row,mesh=facts,instances=positions));verify();r.update(result='NEAR_LEAF_PRODUCTION_INSPECTED',actors=len(before['actors']),plants=281)
  elif mode=='IMPORT':
   assert s and not s['selected'];verify();original=U.load_asset(cfg['native_mesh']);before=T['facts'](N,original);V.C.equal(before,s['facts'],'Inspected source mesh')
   assert not U.EditorAssetLibrary.does_asset_exist(DEST);sig=[B['signature'](N,original,i) for i in range(4)];N.write(out/'original-signatures.json',sig)
   export=read(H/'local/export-1/manifest.json');assert N.sha(H/'local/NearLeafGeometry02.blend')==export['blend_sha256'];row=export['rows'][0];assert row['lod']==0 and N.sha(N.ROOT/row['fbx'])==row['fbx_sha256']
   mesh=U.EditorAssetLibrary.duplicate_asset(cfg['native_mesh'],DEST);assert mesh
   N.module('import_navigation_runtime').common.enable_interchange_fbx();assert sub.import_lod(mesh,0,str(N.ROOT/row['fbx']))==0
   assert len(mesh.get_editor_property('static_materials'))==4
   for i in range(4):
    mesh.set_material(i,original.get_material(i));sub.set_lod_build_settings(mesh,i,sub.get_lod_build_settings(original,i))
    for sec in range(mesh.get_num_sections(i)):sub.enable_section_collision(mesh,False,i,sec)
   assert sub.set_lod_screen_sizes(mesh,before['screen_sizes'])
   for k in ('positive_bounds_extension','negative_bounds_extension'):mesh.set_editor_property(k,original.get_editor_property(k))
   current=I.mesh_bounds(mesh);target=before['bounds'];pos=N.xyz(mesh.get_editor_property('positive_bounds_extension'));neg=N.xyz(mesh.get_editor_property('negative_bounds_extension'))
   pp=[pos[i]+target['max_cm'][i]-current['max_cm'][i] for i in range(3)];nn=[neg[i]+current['min_cm'][i]-target['min_cm'][i] for i in range(3)]
   assert min(pp+nn)>=-.001 and max(abs(a-b) for a,b in zip(pp+nn,pos+neg))<.01
   mesh.set_editor_property('positive_bounds_extension',U.Vector(*[max(0,x) for x in pp]));mesh.set_editor_property('negative_bounds_extension',U.Vector(*[max(0,x) for x in nn]))
   after=T['facts'](N,mesh);expected=copy.deepcopy(before);expected['path']=mesh.get_path_name();expected['triangles'][0]=239915
   N.write(out/'metadata-comparison.json',dict(before=before,after=after,expected=expected));V.C.equal(after,expected,'Only LOD0 leaf triangle count changes')
   actual=[B['signature'](N,mesh,i) for i in range(4)];N.write(out/'candidate-signatures.json',actual);V.C.equal(actual[1:],sig[1:],'All distant render buffers unchanged')
   # Import can reorder near vertices, so retain all near buffers for semantic comparison.
   buffers=[]
   for sec in range(mesh.get_num_sections(0)):
    vs,inds,ns,uvs,ts=U.ProceduralMeshLibrary.get_section_from_static_mesh(mesh,0,sec);files={}
    for key,typ,vals in [('positions','f',(v for p in vs for v in (p.x,p.y,p.z))),('indices','I',inds),('normals','f',(v for p in ns for v in (p.x,p.y,p.z))),('uvs','f',(v for p in uvs for v in (p.x,p.y)))]:
     f=out/f'section{sec}-{key}.bin';f.write_bytes(array.array(typ,vals).tobytes());files[key]=dict(path=str(f),sha256=N.sha(f))
    buffers.append(dict(section=sec,slot=sub.get_lod_material_slot(mesh,0,sec),vertices=len(vs),triangles=len(inds)//3,files=files))
   assert U.EditorAssetLibrary.save_loaded_asset(mesh,False)
   asset=N.ROOT/'unreal/SeaplaneVR/Content'/(DEST[6:]+'.uasset');s['candidate']=mesh.get_path_name();s['signatures']=actual
   N.write(H/'native-import.json',dict(result='NEAR_LEAF_SAVED_UNASSIGNED',before=before,after=after,far_exact=True,buffers=buffers,asset=str(asset),sha256=N.sha(asset),production_accepted=False));verify();r.update(result='NEAR_LEAF_IMPORTED_UNASSIGNED')
  elif mode=='CHECK_SAVED':
   assert s and not s['selected'];verify();record=read(H/'native-import.json');assert N.sha(Path(record['asset']))==record['sha256'];mesh=U.load_asset(DEST)
   V.C.equal(T['facts'](N,mesh),record['after'],'Saved native candidate metadata')
   V.C.equal([B['signature'](N,mesh,i) for i in range(4)],read(H/'aaa187-import/candidate-signatures.json'),'Saved full native render buffers')
   r.update(result='NEAR_LEAF_SAVED_CANDIDATE_VERIFIED',candidate=mesh.get_path_name(),sha256=record['sha256']);verify()
  elif mode in ('SELECT_CANDIDATE','SELECT_BASELINE'):
   assert s;verify()
   if mode=='SELECT_CANDIDATE':assert read(H/'native-verification.json')['result']=='NEAR_LEAF_SOURCE_NATIVE_PASS'
   select(mode=='SELECT_CANDIDATE');r.update(result='NEAR_LEAF_PREVIEW_SELECTED',candidate=s['selected'])
  elif mode.startswith('POSE_'):
   assert s;verify();name=mode[5:].lower();v=read(H/'views.json')[name];p=U.Vector(*v['position_cm']);rot=U.MathLibrary.find_look_at_rotation(p,U.Vector(*v['target_cm']))
   ed.set_level_viewport_camera_info(p,rot);level.editor_set_game_view(True);level.editor_invalidate_viewports();r.update(result='POSE_SET',position_cm=N.xyz(p),rotation=[rot.pitch,rot.yaw,rot.roll])
  elif mode=='MOTION':
   assert s;verify();return runpy.run_path(str(H/'motion.py'))['start'](N,s,out,run_id,observe)
  elif mode=='CLOSE':
   assert s;select(False);assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);N.clean_world();verify();ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);r.update(result='NEAR_LEAF_ORIGINAL_WORLD_RESTORED_CLOSED');N.write(out/'result.json',r);U.SystemLibrary.execute_console_command(ed.get_editor_world(),'QUIT_EDITOR');return json.dumps(r)
  else:raise ValueError(mode)
  N.write(out/'result.json',r);return json.dumps(r)
 except Exception:r['error']=traceback.format_exc();N.write(out/'result.json',r);raise
