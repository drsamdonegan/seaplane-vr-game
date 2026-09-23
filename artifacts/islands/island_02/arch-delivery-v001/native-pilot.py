"""Deliver the qualified arch terrain and wet shader, preserving the complete world."""
from pathlib import Path
import json,gzip,re,copy,os,traceback,math
H=Path(__file__).parent;P=H.with_name('water-facet-delivery-v001');G=H.with_name('arch-continuity-v001');Q=H.with_name('arch-shader-v001');KEY='_island02_arch_delivery1'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def norm(v):return json.loads(re.sub(r'0x[0-9A-Fa-f]+','ADDR',json.dumps(v)))
def world(p):return norm(json.loads(gzip.decompress(p.read_bytes())))
def main(N,mode,run_id):
 U=N.U;V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit');W=N.module('new_island_water_native');ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);observe=lambda:norm(O.observe(U,V));s=getattr(U,KEY,None)
 assert os.getpid() in {read(p)['pid'] for p in (N.ROOT/'gates/mcp').glob('aaa170-arch-delivery-native-*/editor-process.json')}
 out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False);(out/'executed-helper.py').write_bytes(Path(__file__).read_bytes());r=dict(result='FAIL',mode=mode,pid=os.getpid(),whole_goal_accepted=False)
 canonical=lambda:H if (H/'production-manifest.json').exists() else P
 mapfile=N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap';built=mapfile.with_name('L_IslandJourney_V1_BuiltData.uasset');q=read(Q/'candidate.json');meshpath=read(G/'native-import.json')['asset']
 def verify_assets():
  assert read(Q/'preservation.json')['result']=='SHADER_STUDY_VERIFIED_PRODUCTION_EXACT';assert read(G/'collision-proof.json')['result']=='AFFECTED_PATCH_AND_ARCH_STATIC_PASS';assert read(Q/'specialization-proof.json')['result']=='SPECIALIZATION_DOMAIN_AND_GRAPH_PASS'
  for path,digest in {**q['packages'],**read(G/'fresh-proof-24216.json')['packages']}.items():assert N.sha(N.ROOT/path)==digest,path
  source=read(G/'source-manifest.json');assert N.sha(Path(source['source']))==source['sha256'] and source['clean'];exp=read(G/'export-manifest.json');assert N.sha(Path(exp['fbx']))==exp['fbx_sha256']
  mesh=U.load_asset(meshpath);lod=read(G/'lod-build.json');sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem);assert mesh.get_num_lods()==3 and [mesh.get_num_triangles(i) for i in range(3)]==lod['after']['triangles'];assert list(sub.get_lod_screen_sizes(mesh))==lod['after']['screens'];assert U.EditorAssetLibrary.get_metadata_tag(mesh,'SeaplaneVR.SourceFbxSha256')==exp['fbx_sha256']
  mat=U.load_asset(q['parent']);assert W.graph_proof(N,mat)[0]==q['signature'];instances=[];E=U.MaterialEditingLibrary
  for item in q['instances']:
   mi=U.load_asset(item['material']);assert mi.get_editor_property('parent')==mat
   params={k:{str(n):N.module('probe_production_water').encode(getattr(E,'get_material_instance_'+k+'_parameter_value')(mi,n)) for n in getattr(E,'get_'+k+'_parameter_names')(mi)} for k in ('scalar','vector','texture')};assert params==item['parameters'];instances.append(mi)
  old=U.load_asset(read(G/'candidate.json')['parent']);nodes={n.get_name():n for n in E.get_material_expressions(old)};bindings={}
  for node in E.get_material_expressions(mat):
   if node.get_class().get_name().startswith(('MaterialExpressionTextureObject','MaterialExpressionTextureSample')):
    texture=node.get_editor_property('texture');assert texture==nodes[node.get_name()].get_editor_property('texture');bindings[node.get_name()]=texture.get_path_name() if texture else None
  N.write(H/('arch-texture-bindings-'+str(os.getpid())+'.json'),dict(result='ALL_ARCH_TEXTURE_BINDINGS_EXACT',parent=q['parent'],bindings=bindings,packages=q['packages']))
  return mesh,instances
 def verify():
  N.clean_world(False);V.C.equal(observe(),s['after'],'Exact declared625world');saved=read(canonical()/'production-manifest.json');assert N.sha(mapfile)==saved['map_sha256'] and N.sha(built)==saved['built_data_sha256']
  for p,d in saved['packages'].items():assert N.sha(N.ROOT/p)==d,p
 try:
  if mode=='OPEN':
   assert not s;N.clean_world();actual=observe();V.C.equal(actual,world(canonical()/'production-world.json.gz'),'Current canonical625world');verify_assets();actor=next(k for k,v in actual['actors'].items() if v['label']=='Island02_Continuous69_Diagnostic');component=next(k for k,v in actual['actors'][actor]['components'].items() if v.get('mesh'));s=dict(pid=os.getpid(),before=actual,after=copy.deepcopy(actual),camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view(),actor=actor,component=component,promoted=canonical()==H);setattr(U,KEY,s);r.update(result='ARCH_DELIVERY_CURRENT_VERIFIED',actors=len(actual['actors']),promoted=s['promoted'],mesh=actual['actors'][actor]['components'][component]['mesh'],signature=q['signature']);N.write(H/('inspection-'+str(os.getpid())+'.json'),r)
  else:
   assert s and s['pid']==os.getpid();verify()
   if mode=='PROMOTE':
    assert not s['promoted'];mesh,instances=verify_assets();assert read(H/'preservation-prepromotion.json')['result']=='INTEGRATED_PRESERVATION_PASS';backup=H/'JourneyBeforeArchContinuity.umap.rollback';assert not backup.exists();backup.write_bytes(mapfile.read_bytes());assert N.sha(backup)==read(P/'production-manifest.json')['map_sha256'];N.write(H/'promotion-pending.json',dict(backup=str(backup),sha256=N.sha(backup)))
    c=U.find_object(None,s['component']);row=s['after']['actors'][s['actor']]['components'][s['component']];before=copy.deepcopy(row);assert len(before['materials'])==5 and len(before['override_materials'])<=5;c.get_owner().modify();c.modify();assert c.set_static_mesh(mesh) or c.static_mesh==mesh
    for i,mi in enumerate(instances,5):c.set_material(i,mi)
    row['mesh']=mesh.get_path_name();row['materials']=before['materials']+[x.get_path_name() for x in instances];row['override_materials']=before['override_materials']+[None]*(5-len(before['override_materials']))+[x.get_path_name() for x in instances]
    V.C.equal(observe(),s['after'],'Only terrain mesh and two appended material bindings change');assert level.save_current_level();assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);V.C.equal(observe(),s['after'],'Saved/reopened exact625world');N.clean_world();(H/'production-world.json.gz').write_bytes(gzip.compress(json.dumps(observe()).encode(),mtime=0))
    saved=read(P/'production-manifest.json');oldmesh=saved['mesh'];saved.update(result='ARCH_CONTINUITY_PRODUCTION_SAVED_REOPENED',map_sha256=N.sha(mapfile),prior_production=str(P/'production-manifest.json'),mesh=mesh.get_path_name(),source=read(G/'source-manifest.json'),terrain_render_source=str(G/'lod-build.json'),arch_shader=q['parent'],arch_shader_signature=q['signature'],arch_materials=[x.get_path_name() for x in instances],arch_qualification=[str(G/'REVIEW.md'),str(Q/'REVIEW.md')],package_pending=True,whole_goal_accepted=False)
    oldfile='unreal/SeaplaneVR/Content/'+oldmesh.split('.')[0][6:]+'.uasset';saved['packages'].pop(oldfile)
    for p,d in read(G/'fresh-proof-24216.json')['packages'].items():
     if p.endswith(('/SM_Island02_ArchContinuity01.uasset','/M_ArchContinuity01.uasset','/MI_ArchContinuityRock01.uasset','/MI_ArchContinuityBed01.uasset')):saved['packages'][p]=d
    saved['packages'].update(q['packages']);assert len(saved['packages'])==30
    for key in ('package','package_sha256'):saved.pop(key,None)
    N.write(H/'production-manifest.json',saved);N.write(H/'declared-change.json',dict(actor=s['actor'],component=s['component'],before=before,after=row,scope='Only mesh and appended materials/overrides5/6 differ; firstfive production overrides preserved. All other observed625world fields exact.'))
    s.update(before=copy.deepcopy(s['after']),promoted=True);r.update(result=saved['result'],map_sha256=saved['map_sha256'])
   elif mode.startswith('POSE_'):
    cfg=read(H.with_name('massing-v035')/'runtime-config.json');v=read(H/'views.json')[mode.removeprefix('POSE_').lower()];pos=N.local_world(cfg,v['position']);d=N.local_world(cfg,v['target'])-pos;rot=U.Rotator(pitch=math.degrees(math.atan2(d.z,math.hypot(d.x,d.y))),yaw=math.degrees(math.atan2(d.y,d.x)),roll=0);ed.set_level_viewport_camera_info(pos,rot);level.editor_set_game_view(True);level.editor_invalidate_viewports();r.update(result='POSE_SET_NO_CAPTURE',camera_cm=N.xyz(ed.get_level_viewport_camera_info()[0]))
   elif mode=='CLOSE':
    assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);s['after']=copy.deepcopy(s['before']);verify();N.clean_world();ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);r['result']='ARCH_DELIVERY_CLOSED';N.write(out/'result.json',r);U.SystemLibrary.execute_console_command(ed.get_editor_world(),'QUIT_EDITOR');return json.dumps(r)
   else:raise ValueError(mode)
  verify();N.write(out/'result.json',r);return json.dumps(r)
 except Exception:r['error']=traceback.format_exc();N.write(out/'result.json',r);raise
