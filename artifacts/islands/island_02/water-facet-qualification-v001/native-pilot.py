"""Inspect current sun/water and aim diagnostic views; preserve the canonical scene."""
from pathlib import Path
import json,gzip,re,copy,os,math,traceback,runpy
H=Path(__file__).parent;P=H.with_name('reflection-delivery-v001');Q=H.with_name('reflection-filter-v001');KEY='_island02_water_facet_qual1'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def norm(v):return json.loads(re.sub(r'0x[0-9A-Fa-f]+','ADDR',json.dumps(v)))
def main(N,mode,run_id):
 U=N.U;V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit');W=N.module('new_island_water_native');ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);observe=lambda:norm(O.observe(U,V));s=getattr(U,KEY,None)
 assert os.getpid() in {read(p)['pid'] for p in (N.ROOT/'gates/mcp').glob('aaa159-water-facet-native-*/editor-process.json')}
 if mode in ('COST_STATUS','COST_CANCEL'):
  assert s and s['cost']['run_id']==run_id
  if mode=='COST_CANCEL' and s['cost']['active']:s['cost']['finish']('Explicit cancellation')
  return json.dumps(s['cost']['record'])
 assert not s or not s.get('cost',{}).get('active')
 if mode in ('MOTION_STATUS','MOTION_CANCEL'):
  assert s and s['motion']['run_id']==run_id
  if mode=='MOTION_CANCEL' and s['motion']['active']:s['motion']['finish']('Explicit cancellation')
  return json.dumps(s['motion']['record'])
 assert not s or not s.get('motion',{}).get('active')
 out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False);(out/'executed-helper.py').write_bytes(Path(__file__).read_bytes());r=dict(result='FAIL',mode=mode,pid=os.getpid(),whole_goal_accepted=False)
 def verify():
  N.clean_world(False);V.C.equal(observe(),s['after'],'Exact declared625world');saved=read(P/'production-manifest.json')
  for name,key in [('L_IslandJourney_V1.umap','map_sha256'),('L_IslandJourney_V1_BuiltData.uasset','built_data_sha256')]:assert N.sha(N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps'/name)==saved[key]
  for p,d in saved['packages'].items():assert N.sha(N.ROOT/p)==d,p
 try:
  if mode=='OPEN':
   assert not s;N.clean_world();actual=observe();V.C.equal(actual,norm(json.loads(gzip.decompress((P/'production-world.json.gz').read_bytes()))),'Current canonical625world')
   c=read(P.with_name('lagoon-light-delivery-v001')/'water-inspection.json');mi=U.find_object(None,c['component']).get_material(0);mat=mi.get_editor_property('parent');sig,graph=W.graph_proof(N,mat);assert sig==read(P/'production-manifest.json')['water_graph_signature'];assert mi.get_path_name()==read(P/'production-manifest.json')['water']
   sun=next(a for a in actual['actors'].values() if a['label']=='Sun');cp=next(k for k,v in sun['components'].items() if v['class'].endswith('.DirectionalLightComponent'));light=U.find_object(None,cp);direction=-light.get_forward_vector();L=N.xyz(direction);assert L[2]>0
   props={key:str(light.get_editor_property(key)) for key in ['intensity','light_color','specular_scale','diffuse_scale','affect_translucent_lighting','light_source_angle','use_temperature','temperature','cast_shadows']}
   local=[.8*L[0]-.6*L[1],.6*L[0]+.8*L[1],L[2]];flat=[local[0]/math.hypot(*local[:2]),local[1]/math.hypot(*local[:2])];pos=[14,163,2.4];patch=[pos[0]+local[0]*pos[2]/local[2],pos[1]+local[1]*pos[2]/local[2],0]
   views=read(Q/'views.json');views.update(sun_patch=dict(position=pos,target=patch),sun_facing=dict(position=pos,target=[pos[0]+30*flat[0],pos[1]+30*flat[1],pos[2]-30*math.tan(math.radians(20))]),sun_offaxis=dict(position=pos,target=[pos[0]-30*flat[1],pos[1]+30*flat[0],pos[2]-30*math.tan(math.radians(20))]));views=read(H/'views.json')
   cfg=read(H.with_name('massing-v035')/'runtime-config.json');point=N.local_world(cfg,[patch[0],patch[1],.02]);actors=U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors();ignore=[a for a in actors if a.get_actor_label()!='Island02_Continuous69_Diagnostic'];assert len(actors)-len(ignore)==1;probe=N.module('probe_journey_spawn');hit=probe.hit_record(U,U.SystemLibrary.line_trace_single_by_profile(ed.get_editor_world(),point,point+direction*200000,U.Name('PhysicsActor'),True,ignore,U.DrawDebugTrace.NONE,False))
   s=dict(pid=os.getpid(),before=actual,after=copy.deepcopy(actual),camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view(),component=c['component'],actor=c['actor'],selected='Original');setattr(U,KEY,s)
   record=dict(result='CURRENT_SUN_WATER_INSPECTED',material=mi.get_path_name(),parent=mat.get_path_name(),signature=sig,graph=graph,sun_component=cp,sun_to_light=L,sun_to_light_local=local,sun_properties=props,mirror_patch_local_m=patch,terrain_sun_ray=hit,terrain_sun_visible=not hit['blocking_hit'],scope='Fresh current625world and water graph; live sun properties and geometric mirror point. One collision ray checks main terrain only, matching the original sun visibility atlas scope. No authored changes.')
   N.write(H/'pilot-inspection.json',record);r.update({k:v for k,v in record.items() if k!='graph'})
  else:
   assert s and s['pid']==os.getpid();verify()
   if mode=='COST':return runpy.run_path(str(H/'cost.py'))['start'](N,s,out,run_id,observe)
   elif mode.startswith('MOTION_'):
    s['review_name']=mode.removeprefix('MOTION_').lower();s['review_config']=read(H/'motion-configs.json')[s['review_name']];return runpy.run_path(str(H/'motion.py'))['start'](N,s,out,run_id,observe)
   elif mode.startswith('SELECT_'):
    assert s['selected']=='Original';name=mode.removeprefix('SELECT_');q=read(H.with_name('water-normal-diagnosis-v001')/(name+'.json'));assert name=='WaterFacet01';mat=U.load_asset(q['material']);assert W.graph_proof(N,U.load_asset(q['parent']))[0]==q['signature']
    for path,digest in q['packages'].items():assert N.sha(N.ROOT/path)==digest,path
    loaded=U.load_asset(q['parent']);bn={}
    for node in U.MaterialEditingLibrary.get_material_expressions(loaded):
     if node.get_class().get_name().startswith(('MaterialExpressionTextureObject','MaterialExpressionTextureSample')):
      t=node.get_editor_property('texture');bn[node.get_name()]=t.get_path_name() if t else None
    V.C.equal(bn,q['texture_bindings'],'Fresh explicit11texture fields')
    for key,value in q['instance_parameters'].items():V.C.equal([v.export_text() for v in mat.get_editor_property(key)],value,'Fresh instance '+key)
    c=U.find_object(None,s['component']);c.set_material(0,mat);expected=copy.deepcopy(s['before']);row=expected['actors'][s['actor']]['components'][s['component']];row['materials'][0]=mat.get_path_name();row['override_materials'][0]=mat.get_path_name();s.update(after=expected,selected=name);r.update(result='WATER_SUN_SELECTED',selected=name)
   elif mode=='RESTORE':
    assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);s.update(after=copy.deepcopy(s['before']),selected='Original');N.clean_world();r['result']='WATER_SUN_ORIGINAL_RESTORED'
   elif mode=='SHADOW_PROBE':
    cfg=read(H.with_name('massing-v035')/'runtime-config.json');v=read(H/'views.json')['sun_shadow'];point=N.local_world(cfg,[v['target'][0],v['target'][1],.02]);light=U.find_object(None,read(H/'pilot-inspection.json')['sun_component']);direction=-light.get_forward_vector();actors=U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors();ignore=[a for a in actors if a.get_actor_label()!='Island02_Continuous69_Diagnostic'];assert len(actors)-len(ignore)==1;probe=N.module('probe_journey_spawn')
    def ray(a,b):return probe.hit_record(U,U.SystemLibrary.line_trace_single_by_profile(ed.get_editor_world(),a,b,U.Name('PhysicsActor'),True,ignore,U.DrawDebugTrace.NONE,False))
    r.update(result='SHADOW_POINT_NATIVE_SURVEYED',point=N.xyz(point),sun_ray=ray(point,point+direction*200000),vertical_ray=ray(point+U.Vector(0,0,10000),point-U.Vector(0,0,10000)),scope='Main-terrain collision only; validate that the review point is actually water and occluded.')
    N.write(H/'shadow-probe.json',r)
   elif mode.startswith('POSE_'):
    cfg=read(H.with_name('massing-v035')/'runtime-config.json');v=read(H/'views.json')[mode.removeprefix('POSE_').lower()];pos=N.local_world(cfg,v['position']);target=N.local_world(cfg,v['target']);d=target-pos;rot=U.Rotator(pitch=math.degrees(math.atan2(d.z,math.hypot(d.x,d.y))),yaw=math.degrees(math.atan2(d.y,d.x)),roll=0);ed.set_level_viewport_camera_info(pos,rot);level.editor_set_game_view(True);level.editor_invalidate_viewports();r.update(result='POSE_SET_NO_CAPTURE',camera_cm=N.xyz(ed.get_level_viewport_camera_info()[0]),selected=s['selected'])
   elif mode.startswith('VIEW_'):
    cfg=read(H.with_name('massing-v035')/'runtime-config.json');cfg['review_cameras_local_m']=read(H/'views.json');r.update(N.capture_view(cfg,out,mode.removeprefix('VIEW_').lower()));r['selected']=s['selected']
   elif mode=='CLOSE':
    assert s['selected']=='Original';assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);verify();N.clean_world();ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);r['result']='WATER_SUN_CANONICAL_CLOSED';N.write(out/'result.json',r);U.SystemLibrary.execute_console_command(ed.get_editor_world(),'QUIT_EDITOR');return json.dumps(r)
   else:raise ValueError(mode)
  verify();N.write(out/'result.json',r);return json.dumps(r)
 except Exception:r['error']=traceback.format_exc();N.write(out/'result.json',r);raise
