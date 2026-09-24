"""Promote only the exact reviewed reflection material and verify the complete saved world."""
from pathlib import Path
import json,gzip,re,copy,os,traceback
H=Path(__file__).parent;P=H.with_name('reflection-delivery-v001');Q=H.with_name('water-normal-diagnosis-v001');KEY='_island02_water_facet_delivery1'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def norm(v):return json.loads(re.sub(r'0x[0-9A-Fa-f]+','ADDR',json.dumps(v)))
def world(p):return norm(json.loads(gzip.decompress(p.read_bytes())))
def main(N,mode,run_id):
 U=N.U;V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit');W=N.module('new_island_water_native');ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);observe=lambda:norm(O.observe(U,V));s=getattr(U,KEY,None)
 assert os.getpid() in {read(p)['pid'] for p in (N.ROOT/'gates/mcp').glob('aaa160-water-facet-delivery-native-*/editor-process.json')}
 out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False);(out/'executed-helper.py').write_bytes(Path(__file__).read_bytes());r=dict(result='FAIL',mode=mode,pid=os.getpid(),whole_goal_accepted=False)
 canonical=lambda:H if (H/'production-manifest.json').exists() else P
 mapfile=N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap';built=mapfile.with_name('L_IslandJourney_V1_BuiltData.uasset');q=read(Q/'WaterFacet01.json')
 def verify_assets():
  qualified=read(H.with_name('water-facet-qualification-v001')/'candidate-status.json');assert qualified['result']=='WATER_FACET_01_QUALIFIED_FOR_DELIVERY';assert q['signature']==qualified['signature']
  for path,digest in q['packages'].items():assert N.sha(N.ROOT/path)==digest,path
  mat=U.load_asset(q['parent']);mi=U.load_asset(q['material']);assert mi.get_editor_property('parent')==mat;sig,graph=W.graph_proof(N,mat);assert sig==q['signature'];V.C.equal(graph,q['graph'],'Qualified full reflection graph')
  for key,value in q['instance_parameters'].items():V.C.equal([v.export_text() for v in mi.get_editor_property(key)],value,'Saved instance '+key)
  original=U.load_asset(read(P/'production-manifest.json')['water'].replace('MI_ReflectionFilter01','M_ReflectionFilter01'));original_nodes={n.get_name():n for n in U.MaterialEditingLibrary.get_material_expressions(original)};bindings={}
  for node in U.MaterialEditingLibrary.get_material_expressions(mat):
   if node.get_class().get_name() not in ('MaterialExpressionTextureObject','MaterialExpressionTextureSample','MaterialExpressionTextureSampleParameter2D'):continue
   value=node.get_editor_property('texture');prior=original_nodes[node.get_name()].get_editor_property('texture');assert value==prior,node.get_name();bindings[node.get_name()]=value.get_path_name() if value else None
  assert len(bindings)==11 and len([n for n in bindings if n.startswith('MaterialExpressionTextureObject_')])==6
  N.write(H/('texture-bindings-'+str(os.getpid())+'.json'),dict(result='ALL_WATER_TEXTURE_BINDINGS_EXACT',packages=q['packages'],bindings=bindings,prior_parent=original.get_path_name(),parent=mat.get_path_name(),scope='Explicit texture properties including all6TextureObject expressions; generic graph reader omits their properties. Read-only comparison to preserved original parent.'))
  return mi
 def verify():
  N.clean_world(False);V.C.equal(observe(),s['after'],'Exact declared625world');saved=read(canonical()/'production-manifest.json');assert N.sha(mapfile)==saved['map_sha256'];assert N.sha(built)==saved['built_data_sha256']
  for p,d in saved['packages'].items():assert N.sha(N.ROOT/p)==d,p
 try:
  if mode=='OPEN':
   assert not s;N.clean_world();actual=observe();V.C.equal(actual,world(canonical()/'production-world.json.gz'),'Current canonical625world');verify_assets();c=read(H.with_name('lagoon-light-delivery-v001')/'water-inspection.json');s=dict(pid=os.getpid(),before=actual,after=copy.deepcopy(actual),camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view(),actor=c['actor'],component=c['component'],promoted=canonical()==H);setattr(U,KEY,s);r.update(result='REFLECTION_DELIVERY_CURRENT_VERIFIED',actors=625,promoted=s['promoted'],binding=U.find_object(None,c['component']).get_material(0).get_path_name(),signature=q['signature']);N.write(H/('inspection-'+str(os.getpid())+'.json'),r)
  else:
   assert s and s['pid']==os.getpid();verify()
   if mode=='PROMOTE':
    assert not s['promoted'];mi=verify_assets();assert read(H/'preservation-prepromotion.json')['result']=='INTEGRATED_PRESERVATION_PASS';backup=H/'JourneyBeforeWaterFacet.umap.rollback';assert not backup.exists();backup.write_bytes(mapfile.read_bytes());assert N.sha(backup)==read(P/'production-manifest.json')['map_sha256'];N.write(H/'promotion-pending.json',dict(backup=str(backup),sha256=N.sha(backup)))
    c=U.find_object(None,s['component']);c.get_owner().modify();c.modify();c.set_material(0,mi);row=s['after']['actors'][s['actor']]['components'][s['component']];row['materials'][0]=mi.get_path_name();row['override_materials'][0]=mi.get_path_name();V.C.equal(observe(),s['after'],'Only sea material slot changed');assert level.save_current_level();assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);V.C.equal(observe(),s['after'],'Saved/reopened exact625world');N.clean_world();(H/'production-world.json.gz').write_bytes(gzip.compress(json.dumps(observe()).encode(),mtime=0))
    saved=read(P/'production-manifest.json');saved.update(result='WATER_FACET_PRODUCTION_SAVED_REOPENED',map_sha256=N.sha(mapfile),prior_production=str(P/'production-manifest.json'),water=mi.get_path_name(),water_graph_signature=q['signature'],package_pending=True,whole_goal_accepted=False)
    saved['packages']={p:d for p,d in saved['packages'].items() if not p.endswith(('/M_ReflectionFilter01.uasset','/MI_ReflectionFilter01.uasset'))};saved['packages'].update(q['packages']);assert len(saved['packages'])==24
    for key in ('package','package_sha256'):saved.pop(key,None)
    N.write(H/'production-manifest.json',saved);s.update(before=copy.deepcopy(s['after']),promoted=True);r.update(result=saved['result'],map_sha256=saved['map_sha256'])
   elif mode.startswith('POSE_'):
    import math
    cfg=read(H.with_name('massing-v035')/'runtime-config.json');v=read(H/'views.json')[mode.removeprefix('POSE_').lower()];pos=N.local_world(cfg,v['position']);d=N.local_world(cfg,v['target'])-pos;rot=U.Rotator(pitch=math.degrees(math.atan2(d.z,math.hypot(d.x,d.y))),yaw=math.degrees(math.atan2(d.y,d.x)),roll=0);ed.set_level_viewport_camera_info(pos,rot);level.editor_set_game_view(True);level.editor_invalidate_viewports();r.update(result='POSE_SET_NO_CAPTURE',camera_cm=N.xyz(ed.get_level_viewport_camera_info()[0]))
   elif mode.startswith('VIEW_'):
    cfg=read(H.with_name('massing-v035')/'runtime-config.json');cfg['review_cameras_local_m']=read(Q/'views.json');r.update(N.capture_view(cfg,out,mode.removeprefix('VIEW_').lower()))
   elif mode=='CLOSE':
    assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);s['after']=copy.deepcopy(s['before']);verify();N.clean_world();ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);r['result']='REFLECTION_DELIVERY_CLOSED';N.write(out/'result.json',r);U.SystemLibrary.execute_console_command(ed.get_editor_world(),'QUIT_EDITOR');return json.dumps(r)
   else:raise ValueError(mode)
  verify();N.write(out/'result.json',r);return json.dumps(r)
 except Exception:r['error']=traceback.format_exc();N.write(out/'result.json',r);raise
