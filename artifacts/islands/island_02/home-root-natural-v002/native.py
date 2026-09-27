"""Fresh native inspection of the remaining home root contacts."""
from pathlib import Path
import os,json,gzip,math,runpy,traceback,copy
H=Path(__file__).parent;P=H.with_name('home-root-natural-v001');KEY='_aaa214_root_natural'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def stable(w):return runpy.run_path(str(H.with_name('two-island-art-v001')/'native.py'))['stable_world'](w)
def verify(s,w):
 a=copy.deepcopy(w)
 for row in s.get('preview',[]):
  g=s['groups'][row['group']];now=a['actors'][g['actor']]['components'][g['component']];old=s['before']['actors'][g['actor']]['components'][g['component']]
  assert now['instance_custom_data_sha256']==row['custom_sha256'];now['instance_custom_data_sha256']=old['instance_custom_data_sha256']
  assert now['instance_transforms_sha256']==row['transforms_sha256']
  for i,value in row['local_poses'].items():
   assert now['instance_local_transforms'][i]==value
   now['instance_local_transforms'][i]=old['instance_local_transforms'][i]
  assert now['instance_local_transforms']==old['instance_local_transforms'];now['instance_transforms_sha256']=old['instance_transforms_sha256']
  for field in ['materials','override_materials']:
   expected=[s['materials'].get(x,{}).get('candidate',x) for x in old[field]]
   assert now[field]==expected,(field,now[field],expected);now[field]=old[field]
 assert stable(a)==stable(s['before']),'Unexpected scene mutation beyond fitted roots and copied home bark materials'
 return dict(actors=len(w['actors']),root_groups=len(s.get('preview',[])),moved_instances=sum(len(x['local_poses']) for x in s.get('preview',[])),all_other_fields_exact=True)
def main(N,mode,run_id):
 try:return operate(N,mode,run_id)
 except Exception:
  r=dict(mode=mode,error=traceback.format_exc());N.write(H/(run_id+'-failure.json'),r);return json.dumps(r)
