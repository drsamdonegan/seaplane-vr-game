"""Fresh tree-base inspection and scoped art revisions through serial Unreal MCP."""
from pathlib import Path
import os,json,gzip,math,runpy,traceback,copy
H=Path(__file__).parent;KEY='_aaa213_root_natural'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def stable(w):return runpy.run_path(str(H.with_name('two-island-art-v001')/'native.py'))['stable_world'](w)
def verify(s,w):
 a=copy.deepcopy(w)
 for row in s.get('preview',[]):
  g=s['groups'][row['group']];now=a['actors'][g['actor']]['components'][g['component']];old=s['before']['actors'][g['actor']]['components'][g['component']]
  assert now['instance_custom_data_sha256']==row['custom_sha256'];now['instance_custom_data_sha256']=old['instance_custom_data_sha256']
 assert stable(a)==stable(s['before']), 'Unexpected scene mutation beyond inspected root custom data'
 return dict(actors=len(w['actors']),custom_data_groups=len(s.get('preview',[])),all_other_fields_exact=True)
def main(N,mode,run_id):
 try:return operate(N,mode,run_id)
 except Exception:
  r=dict(mode=mode,error=traceback.format_exc());N.write(H/(run_id+'-failure.json'),r);return json.dumps(r)
def operate(N,mode,run_id):
 U=N.U;assert os.getpid()==read(H/'editor-owner.json')['pid'];world=N.clean_world(mode=='OPEN')
 O=N.module('assign_production_cockpit');V=N.module('make_navigation_scene');W=N.module('new_island_water_native')
 actors=U.get_editor_subsystem(U.EditorActorSubsystem);ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem)
 sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem);s=getattr(U,KEY,None);r=dict(mode=mode,pid=os.getpid())
 if mode=='OPEN':
  assert s is None;before=O.observe(U,V);expected=json.loads(gzip.decompress((H.with_name('home-water-depth-v001')/'world-after.json.gz').read_bytes()));assert stable(before)==stable(expected)
  s=dict(before=before,groups=[],camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view(),selection=actors.get_selected_level_actors());setattr(U,KEY,s)
  (H/'world-before.json.gz').write_bytes(gzip.compress(json.dumps(before).encode(),mtime=0));packages={};materials={}
  for a in actors.get_all_level_actors():
   label=a.get_actor_label()
   if not label.startswith(('NAV_Veg_SM_Veg_broadleaf','HomeArt_CoastalTrees_')):continue
   c=a.get_component_by_class(U.HierarchicalInstancedStaticMeshComponent);m=c.static_mesh;b=m.get_bounding_box()
   row=dict(actor=a.get_path_name(),component=c.get_path_name(),label=label,mesh=m.get_path_name(),materials=[c.get_material(i).get_path_name() if c.get_material(i) else None for i in range(c.get_num_materials())],triangles=[m.get_num_triangles(i) for i in range(m.get_num_lods())],screens=list(sub.get_lod_screen_sizes(m)),bounds=[N.xyz(b.min),N.xyz(b.max)],instances=[],custom_floats=c.get_editor_property('num_custom_data_floats'),custom_data=list(c.get_editor_property('per_instance_sm_custom_data')))
   for i in range(c.get_instance_count()):
    t=c.get_instance_transform(i,True);row['instances'].append(dict(index=i,position=N.xyz(t.translation),rotation=[t.rotation.x,t.rotation.y,t.rotation.z,t.rotation.w],scale=N.xyz(t.scale3d)))
   s['groups'].append(row)
   for path in [row['mesh'],*row['materials']]:
    if not path:continue
    p='unreal/SeaplaneVR/Content/'+path[6:].split('.')[0]+'.uasset';packages[p]=N.sha(N.ROOT/p)
    if path in row['materials'] and path not in materials:
     mat=U.load_asset(path)
     if isinstance(mat,U.MaterialInstanceConstant):mat=mat.get_editor_property('parent')
     sig,graph=W.graph_proof(N,mat);materials[path]=dict(parent=mat.get_path_name(),signature=sig,graph=graph)
  assert len(s['groups'])==21
  N.write(H/'groups.json',s['groups']);N.write(H/'materials.json',materials);N.write(H/'original-assets.json',packages)
  r.update(result='CURRENT_HOME_TREE_BASES_INSPECTED',groups=len(s['groups']),trees=sum(len(g['instances']) for g in s['groups']),materials=list(materials))
 elif mode=='OPEN_APPLY':
  assert s is None;N.clean_world();before=O.observe(U,V);expected=json.loads(gzip.decompress((H/'world-before.json.gz').read_bytes()));assert stable(before)==stable(expected)
  groups=read(H/'groups.json')
  for g in groups:
   c=U.find_object(None,g['component']);assert c and c.static_mesh.get_path_name()==g['mesh']
   assert c.get_instance_count()==len(g['instances']) and c.get_editor_property('num_custom_data_floats')==0
  s=dict(before=before,groups=groups,camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view(),selection=actors.get_selected_level_actors(),preview=[]);setattr(U,KEY,s)
  r.update(result='CURRENT_HOME_ROOT_TARGETS_REINSPECTED',groups=len(groups),trees=sum(len(g['instances']) for g in groups))
 elif mode=='APPLY':
  assert not s['preview'];verify(s,O.observe(U,V));proof=read(H/'source-manifest.json');fit=read(H/'fit-proposal.json')
  assert proof['result']=='HOME_ROOT_SOURCE_SAVED_REOPENED' and N.sha(H/'HomeRootContacts01.blend')==proof['sha256'] and N.sha(H/'fit-proposal.json')==proof['fit_sha256']
  assert proof['changed']==3611 and proof['unresolved']==174
  rows=fit['rows'];assert len(rows)==3785 and len({(x['group'],x['instance']) for x in rows})==3785
  lookup={(x['group'],x['instance']):x for x in rows};unresolved={(x['group'],x['instance']) for x in fit['unresolved']}
  for index,g in enumerate(s['groups']):
   c=U.find_object(None,g['component']);assert c.get_editor_property('num_custom_data_floats')==0;c.get_owner().modify();c.modify();c.set_num_custom_data_floats(2);expected=[]
   for i in range(len(g['instances'])):
    row=lookup[index,i];values=[row['width_delta'],row['depth_local_cm']]
    if (index,i) in unresolved:assert values==[0,0]
    assert -.350001<=values[0]<=0 and values[1]>=0
    for j,value in enumerate(values):assert c.set_custom_data_value(i,j,value,i==len(g['instances'])-1 and j==1)
    expected.extend(values)
   data=list(c.get_editor_property('per_instance_sm_custom_data'));assert len(data)==len(expected) and max(abs(a-b) for a,b in zip(data,expected))<.00001
   s['preview'].append(dict(group=index,custom_sha256=V.C.digest(data),instances=len(g['instances'])))
  s['applied']=True;r.update(result='SOURCE_BACKED_HOME_ROOT_CONTACTS_APPLIED',changed=proof['changed'],unresolved=proof['unresolved'],world_delta=verify(s,O.observe(U,V)),groups=s['preview']);N.write(H/'applied.json',r)
 elif mode=='SAVE':
  assert s.get('applied') and not s.get('saved');after=O.observe(U,V);delta=verify(s,after)
  assert U.EditorLoadingAndSavingUtils.save_map(world,N.MAP) and U.EditorLoadingAndSavingUtils.load_map(N.MAP)
  persisted=O.observe(U,V);assert stable(persisted)==stable(after);N.clean_world();s.update(saved=True,after=persisted)
  for g in s['groups']:assert U.find_object(None,g['component']).get_editor_property('num_custom_data_floats')==2
  (H/'world-after.json.gz').write_bytes(gzip.compress(json.dumps(persisted).encode(),mtime=0))
  for p,digest in read(H/'original-assets.json').items():assert N.sha(N.ROOT/p)==digest,p
  r.update(result='HOME_ROOT_CONTACTS_SAVED_REOPENED',world_delta=delta,map_sha256=N.sha(N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap'),packages={},source_blends={'HomeRootContacts01.blend':N.sha(H/'HomeRootContacts01.blend')},changed=3611,unresolved=174);N.write(H/'saved-manifest.json',r)
 elif mode=='CLOSE_SAVED':
  assert s.get('saved') and stable(O.observe(U,V))==stable(s['after']);N.clean_world();ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);actors.clear_actor_selection_set();r['result']='SAVED_ROOT_CONTACT_SESSION_CLOSED';N.write(H/(run_id+'.json'),r);U.SystemLibrary.execute_console_command(world,'QUIT_EDITOR');return json.dumps(r)
 elif mode=='INSPECT_ROOT_GEOMETRY':
  rows=[];Q=N.module('probe_journey_spawn');ignored=[a for a in actors.get_all_level_actors() if 'NAV_' not in a.get_actor_label()]
  for index in [15,18]:
   g=s['groups'][index];c=U.find_object(None,g['component']);m=c.static_mesh;lods=[]
   for lod in range(m.get_num_lods()):
    sections=[]
    for j in range(m.get_num_sections(lod)):
     slot=sub.get_lod_material_slot(m,lod,j)
     if slot!=0:continue
     d=U.ProceduralMeshLibrary.get_section_from_static_mesh(m,lod,j);sections.append(dict(index=j,slot=slot,vertices=[N.xyz(v) for v in d[0]],triangles=list(d[1]),normals=[N.xyz(v) for v in d[2]],uvs=[[v.x,v.y] for v in d[3]]))
    if sections:lods.append(dict(lod=lod,sections=sections))
   (H/('root-geometry-%02d.json.gz'%index)).write_bytes(gzip.compress(json.dumps(dict(group=index,mesh=g['mesh'],lods=lods)).encode(),mtime=0))
   instance=2 if index==15 else 0;t=c.get_instance_transform(instance,True);points=[]
   for x in [-120,-60,0,60,120]:
    for y in [-120,-60,0,60,120]:
     p=t.transform_location(U.Vector(x,y,0));hit=Q.hit_record(U,U.SystemLibrary.line_trace_single_by_profile(world,p+U.Vector(0,0,250),p-U.Vector(0,0,400),U.Name('BlockAll'),True,ignored,U.DrawDebugTrace.NONE,False));points.append(dict(local=[x,y,0],world=N.xyz(p),hit=hit))
   rows.append(dict(group=index,instance=instance,points=points))
  N.write(H/'root-support-survey.json',rows);r.update(result='TWO_ROOT_BASES_AND_SUPPORTS_INSPECTED',groups=[15,18])
 elif mode=='PREVIEW_TWO_ROOTS':
  assert not s.get('preview');verify(s,O.observe(U,V));s['preview']=[]
  for group,instance,depth in [(15,2,45.),(18,0,25.)]:
   g=s['groups'][group];c=U.find_object(None,g['component']);mat=c.get_material(0);limit=mat.get_editor_property('max_world_position_offset_displacement');scale=g['instances'][instance]['scale'][2]
   assert depth*scale+10<limit,(depth,scale,limit);assert c.get_editor_property('num_custom_data_floats')==0
   c.get_owner().modify();c.modify();c.set_num_custom_data_floats(2);assert c.set_custom_data_value(instance,1,depth,True)
   data=list(c.get_editor_property('per_instance_sm_custom_data'));expected=[0.]*(2*len(g['instances']));expected[instance*2+1]=depth;assert data==expected
   s['preview'].append(dict(group=group,instance=instance,depth_local_cm=depth,custom_sha256=V.C.digest(data),original_wpo_bound_cm=limit))
  r.update(result='TWO_ROOT_CONTACT_PREVIEWS_ONLY',preview=s['preview']);N.write(H/'preview.json',r)
 elif mode=='RESTORE_PREVIEW':
  verify(s,O.observe(U,V));assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);s['preview']=[];N.clean_world();assert stable(O.observe(U,V))==stable(s['before']);r['result']='EXACT_ORIGINAL_MAP_RELOADED'
 elif mode=='EXPORT_FIT_INPUTS':
  assert not s.get('preview');verify(s,O.observe(U,V));Q=N.module('probe_journey_spawn');ignored=[a for a in actors.get_all_level_actors() if not a.get_actor_label().startswith('NavRuntime_COLQ_')];rows=[];receivers={};geometry=[]
  for index,g in enumerate(s['groups']):
   c=U.find_object(None,g['component']);m=c.static_mesh;lods=[]
   for lod in range(m.get_num_lods()):
    sections=[]
    for j in range(m.get_num_sections(lod)):
     slot=sub.get_lod_material_slot(m,lod,j)
     if slot!=0:continue
     d=U.ProceduralMeshLibrary.get_section_from_static_mesh(m,lod,j);sections.append(dict(index=j,slot=slot,vertices=[N.xyz(v) for v in d[0]],triangles=list(d[1]),normals=[N.xyz(v) for v in d[2]],uvs=[[v.x,v.y] for v in d[3]]))
    if sections:lods.append(dict(lod=lod,sections=sections))
   path=H/('fit-root-%02d.json.gz'%index);path.write_bytes(gzip.compress(json.dumps(dict(group=index,mesh=g['mesh'],lods=lods)).encode(),mtime=0))
   mat=c.get_material(0);geometry.append(dict(group=index,file=path.name,sha256=N.sha(path),max_wpo_cm=mat.get_editor_property('max_world_position_offset_displacement'),material=g['materials'][0]))
   for item in g['instances']:
    p=U.Vector(*item['position']);hit=Q.hit_record(U,U.SystemLibrary.line_trace_single_by_profile(world,p+U.Vector(0,0,80),p-U.Vector(0,0,400),U.Name('BlockAll'),True,ignored,U.DrawDebugTrace.NONE,False));rows.append(dict(group=index,instance=item['index'],hit=hit))
    if hit['blocking_hit']:receivers[hit['component']]=hit['actor']
  terrain=[]
  for i,(cp,ap) in enumerate(receivers.items()):
   c=U.find_object(None,cp);m=c.static_mesh;t=c.get_world_transform();sections=[]
   for j in range(m.get_num_sections(0)):
    d=U.ProceduralMeshLibrary.get_section_from_static_mesh(m,0,j);sections.append(dict(vertices_world_cm=[N.xyz(t.transform_location(v)) for v in d[0]],triangles=list(d[1])))
   path=H/('fit-ground-%02d.json.gz'%i);path.write_bytes(gzip.compress(json.dumps(dict(component=cp,actor=ap,mesh=m.get_path_name(),sections=sections)).encode(),mtime=0));terrain.append(dict(component=cp,actor=ap,label=c.get_owner().get_actor_label(),mesh=m.get_path_name(),file=path.name,sha256=N.sha(path)))
  N.write(H/'fit-inputs.json',dict(groups=s['groups'],roots=geometry,terrain=terrain,contacts=rows));r.update(result='CURRENT_HOME_ROOT_AND_SUPPORT_GEOMETRY_EXPORTED',roots=len(rows),missed_centres=sum(not x['hit']['blocking_hit'] for x in rows),support_meshes=len(terrain))
 elif mode.startswith('POSE_'):
  v=read(H/'views.json')[mode[5:].lower()];p=v['position_cm'];d=[b-a for a,b in zip(p,v['target_cm'])];rot=U.Rotator(math.degrees(math.atan2(d[2],math.hypot(d[0],d[1]))),math.degrees(math.atan2(d[1],d[0])),0)
  ed.set_level_viewport_camera_info(U.Vector(*p),rot);level.editor_set_game_view(True);actors.clear_actor_selection_set();r['result']='ROOT_REVIEW_CAMERA_SET'
 elif mode=='CLOSE_READONLY':
  assert stable(O.observe(U,V))==stable(s['before']);N.clean_world();ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);actors.clear_actor_selection_set();r['result']='READ_ONLY_ROOT_SESSION_CLOSED';N.write(H/(run_id+'.json'),r);U.SystemLibrary.execute_console_command(world,'QUIT_EDITOR');return json.dumps(r)
 else:raise ValueError(mode)
 verify(s,O.observe(U,V));N.write(H/(run_id+'.json'),r);return json.dumps(r)
