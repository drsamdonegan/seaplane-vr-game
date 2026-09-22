"""Save the already-qualified shoreline world; no regeneration or new art changes."""
from pathlib import Path
import json,gzip,re,os,copy,runpy,traceback
H=Path(__file__).parent;P=H.with_name('canopy-distance-delivery-v001');Q=H.with_name('shore-delivery-v002');KEY='_island02_shore_release1'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def norm(x):return json.loads(re.sub(r'0x[0-9A-Fa-f]+','ADDR',json.dumps(x)))
def world(h):return norm(json.loads(gzip.decompress((h/'production-world.json.gz').read_bytes())))
def main(N,mode,run_id):
 U=N.U;V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit');ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);observe=lambda:norm(O.observe(U,V));s=getattr(U,KEY,None)
 assert os.getpid() in {read(p)['pid'] for p in (N.ROOT/'gates/mcp').glob('aaa145-shore-release-native-*/editor-process.json')}
 out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False);(out/'executed-helper.py').write_bytes(Path(__file__).read_bytes());r=dict(result='FAIL',mode=mode,pid=os.getpid(),whole_goal_accepted=False)
 canonical=lambda:H if (H/'production-manifest.json').exists() else P
 mapfile=N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap'
 built=mapfile.with_name('L_IslandJourney_V1_BuiltData.uasset')
 def verify():
  N.clean_world(False);V.C.equal(observe(),norm(s['after']),'Exact625 actor qualified world');saved=read(canonical()/'production-manifest.json');assert N.sha(mapfile)==saved['map_sha256'];assert N.sha(built)==saved['built_data_sha256']
 try:
  if mode=='OPEN':
   assert not s;N.clean_world();actual=observe();V.C.equal(actual,world(canonical()),'Canonical625world exact');saved=read(canonical()/'production-manifest.json')
   packages={**saved['packages'],**read(Q/'candidate-packages.json')['packages'],**read(Q/'lod-saved.json')['packages']}
   for p,d in packages.items():assert N.sha(N.ROOT/p)==d,p
   for p in packages:assert U.load_asset('/Game/'+p.split('/Content/')[1].removesuffix('.uasset'))
   group=read(H/'group.json');s=dict(pid=os.getpid(),before=actual,after=copy.deepcopy(actual),group=group,terrain=group['component'],selected='Original',saved=canonical()==H,camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view());setattr(U,KEY,s)
   W=runpy.run_path(str(H/'water-native.py'));R=N.module('probe_production_water')
   for q in read(H/'depth-balance-manifest.json')['records']:
    mi=U.load_asset(q['candidate']);assert W['parameters'](U,R,mi)==q['after'];assert mi.get_editor_property('parent').get_path_name()==q['parent']
   mesh=U.load_asset('/Game/SeaplaneVR/Islands/Island02/ShoreDistance_V1Trial/SM_Island02_ShoreGrade01');assert [mesh.get_num_triangles(i) for i in range(mesh.get_num_lods())]==[3045530,1522764,761382];assert U.EditorAssetLibrary.get_metadata_tag(mesh,'SeaplaneVR.SourceFbxSha256')==read(H/'export-manifest.json')['fbx_sha256']
   assert N.module('new_island_water_native').graph_proof(N,U.load_asset(saved['water']).get_editor_property('parent'))[0]==saved['water_graph_signature']
   r.update(result='SHORE_RELEASE_CURRENT_VERIFIED',canonical=str(canonical()),actors=625,packages=len(packages),production_saved=s['saved']);N.write(H/('inspection-'+str(os.getpid())+'.json'),r)
  else:
   assert s and s['pid']==os.getpid();verify()
   if mode=='APPLY':
    assert not s['saved'];r.update(runpy.run_path(str(H/'candidate-native.py'))['run'](N,s,H,'APPLY',out,observe,verify));V.C.equal(observe(),norm(json.loads(gzip.decompress((Q/'world-candidate.json.gz').read_bytes()))),'Exact previously qualified shoreline candidate')
   elif mode=='PROMOTE':
    assert s['selected']=='ShoreGrade01' and not s['saved'];assert read(H/'preservation-prepromotion.json')['result']=='INTEGRATED_PRESERVATION_PASS';assert read(Q/'preservation.json')['result']=='INTEGRATED_CANDIDATE_PRESERVATION_PASS'
    V.C.equal(observe(),norm(json.loads(gzip.decompress((Q/'world-candidate.json.gz').read_bytes()))),'Qualified world unchanged before save')
    old=read(P/'production-manifest.json');backup=H/'JourneyBeforeShoreRelease.umap.rollback';assert not backup.exists();backup.write_bytes(mapfile.read_bytes());assert N.sha(backup)==old['map_sha256'];N.write(H/'promotion-pending.json',dict(backup=str(backup),sha256=N.sha(backup),candidate_world_sha256=N.sha(Q/'world-candidate.json.gz')))
    assert level.save_current_level();assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);V.C.equal(observe(),norm(s['after']),'Qualified shoreline saved/reopened exact');N.clean_world();assert N.sha(built)==old['built_data_sha256'];(H/'production-world.json.gz').write_bytes(gzip.compress(json.dumps(observe()).encode(),mtime=0))
    w=read(H/'water-manifest.json');depth=read(H/'depth-balance-manifest.json')['records'];saved=copy.deepcopy(old)
    active={p:d for p,d in old['packages'].items() if '/CanopyDistance_V1Trial/' in p};assert len(active)==18
    candidates={**read(Q/'candidate-packages.json')['packages'],**read(Q/'lod-saved.json')['packages']}
    for p,d in candidates.items():
     if any('/'+folder+'/' in p for folder in ('ShoreDistance_V1Trial','ShoreGradeWater_V1Trial','ShoreDepthBalance_V1Trial')):active[p]=d
    assert len(active)==24
    for row,q in zip(saved['seabed_materials'],depth):row.update(material=q['candidate'],parent=q['parent'],prior_material=row['material'],parameters=q['after'])
    saved.update(result='SHORE_RELEASE_PRODUCTION_SAVED_REOPENED',map_sha256=N.sha(mapfile),mesh=U.find_object(None,s['terrain']).static_mesh.get_path_name(),water=w['material'],water_graph_signature=w['graph_signature'],packages=active,source=read(H/'source-manifest.json'),prior_production=str(P/'production-manifest.json'),package_pending=True,terrain_render_source=str(Q/'lod-saved.json'),shore_qualification=str(Q/'REVIEW.md'),stone_mapping_sha256=N.sha(H/'stone-mapping.json'),whole_goal_accepted=False)
    for k in ('package','package_sha256'):saved.pop(k,None)
    N.write(H/'production-manifest.json',saved);s.update(before=copy.deepcopy(s['after']),selected='Original',saved=True);r.update(result=saved['result'],map_sha256=saved['map_sha256'],actors=625,packages=24,source_sha256=saved['source']['sha256'])
   elif mode.startswith('VIEW_'):
    name=mode.removeprefix('VIEW_').lower();cfg=read(H.with_name('massing-v035')/'runtime-config.json');cfg['review_cameras_local_m']=read(H/'views.json');r.update(N.capture_view(cfg,out,name))
   elif mode=='CLOSE':
    assert s['selected']=='Original';ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);N.clean_world();r['result']='SHORE_RELEASE_CLOSED';N.write(out/'result.json',r);U.SystemLibrary.execute_console_command(ed.get_editor_world(),'QUIT_EDITOR');return json.dumps(r)
   else:raise ValueError(mode)
  verify();N.write(out/'result.json',r);return json.dumps(r)
 except Exception:r['error']=traceback.format_exc();N.write(out/'result.json',r);raise
