"""Current-world inspection and reversible group cost measurements via Unreal MCP."""
from pathlib import Path
import json,gzip,re,os,runpy,traceback
H=Path(__file__).parent;P=H.with_name('shallow-colour-v001');KEY='_island02_aerial_cost1'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def norm(v):return json.loads(re.sub(r'0x[0-9A-Fa-f]+','ADDR',json.dumps(v)))
def main(N,mode,run_id):
 U=N.U;V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit');ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);observe=lambda:norm(O.observe(U,V));s=getattr(U,KEY,None)
 assert read(N.ROOT/'gates/mcp/aaa134-aerial-cost-native-1/editor-process.json')['pid']==os.getpid()
 if mode in ('STATUS','CANCEL'):
  assert s and s.get('timing',{}).get('run_id')==run_id
  if mode=='CANCEL' and s['timing']['active']:s['timing']['finish']('Explicit cancellation')
  return json.dumps(s['timing']['record'])
 assert not s or not s.get('timing',{}).get('active')
 out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False);(out/'executed-helper.py').write_bytes(Path(__file__).read_bytes());r=dict(result='FAIL',mode=mode,pid=os.getpid(),whole_goal_accepted=False)
 def verify():
  N.clean_world();V.C.equal(observe(),s['before'],'Delivered world restored exactly');saved=read(P/'production-manifest.json')
  for name,key in [('L_IslandJourney_V1.umap','map_sha256'),('L_IslandJourney_V1_BuiltData.uasset','built_data_sha256')]:assert N.sha(N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps'/name)==saved[key]
 try:
  if mode=='OPEN':
   assert not s;N.clean_world();actual=observe();V.C.equal(actual,norm(json.loads(gzip.decompress((P/'production-world.json.gz').read_bytes()))),'Current625world exact')
   saved=read(P/'production-manifest.json')
   for name,digest in saved['packages'].items():assert N.sha(N.ROOT/name)==digest
   groups={k:[] for k in ['canopy','ground','sea','terrain']};rows=[]
   for path,actor in actual['actors'].items():
    label=actor['label'];group='canopy' if label.startswith('Island02_Canopy_') else 'ground' if label.startswith(('Island02_Dressing_','Island02_BeachGrass_','Island02_BeachTalus01_','Island02_ReefShelf_','Island02_Understorey02_')) else 'sea' if label=='GEN_Sea' else 'terrain' if label=='Island02_Continuous69_Diagnostic' else None
    if group is None:continue
    for ck,c in actor['components'].items():
     if not c.get('mesh'):continue
     component=U.find_object(None,ck);visible=component.is_visible()
     if not visible:continue
     groups[group].append(dict(path=ck,visible=visible))
     row=dict(group=group,actor=path,label=label,component=ck,mesh=c['mesh'],visible=visible,materials=c.get('materials',[]),class_name=component.get_class().get_name())
     if isinstance(component,U.InstancedStaticMeshComponent):row['instances']=component.get_instance_count()
     rows.append(row)
   assert all(groups.values()),{k:len(v) for k,v in groups.items()}
   s=dict(pid=os.getpid(),before=actual,camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view(),groups=groups);setattr(U,KEY,s);r.update(result='AERIAL_COST_CURRENT_INSPECTED',actors=len(actual['actors']),groups=groups,components=rows,map_sha256=saved['map_sha256']);N.write(H/'inspection.json',r)
  else:
   assert s;verify()
   if mode.startswith('VIEW_'):
    name=mode.removeprefix('VIEW_').lower();cfg=read(H.with_name('massing-v035')/'runtime-config.json');cfg['review_cameras_local_m']=read(H/'views.json');r.update(N.capture_view(cfg,out,name))
   elif mode in ('MEASURE','MEASURE_TERRAIN'):return runpy.run_path(str(H/'perf.py'))['start'](N,s,out,run_id,verify,mode=='MEASURE_TERRAIN')
   elif mode=='INSPECT_LODS':
    sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem);rows=[];materials={};W=N.module('new_island_water_native')
    for row in read(H/'inspection.json')['components']:
     if row['group']!='canopy':continue
     c=U.find_object(None,row['component']);mesh=c.static_mesh;lods=mesh.get_num_lods()
     rows.append(dict(component=row['component'],label=row['label'],mesh=mesh.get_path_name(),instances=c.get_instance_count(),lod_screen_sizes=list(sub.get_lod_screen_sizes(mesh)),lod_triangles=[mesh.get_num_triangles(i) for i in range(lods)],forced_lod_model=c.get_editor_property('forced_lod_model'),lod_distance_scale=c.get_lod_distance_scale(),cast_shadow=c.get_editor_property('cast_shadow'),cull_distances=list(c.get_cull_distances())))
     for name in row['materials']:
      if name in materials:continue
      mat=U.load_asset(name);stats=U.MaterialEditingLibrary.get_statistics(mat);sig,graph=W.graph_proof(N,mat);materials[name]=dict(signature=sig,graph=graph,statistics={k:int(stats.get_editor_property(k)) for k in ('num_pixel_shader_instructions','num_vertex_shader_instructions','num_samplers')})
    N.write(H/'canopy-lods.json',dict(groups=rows,materials=materials));r.update(result='CANOPY_LODS_INSPECTED',groups=len(rows),materials=len(materials))
   elif mode=='INSPECT_TERRAIN':
    sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem);rows=[]
    for row in read(H/'inspection.json')['components']:
     if row['group']!='terrain':continue
     c=U.find_object(None,row['component']);mesh=c.static_mesh;lods=mesh.get_num_lods();materials=[]
     for name in row['materials']:
      mat=U.load_asset(name);stats=U.MaterialEditingLibrary.get_statistics(mat);materials.append(dict(material=name,statistics={k:int(stats.get_editor_property(k)) for k in ('num_pixel_shader_instructions','num_vertex_shader_instructions','num_samplers')}))
     rows.append(dict(component=row['component'],mesh=mesh.get_path_name(),lod_screen_sizes=list(sub.get_lod_screen_sizes(mesh)),lod_triangles=[mesh.get_num_triangles(i) for i in range(lods)],forced_lod_model=c.get_editor_property('forced_lod_model'),materials=materials))
    N.write(H/'terrain-lods.json',rows);r.update(result='TERRAIN_LODS_INSPECTED',terrain=rows)
   elif mode=='CLOSE':
    ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);r['result']='AERIAL_COST_UNCHANGED_CLOSED';N.write(out/'result.json',r);U.SystemLibrary.execute_console_command(ed.get_editor_world(),'QUIT_EDITOR');return json.dumps(r)
   else:raise ValueError(mode)
  verify();N.write(out/'result.json',r);return json.dumps(r)
 except Exception:r['error']=traceback.format_exc();N.write(out/'result.json',r);raise
