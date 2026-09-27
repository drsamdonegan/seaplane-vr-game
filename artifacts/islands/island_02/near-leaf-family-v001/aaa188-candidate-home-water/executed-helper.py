"""Import measured family derivatives, then preview only declared home mesh bindings."""
from pathlib import Path
import json,gzip,re,os,copy,runpy,array,traceback
H=Path(__file__).parent;KEY='_near_leaf_family_runtime_188';DEST='/Game/SeaplaneVR/Islands/Island02/NearLeafFamily_V1Trial'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def normal(x):return json.loads(re.sub(r'0x[0-9A-Fa-f]+','ADDR',json.dumps(x)))
def main(N,mode,run_id):
 U=N.U;V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit');I=N.module('import_s21');ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem)
 assert os.getpid()==read(N.ROOT/'gates/mcp/aaa188-near-leaf-native-2/editor-process.json')['pid']
 T=runpy.run_path(str(H.with_name('terrain-distance-v001')/'mesh-tools.py'));B=runpy.run_path(str(H.with_name('canopy-distance-v001')/'mesh-tools.py'));s=getattr(U,KEY,None)
 if mode in ('STATUS','CANCEL'):
  assert s and s.get('timing')
  if mode=='CANCEL' and s['timing']['active']:s['timing']['finish']('Explicit cancellation')
  return json.dumps(s['timing']['record'])
 assert not s or not s.get('timing',{}).get('active');N.clean_world(mode=='OPEN');out=H/run_id;out.mkdir(exist_ok=False);(out/'executed-helper.py').write_bytes(Path(__file__).read_bytes());result=dict(mode=mode,pid=os.getpid())
 def observe():return normal(O.observe(U,V))
 def verify():
  V.C.equal(observe(),s['after'],'Only declared mature home mesh bindings change');assert N.sha(N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap')=='7dd1ae6abcef653c3a1b4846b6880a99966d77bce6043e8f55ad1a863c0c42c7'
 def select(variant):
  assert variant in ('baseline','pilot','all');expected=copy.deepcopy(s['before']);proof=read(H/'prepared.json');changes=[]
  if variant!='baseline':
   checked=read(H/'native-verification.json');assert checked['result']=='NEAR_LEAF_FAMILY_SOURCE_NATIVE_PASS' and set(checked['variants'])==set(proof)
  if variant=='all':assert len(proof)==18
  for row in s['groups']:
   c=U.find_object(None,row['component']);target=proof[row['name']]['after']['path'] if variant!='baseline' and row['name'] in proof else row['mesh'];mesh=U.load_asset(target)
   if c.static_mesh!=mesh:assert c.set_static_mesh(mesh)
   expected['actors'][c.get_owner().get_path_name()]['components'][row['component']]['mesh']=mesh.get_path_name();changes.append(dict(component=row['component'],mesh=mesh.get_path_name()))
  s.update(after=expected,selected=variant);verify();return changes
 try:
  if mode=='OPEN':
   assert not s;before=observe();expected=normal(json.loads(gzip.decompress((H.with_name('sky-streak-v001')/'production-world.json.gz').read_bytes())));V.C.equal(before,expected,'Fresh delivered H182 world');s=dict(before=before,after=before,groups=read(H/'family-inputs.json'),selected='baseline',camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view());setattr(U,KEY,s)
   for row in s['groups']:V.C.equal(T['facts'](N,U.load_asset(row['mesh'])),row['native_facts'],'Fresh exact original family metadata')
   prior=read(H.with_name('near-leaf-geometry-v001')/'native-import.json');assert N.sha(Path(prior['asset']))==prior['sha256'];V.C.equal(T['facts'](N,U.load_asset(prior['after']['path'])),prior['after'],'Saved prior pilot metadata')
   if not (H/'prepared.json').exists():N.write(H/'prepared.json',{'SM_Island02_CrownLOD01':dict(prior,reused_pilot=True)})
   review=[]
   for row in s['groups']:
    c=U.find_object(None,row['component']);choices=[(i,c.get_instance_transform(i,world_space=True)) for i in range(c.get_instance_count())];index,t=max(choices,key=lambda pair:pair[1].translation.y);review.append(dict(name=row['name'],index=index,position=N.xyz(t.translation),scale=N.xyz(t.scale3d),transform=t.export_text()))
   N.write(H/'review-instances.json',review)
   verify();result.update(result='NEAR_LEAF_FAMILY_RUNTIME_OPEN',groups=18,plants=3805)
  elif mode.startswith('INSPECT_PARTIAL_'):
   assert s and s['selected']=='baseline';verify();name=mode.removeprefix('INSPECT_PARTIAL_');spec=next(x for x in s['groups'] if x['name']==name);ex=read(H/name/'export-1/manifest.json')['rows'][0];mesh=U.load_asset(DEST+'/'+ex['name']);original=U.load_asset(spec['mesh']);assert mesh
   info=dict(name=name,candidate=T['facts'](N,mesh),original=T['facts'](N,original),candidate_extensions={k:N.xyz(mesh.get_editor_property(k)) for k in ['positive_bounds_extension','negative_bounds_extension']},original_extensions={k:N.xyz(original.get_editor_property(k)) for k in ['positive_bounds_extension','negative_bounds_extension']},dirty_content=[x.get_path_name() for x in U.EditorLoadingAndSavingUtils.get_dirty_content_packages()]);N.write(H/name/'partial-inspection.json',info);result.update(result='PARTIAL_NATIVE_IMPORT_INSPECTED',name=name)
  elif mode.startswith(('IMPORT_','RECOVER_')):
   assert s and s['selected']=='baseline';verify();name=mode.split('_',1)[1];spec=next(x for x in s['groups'] if x['name']==name);folder=H/name;manifest=read(folder/'manifest.json');assert read(folder/'surface-summary.json')['result']=='VARIANT_INDEPENDENT_SURFACE_SAMPLES_PASS';export=read(folder/'export-1/manifest.json');assert N.sha(folder/'NearLeafFamily03.blend')==export['blend_sha256']==manifest['blend_sha256'];ex=export['rows'][0];assert ex['lod']==0 and N.sha(N.ROOT/ex['fbx'])==ex['fbx_sha256']
   original=U.load_asset(spec['mesh']);before=T['facts'](N,original);V.C.equal(before,spec['native_facts'],'Inspected source metadata');dest=DEST+'/'+ex['name'];old=[B['signature'](N,original,i) for i in range(4)];N.write(out/'original-signatures.json',old)
   if mode.startswith('RECOVER_'):
    inspected=read(folder/'partial-inspection.json');mesh=U.load_asset(dest);V.C.equal(T['facts'](N,mesh),inspected['candidate'],'Only inspected partial import recovered')
   else:
    assert not U.EditorAssetLibrary.does_asset_exist(dest);mesh=U.EditorAssetLibrary.duplicate_asset(spec['mesh'],dest);assert mesh;N.module('import_navigation_runtime').common.enable_interchange_fbx();assert sub.import_lod(mesh,0,str(N.ROOT/ex['fbx']))==0
   assert len(mesh.get_editor_property('static_materials'))==4
   for i in range(4):
    mesh.set_material(i,original.get_material(i));sub.set_lod_build_settings(mesh,i,sub.get_lod_build_settings(original,i))
    for sec in range(mesh.get_num_sections(i)):sub.enable_section_collision(mesh,False,i,sec)
   assert sub.set_lod_screen_sizes(mesh,before['screen_sizes'])
   for key in ['positive_bounds_extension','negative_bounds_extension']:mesh.set_editor_property(key,original.get_editor_property(key))
   # Interchange's LOD0 import can reset imported bounds to LOD0 alone. The
   # original envelope includes lower LODs. Prove that source of the discrepancy
   # and restore exactly the original envelope, never an arbitrary new margin.
   def geometry_bounds(m):
    rows=[]
    for lod in range(m.get_num_lods()):
     low=[float('inf')]*3;high=[-float('inf')]*3
     for sec in range(m.get_num_sections(lod)):
      data=U.ProceduralMeshLibrary.get_section_from_static_mesh(m,lod,sec)
      for v in data[0]:
       for j,x in enumerate((v.x,v.y,v.z)):low[j]=min(low[j],x);high[j]=max(high[j],x)
     rows.append(dict(min_cm=low,max_cm=high))
    return rows
   original_geometry=geometry_bounds(original);candidate_geometry=geometry_bounds(mesh)
   for x,y in zip(original_geometry,candidate_geometry):
    assert max(abs(a-b) for k in ['min_cm','max_cm'] for a,b in zip(x[k],y[k]))<.0001,'Every LOD geometry envelope retained'
   bounds=I.mesh_bounds(mesh);target=before['bounds'];p=N.xyz(mesh.get_editor_property('positive_bounds_extension'));n=N.xyz(mesh.get_editor_property('negative_bounds_extension'));union=dict(min_cm=[min(x['min_cm'][i] for x in original_geometry) for i in range(3)],max_cm=[max(x['max_cm'][i] for x in original_geometry) for i in range(3)])
   assert max(abs(target['min_cm'][i]-(union['min_cm'][i]-n[i])) for i in range(3))<.001 and max(abs(target['max_cm'][i]-(union['max_cm'][i]+p[i])) for i in range(3))<.001,'Original bounds explained by all LODs plus original extension'
   for k,ext,sign in [('min_cm',n,-1),('max_cm',p,1)]:
    assert all(min(abs(bounds[k][i]-(source[k][i]+sign*ext[i])) for source in [union,candidate_geometry[0]])<.001 for i in range(3)),'Imported bounds must be explained by retained geometry'
   pp=[p[i]+target['max_cm'][i]-bounds['max_cm'][i] for i in range(3)];nn=[n[i]+bounds['min_cm'][i]-target['min_cm'][i] for i in range(3)];assert min(pp+nn)>=-.001
   N.write(out/'bounds-restoration.json',dict(original_geometry=original_geometry,candidate_geometry=candidate_geometry,union=union,original=target,imported=bounds,positive_before=p,negative_before=n,positive_after=pp,negative_after=nn))
   mesh.set_editor_property('positive_bounds_extension',U.Vector(*[max(0,x) for x in pp]));mesh.set_editor_property('negative_bounds_extension',U.Vector(*[max(0,x) for x in nn]));after=T['facts'](N,mesh);expected=copy.deepcopy(before);expected['path']=mesh.get_path_name();expected['triangles'][0]=ex['triangles'];N.write(out/'metadata.json',dict(before=before,after=after));V.C.equal(after,expected,'Only authored near triangle count changes')
   actual=[B['signature'](N,mesh,i) for i in range(4)];N.write(out/'candidate-signatures.json',actual);V.C.equal(actual[1:],old[1:],'All distant render buffers exact')
   for slot in [0,2]:V.C.equal(next(x for x in actual[0]['sections'] if x['slot']==slot),next(x for x in old[0]['sections'] if x['slot']==slot),'Exact bark/twig render buffers')
   V.C.equal(actual[0]['colors'],old[0]['colors'],'Near colors unchanged');buffers=[]
   for sec in range(mesh.get_num_sections(0)):
    vs,ix,ns,uvs,ts=U.ProceduralMeshLibrary.get_section_from_static_mesh(mesh,0,sec);files={}
    for key,typ,values in [('positions','f',(v for p in vs for v in [p.x,p.y,p.z])),('indices','I',ix),('normals','f',(v for p in ns for v in [p.x,p.y,p.z])),('uvs','f',(v for p in uvs for v in [p.x,p.y]))]:
     f=out/f'section{sec}-{key}.bin';f.write_bytes(array.array(typ,values).tobytes());files[key]=dict(path=str(f),sha256=N.sha(f))
    buffers.append(dict(section=sec,slot=sub.get_lod_material_slot(mesh,0,sec),triangles=len(ix)//3,vertices=len(vs),files=files))
   assert U.EditorAssetLibrary.save_loaded_asset(mesh,False);asset=N.ROOT/'unreal/SeaplaneVR/Content'/(dest[6:]+'.uasset');record=dict(result='NEAR_LEAF_FAMILY_VARIANT_IMPORTED_SAVED_UNASSIGNED',name=name,before=before,after=after,far_exact=True,wood_exact=True,buffers=buffers,asset=str(asset),sha256=N.sha(asset),production_accepted=False);N.write(folder/'native-import.json',record);proof=read(H/'prepared.json');assert name not in proof;proof[name]=record;N.write(H/'prepared.json',proof);verify();result.update(result=record['result'],name=name,completed=len(proof))
  elif mode in ('SELECT_BASELINE','SELECT_PILOT','SELECT_ALL'):
   assert s;verify();changes=select(mode[7:].lower());N.write(out/'assignments.json',changes);result.update(result='NEAR_LEAF_FAMILY_PREVIEW_SELECTED',selected=s['selected'])
  elif mode.startswith('POSE_'):
   assert s;verify();name=mode[5:].lower();custom=read(H/'views.json') if (H/'views.json').exists() else {}
   if name in custom:
    v=custom[name];p=U.Vector(*v['position_cm']);rot=U.MathLibrary.find_look_at_rotation(p,U.Vector(*v['target_cm']))
   else:
    v=next(v for v in read(N.ROOT/'gates/journey-package/runtime-home-refresh-review-1/review-plan.json')['views'] if v['name']==name);p=U.Vector(*v['position_cm']);pitch,yaw,roll=v['rotation_deg'];rot=U.Rotator(pitch=pitch,yaw=yaw,roll=roll)
   ed.set_level_viewport_camera_info(p,rot);level.editor_set_game_view(True);level.editor_invalidate_viewports();result.update(result='POSE_SET',position_cm=N.xyz(p),rotation=[rot.pitch,rot.yaw,rot.roll])
  elif mode=='TIMING_PILOT':
   assert len(read(H/'prepared.json'))==4
   assert s and s['selected']=='baseline';verify();return runpy.run_path(str(H/'perf.py'))['start'](N,s,out,run_id,verify,select)
  elif mode=='CLOSE':
   assert s;select('baseline');assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);N.clean_world();verify();ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);result.update(result='NEAR_LEAF_FAMILY_PRODUCTION_RESTORED_CLOSED');N.write(out/'result.json',result);U.SystemLibrary.execute_console_command(ed.get_editor_world(),'QUIT_EDITOR');return json.dumps(result)
  else:raise ValueError(mode)
  N.write(out/'result.json',result);return json.dumps(result)
 except Exception:result.update(error=traceback.format_exc());N.write(out/'result.json',result);raise
