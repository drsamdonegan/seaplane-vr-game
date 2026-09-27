"""Serial native material/geometry diagnosis, starting from exact accepted H227."""
from pathlib import Path
import os,json,gzip,copy,math,runpy,traceback
H=Path(__file__).parent;KEY='_aaa229_cliff_structure';DEST='/Game/SeaplaneVR/Islands/HomeCliffStructure_V1'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def stable(w):return runpy.run_path(str(H.with_name('two-island-art-v001')/'native.py'))['stable_world'](w)
def verify(s,w):
 expected=copy.deepcopy(s['before'])
 for row in s.get('materials',[]):
   for key in ['materials','override_materials']:expected['actors'][row['actor']]['components'][row['component']][key][row['slot']]=row['new']
 assert stable(w)==stable(expected),'Unexpected scene change'
def main(N,mode,run_id):
 try:return operate(N,mode,run_id)
 except Exception:
  r=dict(mode=mode,error=traceback.format_exc());N.write(H/(run_id+'-failure.json'),r);return json.dumps(r)
def operate(N,mode,run_id):
 U=N.U;E=U.MaterialEditingLibrary;assert os.getpid()==read(H/'editor-owner.json')['pid'];world=N.clean_world(mode=='OPEN');O=N.module('assign_production_cockpit');V=N.module('make_navigation_scene');ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);actors=U.get_editor_subsystem(U.EditorActorSubsystem);s=getattr(U,KEY,None);r=dict(mode=mode,pid=os.getpid())
 if mode=='OPEN':
  assert s is None;w=O.observe(U,V);assert stable(w)==stable(json.loads(gzip.decompress((H/'world-baseline.json.gz').read_bytes())));bindings=read(H/'bindings.json');targets=[]
  for b in bindings:
   c=w['actors'][b['actor']]['components'][b['component']];assert c['mesh']==b['mesh'] and c['world_transform']==b['transform'] and c['materials']==b['materials']
   for j,m in enumerate(c['materials']):
    if 'MI_HomeRockLight02.' in m and c.get('observable_render_eligible'):targets.append(dict(actor=b['actor'],component=b['component'],slot=j,old=m))
  assert len(targets)==2;W=N.module('new_island_water_native');mi=U.load_asset(targets[0]['old']);parent=mi.get_editor_property('parent');sig,graph=W.graph_proof(N,parent);N.write(H/'material-inspection.json',dict(instance=mi.get_path_name(),parent=parent.get_path_name(),signature=sig,graph=graph,scalars=[dict(name=str(x.parameter_info.name),value=x.parameter_value) for x in mi.get_editor_property('scalar_parameter_values')]));s=dict(before=w,camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view(),targets=targets,materials=[],owned_assets=[]);setattr(U,KEY,s);r.update(result='H227_CLIFF_GEOMETRY_AND_MATERIAL_INSPECTED',actors=len(w['actors']),targets=targets)
 elif mode=='REFRESH':U.SystemLibrary.execute_console_command(world,'ModelContextProtocol.RefreshTools');r['result']='REFRESHED_RECONNECT_CLIENT'
 elif mode=='INSPECT_DIFFERENCES':
  w=O.observe(U,V);expected=copy.deepcopy(s['before'])
  for row in s.get('materials',[]):expected['actors'][row['actor']]['components'][row['component']]['materials'][row['slot']]=row['new']
  before=stable(expected);after=stable(w);diff=[]
  def compare(a,b,path):
   if type(a)!=type(b):diff.append(dict(path=path,before=a,after=b))
   elif isinstance(a,dict):
    for k in set(a)|set(b):compare(a.get(k),b.get(k),path+'/'+str(k))
   elif a!=b:diff.append(dict(path=path,before=a,after=b))
  compare(before,after,'');N.write(H/'diagnostic-differences.json',diff);r.update(result='DIFFERENCES_INSPECTED',differences=diff);return json.dumps(r)
 elif mode=='CLAY':
  assert not s['materials'];verify(s,O.observe(U,V));path=DEST+'/M_CliffClayStudy01';assert not U.EditorAssetLibrary.does_asset_exist(path);m=U.AssetToolsHelpers.get_asset_tools().create_asset('M_CliffClayStudy01',DEST,U.Material,U.MaterialFactoryNew());assert m;colour=E.create_material_expression(m,U.MaterialExpressionConstant3Vector);colour.set_editor_property('constant',U.LinearColor(.38,.36,.32,1));rough=E.create_material_expression(m,U.MaterialExpressionConstant);rough.set_editor_property('r',.88);assert E.connect_material_property(colour,'',U.MaterialProperty.MP_BASE_COLOR) and E.connect_material_property(rough,'',U.MaterialProperty.MP_ROUGHNESS);E.recompile_material(m);assert U.EditorAssetLibrary.save_loaded_asset(m,False);s['owned_assets'].append(m.get_path_name());rows=[]
  for row in s['targets']:
   c=U.find_object(None,row['component']);c.get_owner().modify();c.modify();c.set_material(row['slot'],m);rows.append(dict(row,new=m.get_path_name()))
  s['materials']=rows;r.update(result='UNSAVED_PLAIN_MATERIAL_DIAGNOSIS',bindings=len(rows),geometry_unchanged=True)
 elif mode=='RESTORE':
  assert s['materials'];verify(s,O.observe(U,V));assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);s['materials']=[];r['result']='SAVED_H227_RESTORED'
 elif mode=='REMOVE_DIAGNOSTIC':
  assert not s['materials'];verify(s,O.observe(U,V));assert s['owned_assets']==[DEST+'/M_CliffClayStudy01.M_CliffClayStudy01']
  for p in s['owned_assets']:assert U.EditorAssetLibrary.delete_asset(p)
  s['owned_assets']=[];r['result']='OWNED_CLAY_MATERIAL_REMOVED'
 elif mode.startswith('POSE_'):
  v=read(H/'views.json')[mode[5:].lower()];p=v['position_cm'];d=[b-a for a,b in zip(p,v['target_cm'])];ed.set_level_viewport_camera_info(U.Vector(*p),U.Rotator(math.degrees(math.atan2(d[2],math.hypot(d[0],d[1]))),math.degrees(math.atan2(d[1],d[0])),0));level.editor_set_game_view(True);actors.clear_actor_selection_set();r['result']='CLIFF_CAMERA_SET'
 elif mode=='CLOSE_READONLY':
  assert not s['materials'] and not s['owned_assets'];verify(s,O.observe(U,V));N.clean_world();ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);r['result']='CLIFF_DIAGNOSIS_SESSION_CLOSED';N.write(H/(run_id+'.json'),r);U.SystemLibrary.execute_console_command(world,'QUIT_EDITOR');return json.dumps(r)
 else:raise ValueError(mode)
 if s:verify(s,O.observe(U,V))
 N.write(H/(run_id+'.json'),r);return json.dumps(r)