def operate(N,mode,run_id):
 U=N.U;assert os.getpid()==read(H/'editor-owner.json')['pid'];world=N.clean_world(mode in ['OPEN','OPEN_APPLY'])
 O=N.module('assign_production_cockpit');V=N.module('make_navigation_scene');W=N.module('new_island_water_native')
 actors=U.get_editor_subsystem(U.EditorActorSubsystem);ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem)
 sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem);s=getattr(U,KEY,None);r=dict(mode=mode,pid=os.getpid())
 if mode=='OPEN':
  assert s is None;before=O.observe(U,V);expected=json.loads(gzip.decompress((P/'world-after.json.gz').read_bytes()));assert stable(before)==stable(expected)
  s=dict(before=before,groups=read(P/'groups.json'),camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view());setattr(U,KEY,s)
  (H/'world-before.json.gz').write_bytes(gzip.compress(json.dumps(before).encode(),mtime=0));originals=read(P/'original-assets.json')
  for path,digest in originals.items():assert N.sha(N.ROOT/path)==digest,path
  for g in s['groups']:
   c=U.find_object(None,g['component']);assert c.static_mesh.get_path_name()==g['mesh'] and c.get_instance_count()==len(g['instances'])
   assert c.get_editor_property('num_custom_data_floats')==2;g['custom_floats']=2;g['custom_data']=list(c.get_editor_property('per_instance_sm_custom_data'))
  N.write(H/'groups.json',s['groups']);N.write(H/'original-assets.json',originals);r.update(result='CURRENT_REMAINING_ROOT_SCENE_INSPECTED',groups=21,trees=3785,unresolved=174,original_assets_exact=len(originals))
 elif mode=='OPEN_APPLY':
  assert s is None;before=O.observe(U,V);expected=json.loads(gzip.decompress((H/'world-before.json.gz').read_bytes()));assert stable(before)==stable(expected)
  groups=read(H/'groups.json');materials={}
  for g in groups:
   c=U.find_object(None,g['component']);assert c and c.static_mesh.get_path_name()==g['mesh'] and c.get_instance_count()==len(g['instances'])
   assert c.get_editor_property('num_custom_data_floats')==2 and list(c.get_editor_property('per_instance_sm_custom_data'))==g['custom_data']
   mat=c.get_material(0);path=mat.get_path_name();assert path==g['materials'][0]
   if path not in materials:
    sig,graph=W.graph_proof(N,mat);materials[path]=dict(signature=sig,graph=graph,bound=mat.get_editor_property('max_world_position_offset_displacement'),flags={key:str(mat.get_editor_property(key)) for key in ['two_sided','blend_mode','shading_model','use_material_attributes']})
  s=dict(before=before,groups=groups,materials=materials,camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view(),preview=[]);setattr(U,KEY,s);N.write(H/'material-inspection.json',materials)
  for path,digest in read(H/'original-assets.json').items():assert N.sha(N.ROOT/path)==digest,path
  r.update(result='CURRENT_ROOT_TARGETS_REINSPECTED',groups=len(groups),materials=len(materials))
 elif mode=='PREPARE':
  assert s and not s.get('prepared');proof=read(H/'source-manifest.json');fit=read(H/'fit-proposal.json');assert N.sha(H/'HomeRootContacts02.blend')==proof['sha256'] and N.sha(H/'fit-proposal.json')==proof['fit_sha256'];assert proof['changed']==3785 and proof['unresolved']==0
  E=U.MaterialEditingLibrary;dest='/Game/SeaplaneVR/Islands/HomeRootContacts_V2'
  for path,row in s['materials'].items():
   name=path.split('.')[-1].replace('M_Root','M_HomeRoot');target=dest+'/'+name;assert not U.EditorAssetLibrary.does_asset_exist(target)
   mat=U.EditorAssetLibrary.duplicate_asset(path,target);assert mat;bound=fit['h214']['material_bounds_cm'][path];assert bound>=row['bound'];mat.set_editor_property('max_world_position_offset_displacement',bound)
   sig,graph=W.graph_proof(N,mat);assert sig==row['signature'];assert {key:str(mat.get_editor_property(key)) for key in row['flags']}==row['flags'];errors=list(E.recompile_material(mat));assert not errors,errors
   row.update(candidate=mat.get_path_name(),candidate_bound=bound,compile_errors=errors)
  s['prepared']=True;N.write(H/'prepared-materials.json',s['materials']);r.update(result='FIVE_VERSIONED_HOME_ROOT_BOUNDS_PREPARED',materials={p:dict(candidate=x['candidate'],bound=x['candidate_bound']) for p,x in s['materials'].items()})
 elif mode=='APPLY':
  assert s.get('prepared') and not s['preview'];verify(s,O.observe(U,V));fit=read(H/'fit-proposal.json');lookup={(x['group'],x['instance']):x for x in fit['rows']};oldfit=read(P/'fit-proposal.json');oldrows={(x['group'],x['instance']):x for x in oldfit['rows']};unresolved={(x['group'],x['instance']) for x in oldfit['unresolved']};newfits=0;moved=0
  for gi,g in enumerate(s['groups']):
   c=U.find_object(None,g['component']);c.get_owner().modify();c.modify();expected=list(g['custom_data']);poses={}
   for i,item in enumerate(g['instances']):
    row=lookup[gi,i]
    if (gi,i) not in unresolved:assert row==oldrows[gi,i];continue
    assert row['h214_fit'] and not row['reason'];values=[row['width_delta'],row['depth_local_cm']];assert -.350001<=values[0]<=0 and 0<=values[1]<=65
    for j,value in enumerate(values):assert c.set_custom_data_value(i,j,value,True);expected[2*i+j]=value
    if 'position_cm' in row:
     t=c.get_instance_transform(i,True);t.translation=U.Vector(*row['position_cm']);assert c.update_instance_transform(i,t,True,True,True);actual=c.get_instance_transform(i,True)
     assert math.dist(N.xyz(actual.translation),row['position_cm'])<.01
     assert max(abs(a-b) for a,b in zip([actual.rotation.x,actual.rotation.y,actual.rotation.z,actual.rotation.w],item['rotation']))<1e-6
     assert math.dist(N.xyz(actual.scale3d),item['scale'])<1e-5;poses[i]=V.A.transform(c.get_instance_transform(i,False));moved+=1
    newfits+=1
   c.set_material(0,U.load_asset(s['materials'][g['materials'][0]]['candidate']));data=list(c.get_editor_property('per_instance_sm_custom_data'));assert len(data)==len(expected) and max(abs(a-b) for a,b in zip(data,expected))<1e-5
   transforms=[V.A.transform(c.get_instance_transform(i,False)) for i in range(c.get_instance_count())]
   s['preview'].append(dict(group=gi,custom_sha256=V.C.digest(data),transforms_sha256=V.C.digest(transforms),local_poses=poses))
  assert newfits==174 and moved==96;s['applied']=True;r.update(result='REMAINING_HOME_ROOTS_APPLIED',new_fits=newfits,moved=moved,world_delta=verify(s,O.observe(U,V)));N.write(H/'applied.json',r)
 elif mode=='INSPECT_VISIBLE_SUPPORT':
  fit=read(H/'fit-proposal.json');rows=[]
  for gi,ii in [(7,142),(19,1)]:
   p=next(x['position_cm'] for x in fit['rows'] if (x['group'],x['instance'])==(gi,ii));matches=[]
   for a in actors.get_all_level_actors():
    if a.is_hidden_ed() or a.get_actor_location().x>100000:continue
    for c in a.get_components_by_class(U.StaticMeshComponent):
     if isinstance(c,U.InstancedStaticMeshComponent) or not c.static_mesh or not c.get_editor_property('visible') or c.get_editor_property('hidden_in_game') or not c.get_editor_property('render_in_main_pass'):continue
     centre,extent,radius=U.SystemLibrary.get_component_bounds(c);lo=N.xyz(centre-extent);hi=N.xyz(centre+extent)
     if all(lo[k]-700<=p[k]<=hi[k]+700 for k in range(3)):
      matches.append(dict(label=a.get_actor_label(),component=c.get_path_name(),mesh=c.static_mesh.get_path_name(),bounds=[lo,hi],triangles=c.static_mesh.get_num_triangles(0),materials=[c.get_material(i).get_path_name() if c.get_material(i) else None for i in range(c.get_num_materials())]))
   rows.append(dict(group=gi,instance=ii,position=p,matches=matches))
  N.write(H/'visible-support-inspection.json',rows);r.update(result='VISIBLE_SUPPORTS_INSPECTED',groups=rows)
 elif mode=='EXPORT_VISIBLE_SUPPORT':
  selected={m['component']:m for row in read(H/'visible-support-inspection.json') for m in row['matches'] if m['label']!='SkyDome'};exported=[]
  for cp,row in selected.items():
   c=U.find_object(None,cp);m=c.static_mesh;t=c.get_world_transform();sections=[]
   for j in range(m.get_num_sections(0)):
    d=U.ProceduralMeshLibrary.get_section_from_static_mesh(m,0,j);sections.append(dict(vertices_world_cm=[N.xyz(t.transform_location(v)) for v in d[0]],triangles=list(d[1])))
   p=H/('visible-ground-%02d.json.gz'%len(exported));p.write_bytes(gzip.compress(json.dumps(dict(component=cp,mesh=m.get_path_name(),sections=sections)).encode(),mtime=0));exported.append(dict(**row,file=p.name,sha256=N.sha(p)))
  N.write(H/'visible-supports.json',exported);r.update(result='VISIBLE_SUPPORT_GEOMETRY_EXPORTED',count=len(exported))
 elif mode=='INSPECT_GROUND_MATERIAL':
  mat=U.load_asset('/Game/SeaplaneVR/Islands/HomeRefresh_V1/MI_HomeGround01');parent=mat.get_editor_property('parent');sig,graph=W.graph_proof(N,parent);N.write(H/'ground-material-graph.json',graph);r.update(result='RENDERED_GROUND_MATERIAL_INSPECTED',parent=parent.get_path_name(),blend=str(parent.get_editor_property('blend_mode')),two_sided=parent.get_editor_property('two_sided'),signature=sig)
 elif mode=='FORCE_VISIBLE_LOD0':
  assert not s.get('forced');s['forced']=[]
  for row in read(H/'visible-supports.json'):
   c=U.find_object(None,row['component']);s['forced'].append((row['component'],c.get_editor_property('forced_lod_model')));c.set_forced_lod_model(1)
  r['result']='FIVE_VISIBLE_SUPPORT_LOD0_DIAGNOSTIC'
 elif mode=='RESTORE_VISIBLE_LOD':
  assert s.get('forced')
  for cp,old in s.pop('forced'):U.find_object(None,cp).set_forced_lod_model(old)
  r['result']='VISIBLE_SUPPORT_DISTANCE_LEVELS_RESTORED'
 elif mode in ['APPLY_VISIBLE_LEDGE','APPLY_VISIBLE_RIM']:
  assert s.get('applied');assert bool(s.get('ledge'))==(mode=='APPLY_VISIBLE_RIM');verify(s,O.observe(U,V));row=read(H/('visible-rim-correction.json' if mode=='APPLY_VISIBLE_RIM' else 'visible-ledge-correction.json'));g=s['groups'][row['group']];c=U.find_object(None,g['component']);i=row['instance'];t=c.get_instance_transform(i,True);t.translation=U.Vector(*row['position_cm']);assert c.update_instance_transform(i,t,True,True,True)
  assert c.set_custom_data_value(i,0,row['width_delta'],False) and c.set_custom_data_value(i,1,row['depth_local_cm'],True)
  rec=next(x for x in s['preview'] if x['group']==row['group']);rec['local_poses'][i]=V.A.transform(c.get_instance_transform(i,False));rec['transforms_sha256']=V.C.digest([V.A.transform(c.get_instance_transform(j,False)) for j in range(c.get_instance_count())]);rec['custom_sha256']=V.C.digest(list(c.get_editor_property('per_instance_sm_custom_data')));s['ledge']=row
  r.update(result='VISIBLE_LIMESTONE_LEDGE_PREVIEW',correction=row,world_delta=verify(s,O.observe(U,V)))
 elif mode=='SAVE':
  assert s.get('applied') and not s.get('saved');after=O.observe(U,V);delta=verify(s,after);paths=[]
  for row in s['materials'].values():
   mat=U.load_asset(row['candidate']);assert mat.get_editor_property('max_world_position_offset_displacement')==row['candidate_bound'];assert U.EditorAssetLibrary.save_loaded_asset(mat,False);paths.append('unreal/SeaplaneVR/Content/'+mat.get_path_name()[6:].split('.')[0]+'.uasset')
  assert U.EditorLoadingAndSavingUtils.save_map(world,N.MAP) and U.EditorLoadingAndSavingUtils.load_map(N.MAP);persisted=O.observe(U,V);assert stable(persisted)==stable(after);N.clean_world();s.update(saved=True,after=persisted)
  (H/'world-after.json.gz').write_bytes(gzip.compress(json.dumps(persisted).encode(),mtime=0))
  for p,digest in read(H/'original-assets.json').items():assert N.sha(N.ROOT/p)==digest,p
  r.update(result='HOME_ROOT_CONTACTS_SAVED_REOPENED',world_delta=delta,map_sha256=N.sha(N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap'),packages={p:N.sha(N.ROOT/p) for p in paths},source_blends={'HomeRootContacts02.blend':N.sha(H/'HomeRootContacts02.blend')},changed=174,reanchored=96,unresolved=0,visible_ledge=s.get('ledge'),ledge_blender_source_pending=bool(s.get('ledge')));N.write(H/'saved-manifest.json',r)
 elif mode=='CLOSE_SAVED':
  assert s.get('saved') and stable(O.observe(U,V))==stable(s['after']);N.clean_world();ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);actors.clear_actor_selection_set();r['result']='SAVED_ROOT_CONTACT_SESSION_CLOSED';N.write(H/(run_id+'.json'),r);U.SystemLibrary.execute_console_command(world,'QUIT_EDITOR');return json.dumps(r)
 elif mode=='EXPORT_SUPPORTS':
  D=read(P/'fit-inputs.json');D['groups']=s['groups'];terrain=[];originals=read(H/'original-assets.json')
  for a in actors.get_all_level_actors():
   label=a.get_actor_label()
   if not label.startswith('NavRuntime_COLQ_'):continue
   c=a.get_component_by_class(U.StaticMeshComponent);m=c.static_mesh;t=c.get_world_transform();sections=[]
   for j in range(m.get_num_sections(0)):
    d=U.ProceduralMeshLibrary.get_section_from_static_mesh(m,0,j);sections.append(dict(vertices_world_cm=[N.xyz(t.transform_location(v)) for v in d[0]],triangles=list(d[1])))
   path=H/('fit-ground-%02d.json.gz'%len(terrain));path.write_bytes(gzip.compress(json.dumps(dict(component=c.get_path_name(),actor=a.get_path_name(),mesh=m.get_path_name(),sections=sections)).encode(),mtime=0))
   terrain.append(dict(component=c.get_path_name(),actor=a.get_path_name(),label=label,mesh=m.get_path_name(),file=path.name,sha256=N.sha(path)))
   p='unreal/SeaplaneVR/Content/'+m.get_path_name()[6:].split('.')[0]+'.uasset';originals[p]=N.sha(N.ROOT/p)
  assert len(terrain)==34;D['terrain']=terrain
  for row in D['roots']:
   assert N.sha(P/row['file'])==row['sha256'];row['file']='../home-root-natural-v001/'+row['file']
  Q=N.module('probe_journey_spawn');ignored=[a for a in actors.get_all_level_actors() if not a.get_actor_label().startswith('NavRuntime_COLQ_')];fresh=[]
  for row in read(P/'fit-proposal.json')['unresolved']:
   item=s['groups'][row['group']]['instances'][row['instance']];p=U.Vector(*item['position']);hit=Q.hit_record(U,U.SystemLibrary.line_trace_single_by_profile(world,p+U.Vector(0,0,80),p-U.Vector(0,0,500),U.Name('BlockAll'),True,ignored,U.DrawDebugTrace.NONE,False));fresh.append(dict(group=row['group'],instance=row['instance'],hit=hit))
  D['remaining_contacts']=fresh;N.write(H/'fit-inputs.json',D);N.write(H/'original-assets.json',originals);r.update(result='ALL_HOME_SUPPORTS_AND_REMAINING_CENTRES_EXPORTED',terrain=len(terrain),centres=len(fresh),missed_centres=sum(not x['hit']['blocking_hit'] for x in fresh))
 elif mode.startswith('POSE_'):
  v=read(H/'views.json')[mode[5:].lower()];p=v['position_cm'];d=[b-a for a,b in zip(p,v['target_cm'])];rot=U.Rotator(math.degrees(math.atan2(d[2],math.hypot(d[0],d[1]))),math.degrees(math.atan2(d[1],d[0])),0)
  ed.set_level_viewport_camera_info(U.Vector(*p),rot);level.editor_set_game_view(True);actors.clear_actor_selection_set();r['result']='REMAINING_ROOT_CAMERA_SET'
 elif mode=='CLOSE_READONLY':
  verify(s,O.observe(U,V));N.clean_world();ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);actors.clear_actor_selection_set();r['result']='READ_ONLY_REMAINING_ROOT_SESSION_CLOSED';N.write(H/(run_id+'.json'),r);U.SystemLibrary.execute_console_command(world,'QUIT_EDITOR');return json.dumps(r)
 else:raise ValueError(mode)
 verify(s,O.observe(U,V));N.write(H/(run_id+'.json'),r);return json.dumps(r)
