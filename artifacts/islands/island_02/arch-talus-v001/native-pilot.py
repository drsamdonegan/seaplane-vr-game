"""AAA112: bounded, unsaved rockfall composition around submerged arch feet."""
from pathlib import Path
import copy,gzip,json,os,re,traceback,math
H=Path(__file__).parent;P=H.with_name('entrance-review-v001');KEY='_island02_arch_talus1'
MESH='/Game/SeaplaneVR/Environment/ShoreRockLightmaps_V1/SM_ShoreBoulder_01'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def norm(w):return json.loads(re.sub(r'0x[0-9A-Fa-f]+','ADDR',json.dumps(w)))
def main(N,mode,run_id):
 U=N.U;V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit');ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);actors=U.get_editor_subsystem(U.EditorActorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);observe=lambda:norm(O.observe(U,V));s=getattr(U,KEY,None);p=read(H.with_name('massing-v035')/'runtime-config.json')
 assert read(N.ROOT/'gates/mcp/aaa112-arch-talus-1/editor-process.json')['pid']==os.getpid()
 out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False);(out/'executed-helper.py').write_bytes(Path(__file__).read_bytes());r=dict(result='FAIL',mode=mode,pid=os.getpid(),whole_goal_accepted=False)
 def verify():
  N.clean_world(False);V.C.equal(observe(),s['after'],'Only declared transient rockfall/visibility changes');b=read(P/'production-manifest.json')
  for name,key in [('L_IslandJourney_V1.umap','map_sha256'),('L_IslandJourney_V1_BuiltData.uasset','built_data_sha256')]:assert N.sha(N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps'/name)==b[key]
 def ray(a,b,ignore):return N.module('probe_journey_spawn').hit_record(U,U.SystemLibrary.line_trace_single_by_profile(ed.get_editor_world(),N.local_world(p,a),N.local_world(p,b),U.Name('PhysicsActor'),True,ignore,U.DrawDebugTrace.NONE,False))
 def restore():
  for path in s['rocks']:assert actors.destroy_actor(U.find_object(None,path))
  s.update(rocks=[],after=copy.deepcopy(s['before']));assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);verify();N.clean_world()
 try:
  if mode=='OPEN':
   assert not s;N.clean_world();actual=observe();V.C.equal(actual,norm(json.loads(gzip.decompress((P/'production-world.json.gz').read_bytes()))),'Canonical625actor production')
   s=dict(before=actual,after=copy.deepcopy(actual),rocks=[],camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view());setattr(U,KEY,s)
   mesh=U.load_asset(MESH);assert mesh;bb=mesh.get_bounding_box();terrain=next(a for a in actors.get_all_level_actors() if a.get_actor_label()=='Island02_Continuous69_Diagnostic');r.update(result='ARCH_TALUS_CURRENT_INSPECTED',actors=len(actual['actors']),mesh=dict(path=mesh.get_path_name(),min_cm=N.xyz(bb.min),max_cm=N.xyz(bb.max),triangles=mesh.get_num_triangles(0)),material=terrain.static_mesh_component.get_material(0).get_path_name());N.write(H/'inspection.json',r)
  else:
   assert s;verify()
   if mode=='SURVEY':
    allowed=[a for a in actors.get_all_level_actors() if a.get_actor_label() in ('Island02_Continuous69_Diagnostic','Island02_CoastShelf03_TRIAL','Island02_EntranceApron01')];ignore=[a for a in actors.get_all_level_actors() if a not in allowed];rows=[]
    for side in (-1,1):
     for y in (86,90,94,98,102,106,110):
      for z in (-1,-3,-6,-10):rows.append(dict(kind='wall',side=side,y=y,z=z,hit=ray([side*10,y,z],[side*36,y,z],ignore)))
      for x in (12,15,18,22,27):rows.append(dict(kind='floor',side=side,x=side*x,y=y,hit=ray([side*x,y,-.6],[side*x,y,-45],ignore)))
    N.write(H/'survey.json',dict(result='ARCH_TALUS_SURVEY',rows=rows));r.update(result='ARCH_TALUS_SURVEY',rays=len(rows))
   elif mode=='APPLY':
    assert not s['rocks'];cfg=read(H/'layout.json');mesh=U.load_asset(MESH);bb=mesh.get_bounding_box();mn=N.xyz(bb.min);mx=N.xyz(bb.max);mat=U.load_asset(read(H/'inspection.json')['material']);paths=[];placements=[]
    try:
     for i,q in enumerate(cfg['members']):
      x,y=q['xy_m'];sx,sy,sz=[q['size_m'][j]*100/(mx[j]-mn[j]) for j in range(3)];yaw=math.radians(q['yaw']);ox=(mn[0]+mx[0])*.5*sx/100;oy=(mn[1]+mx[1])*.5*sy/100;halfwidth=(abs(math.cos(yaw))*q['size_m'][0]+abs(math.sin(yaw))*q['size_m'][1])*.5
      assert abs(x)-halfwidth>=11.2,'Central22.4m envelope';assert q['top_m']<=-.85,'All additions fully submerged';pos=[x-ox*math.cos(yaw)+oy*math.sin(yaw),y-ox*math.sin(yaw)-oy*math.cos(yaw),q['top_m']-mx[2]*sz/100]
      a=actors.spawn_actor_from_class(U.StaticMeshActor,N.local_world(p,pos),U.Rotator(pitch=0,yaw=p['world_transform']['yaw_deg']+q['yaw'],roll=0));paths.append(a.get_path_name());a.set_actor_label('Island02_ArchTalus01_%02d'%i);a.set_folder_path(U.Name('SeaplaneVR/Island02/ArchTalusTrial'));a.set_actor_scale3d(U.Vector(sx,sy,sz));c=a.static_mesh_component;c.set_static_mesh(mesh);c.set_material(0,mat);c.set_collision_profile_name(U.Name('BlockAll'),True);c.set_editor_property('cast_shadow',True);c.set_editor_property('can_ever_affect_navigation',False);placements.append(dict(actor=a.get_path_name(),position_m=pos,scale=[sx,sy,sz],yaw=q['yaw'],bounds_min_abs_x_m=abs(x)-halfwidth,config=q))
     actual=observe();filtered=copy.deepcopy(actual)
     for path in paths:filtered['actors'].pop(path)
     V.C.equal(filtered,s['before'],'625existing actors exact');s.update(after=actual,rocks=paths);N.write(H/'placements.json',dict(result='ARCH_TALUS_TRANSIENT_APPLIED',placements=placements));r.update(result='ARCH_TALUS_TRANSIENT_APPLIED',rocks=len(paths))
    except Exception:
     for path in paths:actors.destroy_actor(U.find_object(None,path))
     raise
   elif mode=='CHECK':
    assert s['rocks'];new=[U.find_object(None,x) for x in s['rocks']];pairs=[]
    def stable(h):return {k:v for k,v in h.items() if k not in ('serialized_hit_result','face_index','element_index')}
    for x in (-11,0,11):
     for y in (0,40,80,94,100,110,140,190,220):
      a=[x,y,8];b=[x,y,-35];before=ray(a,b,new);after=ray(a,b,[]);V.C.equal(stable(before),stable(after),'Protected vertical route ray unchanged');pairs.append(dict(before=before,after=after))
     for z in (-.6,-1.5,-3):
      a=[x,-20,z];b=[x,210,z];before=ray(a,b,new);after=ray(a,b,[]);V.C.equal(stable(before),stable(after),'Protected horizontal route ray unchanged');pairs.append(dict(before=before,after=after))
    r.update(result='ARCH_TALUS_ROUTE_RAYS_PASS',pairs=len(pairs),bounds_only_not_full_aircraft_sweep=True);N.write(H/'collision-review.json',dict(**r,rows=pairs))
   elif mode.startswith('VIEW_'):
    name=mode.removeprefix('VIEW_').lower();p['review_cameras_local_m']=read(H/'views.json');r.update(N.capture_view(p,out,name));r['rocks']=len(s['rocks'])
   elif mode=='RESTORE':restore();r['result']='ARCH_TALUS_RESTORED'
   elif mode=='CLOSE':
    restore();ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);r['result']='ARCH_TALUS_RESTORED_CLOSED';N.write(out/'result.json',r);U.SystemLibrary.execute_console_command(ed.get_editor_world(),'QUIT_EDITOR');return json.dumps(r)
   else:raise ValueError(mode)
  verify();N.write(out/'result.json',r);return json.dumps(r)
 except Exception:r['error']=traceback.format_exc();N.write(out/'result.json',r);raise
