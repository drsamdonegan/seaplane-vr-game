"""Serial water appearance inspection and bounded material trials; no flight inputs."""
from pathlib import Path
import os,json,gzip,math,runpy,copy
H=Path(__file__).parent;OWNER=None;KEY='_aaa210_water'
DEST='/Game/SeaplaneVR/Islands/WaterNatural_V1'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def stable(w):return runpy.run_path(str(H.with_name('two-island-art-v001')/'native.py'))['stable_world'](w)
def verify(s,w):
 a=copy.deepcopy(w)
 for cp,b in s.get('hides',{}).items():
  c=a['actors'][b['actor']]['components'][cp];old=s['before']['actors'][b['actor']]['components'][cp];assert not c['visible']
  for k in ['visible','observable_render_eligible']:c[k]=old[k]
 for cp,b in s.get('bindings',{}).items():
  c=a['actors'][b['actor']]['components'][cp];old=s['before']['actors'][b['actor']]['components'][cp]
  assert c['materials']==[b['new']] and c['override_materials']==[b['new']]
  c['materials']=old['materials'];c['override_materials']=old['override_materials']
 assert stable(a)==stable(s['before']),'Unexpected scenery change'
 return dict(actors=len(w['actors']),water_material_bindings=len(s.get('bindings',{})),all_other_world_fields_exact=True)
