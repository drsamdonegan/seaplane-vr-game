"""Near-leaf fidelity in the complete working scene; official serial Unreal MCP."""
from pathlib import Path
import json,gzip,re,os,copy,traceback,runpy
H=Path(__file__).parent;P=H.with_name('beach-integration-v001');KEY='_island02_leaf_silhouette1'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def norm(w):return json.loads(re.sub(r'0x[0-9A-Fa-f]+','ADDR',json.dumps(w)))
def main(N,mode,run_id):
 U=N.U;E=U.MaterialEditingLibrary;V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit');W=N.module('new_island_water_native');ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem)
 observe=lambda:O.observe(U,V);original=N.MAP;s=getattr(U,KEY,None);study=read(P/'study-manifest.json');b=read(H/'baseline.json');content=N.ROOT/'unreal/SeaplaneVR/Content'
 assert sum(read(x)['pid']==os.getpid() for x in (N.ROOT/'gates/mcp').glob('aaa74-leaf-silhouette-native-*/editor-process.json'))==1
 if mode in ('MOTION_STATUS','MOTION_CANCEL'):
  assert s and s['motion']['run_id']==run_id
  if mode.endswith('CANCEL') and s['motion']['active']:s['motion']['finish']('Explicit cancellation')
  return json.dumps(s['motion']['record'])
 assert not s or not s.get('motion',{}).get('active')
 out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False);(out/'executed-helper.py').write_bytes(Path(__file__).read_bytes());r=dict(result='FAIL',mode=mode,pid=os.getpid(),whole_goal_accepted=False)
 def verify():
  N.clean_world(False);V.C.equal(norm(observe()),norm(s['after']),'Only declared near-leaf changes');assert N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1.umap')==b['saved']['map_sha256'];assert N.sha(content/(study['map'][6:]+'.umap'))==study['map_sha256']
 try:
  if mode=='OPEN':
   assert not s;N.clean_world();before=observe();V.C.equal(norm(before),norm(json.loads(gzip.decompress((H.with_name('coast-column-v001')/'world-baseline.json.gz').read_bytes()))),'Production exact')
   s=dict(pid=os.getpid(),before=before,camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view(),active_map=study['map']);setattr(U,KEY,s);assert N.sha(content/(study['map'][6:]+'.umap'))==study['map_sha256'];assert U.EditorLoadingAndSavingUtils.load_map(study['map']);N.MAP=study['map'];N.clean_world();world=observe();V.C.equal(norm(world),norm(json.loads(gzip.decompress((P/'study-world.json.gz').read_bytes()))),'AAA73 integrated world exact');s.update(after=world,working_before=copy.deepcopy(world));r.update(result='LEAF_WORKING_SCENE_OPENED',actors=len(world['actors']),map=study['map'])
  else:
   assert s and s['pid']==os.getpid();N.MAP=s['active_map'];verify()
   if mode in ('INSPECT','INSPECT_ALL'):
    groups=[];materials={};sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem)
    for ak,a in s['after']['actors'].items():
     if not a['label'].startswith('Island02_'):continue
     for ck,c in a['components'].items():
      if not c.get('mesh') or not ('MidHold01' in c['mesh'] or (mode=='INSPECT_ALL' and 'small_tree' in a['label'])):continue
      obj=U.find_object(None,ck);groups.append(dict(actor=ak,component=ck,label=a['label'],mesh=c['mesh'],materials=c['materials'],count=obj.get_instance_count(),lod_sizes=list(sub.get_lod_screen_sizes(obj.static_mesh))))
      for src in c['materials']:
       if src in materials:continue
       mat=U.load_asset(src);sig,graph=W.graph_proof(N,mat);extras={}
       for key in ('use_alpha_to_coverage','opacity_mask_clip_value','dithered_lod_transition','two_sided','shading_model','tangent_space_normal','max_world_position_offset_displacement'):extras[key]=str(mat.get_editor_property(key))
       outputs={}
       for key in ('MP_OPACITY_MASK','MP_AMBIENT_OCCLUSION','MP_SUBSURFACE_COLOR'):
        prop=getattr(U.MaterialProperty,key);node=E.get_material_property_input_node(mat,prop);outputs[key]=dict(node=node.get_path_name() if node else None,output=E.get_material_property_input_node_output_name(mat,prop))
       textures={n.get_name():n.get_editor_property('texture').get_path_name() for n in E.get_material_expressions(mat) if isinstance(n,(U.MaterialExpressionTextureObject,U.MaterialExpressionTextureSample)) and n.get_editor_property('texture')};materials[src]=dict(signature=sig,graph=graph,extras=extras,extra_outputs=outputs,textures=textures)
    assert len(groups)==(21 if mode=='INSPECT_ALL' else 18);assert sum(g['count'] for g in groups)==(1337 if mode=='INSPECT_ALL' else 748);s.update(groups=groups,materials=materials,candidates={src:v['candidate'] for src,v in read(H/'coverage-prepared.json').items()} if (H/'coverage-prepared.json').exists() else {});suffix='-all' if mode=='INSPECT_ALL' else '';N.write(H/('groups'+suffix+'.json'),groups);N.write(H/('materials'+suffix+'.json'),materials);r.update(result='NEAR_LEAF_NATIVE_INSPECTED',groups=len(groups),plants=sum(g['count'] for g in groups),leaf_settings={k:v['extras'] for k,v in materials.items() if v['extra_outputs']['MP_OPACITY_MASK']['node']},renderer={k:U.SystemLibrary.get_console_variable_int_value(k) for k in ('r.ForwardShading','r.MSAACount','r.AntiAliasingMethod')})
   elif mode in ('PREPARE_NEAR','PREPARE_ALL','PREPARE_EDGE','SELECT_EDGE','SELECT_ALL','SELECT_NEAR','SELECT_ORIGINAL'):
    r.update(runpy.run_path(str(H/'coverage.py'))['main'](N,s,mode,out,observe))
   elif mode in ('SAVE_STUDY','VERIFY_STUDY','VERIFY_ASSETS','SAVE_COMPILED'):
    r.update(runpy.run_path(str(H/'study.py'))['main'](N,s,mode,observe));N.MAP=s['active_map']
   elif mode=='TIMING_ABAB':
    assert s.get('selected')=='CoverageEdge02'
    def select(name):runpy.run_path(str(H/'coverage.py'))['main'](N,s,'SELECT_EDGE' if name=='Candidate' else 'SELECT_ORIGINAL',out,observe)
    return runpy.run_path(str(H/'perf.py'))['start'](N,s,out,run_id,observe,select,True)
   elif mode.startswith('MOTION_'):
    name=mode.removeprefix('MOTION_').lower();s['review_config']=read(H/'motion-configs.json')[name];s['review_name']=name;return runpy.run_path(str(H/'motion.py'))['start'](N,s,out,run_id,observe)
   elif mode.startswith('VIEW_'):
    name=mode.removeprefix('VIEW_').lower();p=read(H.with_name('massing-v035')/'runtime-config.json');p['review_cameras_local_m']=read(N.ROOT/'scripts/game/new_island_art_views.json')['views'];r.update(N.capture_view(p,out,name))
   elif mode=='CLOSE':
    assert U.EditorLoadingAndSavingUtils.load_map(original);N.MAP=original;s['active_map']=original;s['after']=copy.deepcopy(s['before']);verify();N.clean_world();ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);r['result']='LEAF_NATIVE_CLOSED';N.write(out/'result.json',r);U.SystemLibrary.execute_console_command(ed.get_editor_world(),'QUIT_EDITOR');return json.dumps(r)
   else:raise ValueError(mode)
  verify();N.write(out/'result.json',r);return json.dumps(r)
 except Exception:r['error']=traceback.format_exc();N.write(out/'result.json',r);raise
 finally:N.MAP=original