def main(N,mode,run_id):
 U=N.U;assert os.getpid()==OWNER;world=N.clean_world(mode=='OPEN');E=U.MaterialEditingLibrary
 actors=U.get_editor_subsystem(U.EditorActorSubsystem);ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem)
 O=N.module('assign_production_cockpit');V=N.module('make_navigation_scene');W=N.module('new_island_water_native');s=getattr(U,KEY,None);r=dict(mode=mode,pid=os.getpid())
 if mode=='OPEN':
  assert s is None;before=O.observe(U,V);expected=json.loads(gzip.decompress((H.with_name('home-crest-v001')/'world-after.json.gz').read_bytes()));assert stable(before)==stable(expected)
  s=dict(before=before,camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view(),selection=list(actors.get_selected_level_actors()),targets={},bindings={});setattr(U,KEY,s)
  (H/'world-before.json.gz').write_bytes(gzip.compress(json.dumps(before).encode(),mtime=0));graphs={};originals={}
  P=N.module('probe_production_water')
  for label in ['GEN_Sea','GEN_DeepOcean']:
   ap,a=next((p,a) for p,a in before['actors'].items() if a['label']==label);cp,c=next((p,c) for p,c in a['components'].items() if c.get('mesh'));comp=U.find_object(None,cp);mi=comp.get_material(0);mat=mi.get_editor_property('parent') if isinstance(mi,U.MaterialInstance) else mi
   sig,g=W.graph_proof(N,mat);graphs[label]=dict(material=mi.get_path_name(),parent=mat.get_path_name(),signature=sig,graph=g)
   s['targets'][label]=dict(actor=ap,component=cp,material=mi.get_path_name(),parent=mat.get_path_name(),facts=c)
   if isinstance(mi,U.MaterialInstance):
    graphs[label]['parameters']={}
    for kind in ['scalar','vector','texture']:
     getter=getattr(E,'get_material_instance_'+kind+'_parameter_value');graphs[label]['parameters'][kind]={str(n):P.encode(getter(mi,n)) for n in getattr(E,'get_'+kind+'_parameter_names')(mi)}
   for asset in [mi,mat]:
    p='unreal/SeaplaneVR/Content/'+asset.get_path_name()[6:].split('.')[0]+'.uasset';originals[p]=N.sha(N.ROOT/p)
  N.write(H/'inspection.json',s['targets']);N.write(H/'graphs-before.json',graphs);N.write(H/'original-assets.json',originals);r.update(result='CURRENT_SHARED_SEA_AND_DEEP_OCEAN_INSPECTED',actors=len(before['actors']),targets=s['targets'])
 elif mode=='ARC_GEOMETRY':
  q=read(H/'arc-screen-projection.json')['water_intersections_cm'][2];near=[];meshes=[]
  for a in actors.get_all_level_actors():
   if a.is_hidden_ed():continue
   for c in a.get_components_by_class(U.StaticMeshComponent):
    if not c.static_mesh or not c.is_visible() or c.get_editor_property('hidden_in_game'):continue
    centre,extent,radius=U.SystemLibrary.get_component_bounds(c)
    if abs(centre.x-q[0])>extent.x+1500 or abs(centre.y-q[1])>extent.y+1500:continue
    row=dict(label=a.get_actor_label(),actor=a.get_path_name(),component=c.get_path_name(),mesh=c.static_mesh.get_path_name(),world_transform=V.tlist(c.get_world_transform()) if hasattr(V,'tlist') else N.pose(c.get_world_transform()),bounds=[N.xyz(centre-extent),N.xyz(centre+extent)],materials=[c.get_material(i).get_path_name() for i in range(c.get_num_materials())]);near.append(row)
    if a.get_actor_label() in ['NavRuntime_SM_NAV_DeepSeabed','NavRuntime_SM_NAV_EntranceSeabed']:
     sections=[]
     for i in range(c.static_mesh.get_num_sections(0)):
      data=U.ProceduralMeshLibrary.get_section_from_static_mesh(c.static_mesh,0,i);sections.append(dict(vertices_world_cm=[N.xyz(c.get_world_transform().transform_location(v)) for v in data[0]],triangles=list(data[1])))
     p=H/(a.get_actor_label()+'-geometry.json.gz');p.write_bytes(gzip.compress(json.dumps(dict(metadata=row,sections=sections)).encode(),mtime=0));meshes.append(dict(file=p.name,sha256=N.sha(p)))
  N.write(H/'arc-geometry-inspection.json',dict(query_cm=q,nearby=near,meshes=meshes));r.update(result='ARC_AREA_VISIBLE_GEOMETRY_INSPECTED',nearby=[x['label'] for x in near],meshes=meshes)
 elif mode=='BED_MATERIAL':
  records={}
  for row in read(H/'arc-geometry-inspection.json')['nearby']:
   if row['label'] not in ['NavRuntime_SM_NAV_DeepSeabed','NavRuntime_SM_NAV_EntranceSeabed','NavRuntime_SM_NAV_OuterShelf']:continue
   c=U.find_object(None,row['component']);mi=c.get_material(0);mat=mi.get_editor_property('parent');sig,g=W.graph_proof(N,mat)
   record=dict(label=row['label'],component=row['component'],material=mi.get_path_name(),parent=mat.get_path_name(),signature=sig,graph=g,parameters={})
   P=N.module('probe_production_water')
   for kind in ['scalar','vector','texture']:
    getter=getattr(E,'get_material_instance_'+kind+'_parameter_value');record['parameters'][kind]={str(n):P.encode(getter(mi,n)) for n in getattr(E,'get_'+kind+'_parameter_names')(mi)}
   records[row['label']]=record
  N.write(H/'bed-materials-before.json',records);r.update(result='HOME_SEABED_MATERIALS_INSPECTED',materials=[v['material'] for v in records.values()])
 elif mode.startswith('HIDE_'):
  labels={'ENTRANCE':'NavRuntime_SM_NAV_EntranceSeabed','DEEP':'NavRuntime_SM_NAV_DeepSeabed','SHELF':'NavRuntime_SM_NAV_OuterShelf','OCEAN':'GEN_DeepOcean'};label=labels[mode[5:]];row=next(r for r in read(H/'arc-geometry-inspection.json')['nearby'] if r['label']==label);c=U.find_object(None,row['component']);assert c.is_visible();c.set_visibility(False,False);s.setdefault('hides',{})[row['component']]=dict(actor=row['actor']);r.update(result='ONE_VISIBLE_SEABED_SURFACE_HIDDEN_FOR_ATTRIBUTION',label=label)
 elif mode=='RESTORE_VISIBILITY':
  for cp,b in s.get('hides',{}).items():U.find_object(None,cp).set_visibility(s['before']['actors'][b['actor']]['components'][cp]['visible'],False)
  s['hides']={};r['result']='ALL_DIAGNOSTIC_VISIBILITY_RESTORED'
 elif mode=='PREPARE':
  assert s and not s.get('candidate');verify(s,O.observe(U,V));t=s['targets']['GEN_Sea'];assert not U.EditorAssetLibrary.does_asset_exist(DEST+'/M_WaterNatural01')
  mat=U.EditorAssetLibrary.duplicate_asset(t['parent'],DEST+'/M_WaterNatural01');assert mat
  sig,g=W.graph_proof(N,mat);assert sig==read(H/'graphs-before.json')['GEN_Sea']['signature']
  mi=U.EditorAssetLibrary.duplicate_asset(t['material'],DEST+'/MI_WaterNatural01');assert mi;E.set_material_instance_parent(mi,mat);E.update_material_instance(mi)
  s.update(candidate=mat.get_path_name(),instance=mi.get_path_name());r.update(result='EXACT_WATER_CANDIDATE_PREPARED',candidate=s['candidate'])
 elif mode.startswith('TRIAL_'):
  key=mode[6:].lower();plan=read(H/'trials.json')[key];mat=U.load_asset(s['candidate']);base=read(H/'graphs-before.json')['GEN_Sea']['graph'];nodes={n.get_name():n for n in E.get_material_expressions(mat)}
  originals={n['node'].split(':')[-1]:n['properties']['code'] for n in base['nodes'] if n['class']=='MaterialExpressionCustom'}
  assert set(plan['changes'])<=set(originals)
  for name,code in originals.items():nodes[name].set_editor_property('code',plan['changes'].get(name,code))
  errors=list(E.recompile_material(mat));N.write(H/('compile-'+key+'.json'),dict(errors=errors));assert not errors
  mi=U.load_asset(s['instance']);E.update_material_instance(mi);t=s['targets']['GEN_Sea'];c=U.find_object(None,t['component']);c.get_owner().modify();c.modify();c.set_material(0,mi);s['bindings'][t['component']]=dict(actor=t['actor'],old=t['material'],new=mi.get_path_name());s['trial']=key
  sig,g=W.graph_proof(N,mat);N.write(H/('graph-'+key+'.json'),dict(signature=sig,graph=g));r.update(result='BOUNDED_WATER_TRIAL_APPLIED',trial=key,changed_nodes=list(plan['changes']),compile_errors=errors,world_delta=verify(s,O.observe(U,V)))
 elif mode=='SAVE':
  assert s.get('trial')=='waves' and not s.get('hides');after=O.observe(U,V);delta=verify(s,after)
  plan=read(H/'trials.json')[s['trial']];mat=U.load_asset(s['candidate']);mi=U.load_asset(s['instance']);sig,g=W.graph_proof(N,mat)
  original=read(H/'graphs-before.json')['GEN_Sea'];normalized=json.loads(json.dumps(g).replace(s['candidate'],original['parent']))
  base=original['graph'];bn={n['node'].split(':')[-1]:n for n in base['nodes']};changed=[]
  for n in normalized['nodes']:
   name=n['node'].split(':')[-1]
   if name in plan['changes']:
    assert n['properties']['code']==plan['changes'][name];changed.append(name);n['properties']['code']=bn[name]['properties']['code']
  assert normalized==base and set(changed)==set(plan['changes']),'Undeclared graph delta'
  P=N.module('probe_production_water')
  for kind in ['scalar','vector','texture']:
   getter=getattr(E,'get_material_instance_'+kind+'_parameter_value');values={str(n):P.encode(getter(mi,n)) for n in getattr(E,'get_'+kind+'_parameter_names')(mi)}
   assert values==original['parameters'][kind],kind
  assert read(H/'compile-waves.json')['errors']==[]
  for asset in [mat,mi]:assert U.EditorAssetLibrary.save_loaded_asset(asset,False)
  assert U.EditorLoadingAndSavingUtils.save_map(world,N.MAP) and U.EditorLoadingAndSavingUtils.load_map(N.MAP)
  persisted=O.observe(U,V);assert stable(persisted)==stable(after);N.clean_world()
  persisted_sig,persisted_graph=W.graph_proof(N,U.load_asset(s['candidate']));assert persisted_sig==sig
  N.write(H/'graph-final.json',dict(signature=sig,graph=persisted_graph,changed_code_nodes=sorted(changed),all_other_graph_properties_exact=True,all_instance_parameters_exact=True))
  for p,d in read(H/'original-assets.json').items():assert N.sha(N.ROOT/p)==d
  (H/'world-after.json.gz').write_bytes(gzip.compress(json.dumps(persisted).encode(),mtime=0));s.update(saved=True,after=persisted)
  paths=['unreal/SeaplaneVR/Content/'+p[6:].split('.')[0]+'.uasset' for p in [s['candidate'],s['instance']]]
  files=['author-water.py','water-config.json','exterior-waves.hlsl','trials.json']
  r.update(result='NATURAL_TWO_ISLAND_WATER_SAVED_REOPENED',trial=s['trial'],world_delta=delta,map_sha256=N.sha(N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap'),packages={p:N.sha(N.ROOT/p) for p in paths},source_files={p:N.sha(H/p) for p in files},graph_signature=sig,changed_code_nodes=sorted(changed),compile_errors=[]);N.write(H/'saved-manifest.json',r)
 elif mode=='CLOSE_SAVED':
  assert s.get('saved') and not s.get('hides') and stable(O.observe(U,V))==stable(s['after']);N.clean_world();ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);actors.clear_actor_selection_set();r['result']='SAVED_WATER_SESSION_CLOSED';N.write(H/(run_id+'.json'),r);U.SystemLibrary.execute_console_command(world,'QUIT_EDITOR');return json.dumps(r)
 elif mode.startswith('POSE_'):
  v=read(H/'views.json')[mode[5:].lower()];p=v['position_cm'];d=[b-a for a,b in zip(p,v['target_cm'])];rot=U.Rotator(math.degrees(math.atan2(d[2],math.hypot(d[0],d[1]))),math.degrees(math.atan2(d[1],d[0])),0);ed.set_level_viewport_camera_info(U.Vector(*p),rot);level.editor_set_game_view(True);actors.clear_actor_selection_set();r['result']='WATER_CAMERA_SET'
 elif mode=='CLOSE_READONLY':
  assert stable(O.observe(U,V))==stable(s['before']);N.clean_world();ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);actors.clear_actor_selection_set();r['result']='READ_ONLY_WATER_SESSION_CLOSED';N.write(H/(run_id+'.json'),r);U.SystemLibrary.execute_console_command(world,'QUIT_EDITOR');return json.dumps(r)
 else:raise ValueError(mode)
 verify(s,O.observe(U,V));N.write(H/(run_id+'.json'),r);return json.dumps(r)
