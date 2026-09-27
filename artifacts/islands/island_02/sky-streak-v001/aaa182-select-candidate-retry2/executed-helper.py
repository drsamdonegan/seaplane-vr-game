"""Serial sky-seam diagnosis, isolated material preview and verified save/reopen."""
from pathlib import Path
import json,gzip,re,os,traceback
H=Path(__file__).parent
KEY='_sky_streak_182'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def normal(v):return json.loads(re.sub(r'0x[0-9a-fA-F]+','ADDR',json.dumps(v)))
def main(N,mode,run_id):
 U=N.U;E=U.MaterialEditingLibrary
 ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem)
 V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit');W=N.module('new_island_water_native');P=N.module('probe_production_water')
 assert os.getpid()==read(N.ROOT/'gates/mcp/aaa182-sky-streak-native-1/editor-process.json')['pid']
 N.clean_world(mode=='OPEN');s=getattr(U,KEY,None)
 out=H/run_id;out.mkdir(exist_ok=False);(out/'executed-helper.py').write_bytes(Path(__file__).read_bytes())
 r=dict(mode=mode,pid=os.getpid())
 try:
  if mode=='OPEN':
   assert not s
   assert N.sha(N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap')=='e0e3395ed5e1f936e5026601d23b2f1e237d169ac8274bafc5a8f11f58ace8ed'
   before=normal(O.observe(U,V));expected=normal(json.loads(gzip.decompress((H.with_name('cliff-light-even-v001')/'production-world.json.gz').read_bytes())))
   V.C.equal(before,expected,'Exact delivered world before sky diagnosis')
   sky=next(a for a in U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors() if a.get_actor_label()=='SkyDome')
   c=sky.static_mesh_component;mi=c.get_material(0);parent=mi.get_editor_property('parent');sig,graph=W.graph_proof(N,parent)
   s=dict(before=before,camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view(),sky=c.get_path_name(),material=mi.get_path_name(),hidden=False)
   setattr(U,KEY,s)
   (H/'world-before.json.gz').write_bytes(gzip.compress(json.dumps(before).encode(),mtime=0))
   textures=[]
   for n in E.get_material_expressions(parent):
    if isinstance(n,U.MaterialExpressionTextureSample):
     tex=n.get_editor_property('texture')
     if tex:textures.append(dict(node=n.get_name(),path=tex.get_path_name(),size=[tex.blueprint_get_size_x(),tex.blueprint_get_size_y()],settings={k:P.encode(tex.get_editor_property(k)) for k in ('srgb','compression_settings','lod_group','never_stream','max_texture_size','address_x','address_y')}))
   N.write(H/'inspection.json',dict(sky=s['sky'],material=s['material'],signature=sig,graph=graph,textures=textures))
   r.update(result='DELIVERED_WORLD_INSPECTED',actors=len(before['actors']))
  elif mode=='PREPARE':
   assert s and not s.get('candidate')
   src=U.load_asset(s['material']);parent=src.get_editor_property('parent')
   assert W.graph_proof(N,parent)[0]==read(H/'inspection.json')['signature']
   dest='/Game/SeaplaneVR/Islands/Island02/SkySeam_V1'
   assert not U.EditorAssetLibrary.does_asset_exist(dest+'/M_RegionalSkySeam01')
   m=U.EditorAssetLibrary.duplicate_asset(parent.get_path_name(),dest+'/M_RegionalSkySeam01');assert m
   nodes={n.get_name():n for n in E.get_material_expressions(m)}
   sample=nodes['MaterialExpressionTextureSample_0'];uv=nodes['MaterialExpressionCustom_0']
   before_mode=str(sample.get_editor_property('mip_value_mode'))
   sample.set_editor_property('mip_value_mode',U.TextureMipValueMode.TMVM_DERIVATIVE)
   g=N.module('build_forest_floor_materials').Graph(m)
   for op,pin in [('ddx','DDX(UVs)'),('ddy','DDY(UVs)')]:
    derivative=g.custom('Continuous panorama '+op+' across longitude wrap','float2 d='+op+'(UV); d.x-=round(d.x); return d;',dict(UV=uv),2)
    g.link(derivative,sample,pin)
   errors=list(E.recompile_material(m));assert not errors,errors
   assert U.EditorAssetLibrary.save_loaded_asset(m,False)
   mi=U.EditorAssetLibrary.duplicate_asset(src.get_path_name(),dest+'/MI_RegionalSkySeam01');assert mi
   E.set_material_instance_parent(mi,m);E.update_material_instance(mi);assert U.EditorAssetLibrary.save_loaded_asset(mi,False)
   s['candidate']=mi.get_path_name();sig,graph=W.graph_proof(N,m)
   N.write(H/'candidate.json',dict(material=s['candidate'],parent=m.get_path_name(),signature=sig,graph=graph,mip_mode_before=before_mode,mip_mode_after=str(sample.get_editor_property('mip_value_mode')),compile_errors=errors))
   r.update(result='SEAM_SAMPLING_CANDIDATE_SAVED',material=s['candidate'])
  elif mode in ('SELECT_CANDIDATE','SELECT_ORIGINAL'):
   assert s and not s['hidden'];path=s['candidate'] if mode=='SELECT_CANDIDATE' else s['material']
   U.find_object(None,s['sky']).set_material(0,U.load_asset(path));level.editor_invalidate_viewports()
   s['selected']=mode=='SELECT_CANDIDATE';r.update(result='SKY_MATERIAL_PREVIEW',material=path,scene_saved=False)
  elif mode.startswith('POSE_'):
   assert s
   name=mode[5:].lower();views=read(N.ROOT/'gates/journey-package/runtime-home-refresh-review-1/review-plan.json')['views']
   v=next(v for v in views if v['name']==('arch' if name.startswith('sky') else 'home_water' if name=='home_sky' else name))
   pos=U.Vector(*v['position_cm']);p,y,roll=v['rotation_deg'];p+=14 if name=='sky' else 0
   if name=='sky_left':p+=23;y-=15
   if name=='sky_right':p+=23;y+=15
   if name=='home_sky':p=30
   rot=U.Rotator(pitch=p,yaw=y,roll=roll)
   ed.set_level_viewport_camera_info(pos,rot);level.editor_set_game_view(True);level.editor_invalidate_viewports()
   r.update(result='POSE_SET',position_cm=N.xyz(pos),rotation=[p,y,roll])
  elif mode in ('HIDE_SKY','RESTORE_SKY'):
   assert s
   c=U.find_object(None,s['sky']);c.set_visibility(mode=='RESTORE_SKY');s['hidden']=mode=='HIDE_SKY';level.editor_invalidate_viewports()
   r.update(result='TEMPORARY_SKY_VISIBILITY',visible=not s['hidden'],saved=False)
  elif mode=='SAVE':
   assert s and s.get('selected') and not s['hidden'] and not s.get('saved')
   assert read(H/'visual-review.json')['decision']=='retain_seam_fix'
   expected=json.loads(json.dumps(s['before']));a=U.find_object(None,s['sky']).get_owner().get_path_name();row=expected['actors'][a]['components'][s['sky']]
   for field in ('materials','override_materials'):row[field][0]=s['candidate']
   V.C.equal(normal(O.observe(U,V)),expected,'Only sky material binding changed')
   content=N.ROOT/'unreal/SeaplaneVR/Content';mapfile=content/'SeaplaneVR/Maps/L_IslandJourney_V1.umap'
   backup=H/'JourneyBeforeSkySeam.umap.rollback';assert not backup.exists();backup.write_bytes(mapfile.read_bytes())
   assert N.sha(backup)=='e0e3395ed5e1f936e5026601d23b2f1e237d169ac8274bafc5a8f11f58ace8ed'
   assert level.save_current_level();N.clean_world()
   assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);N.clean_world()
   V.C.equal(normal(O.observe(U,V)),expected,'Exact world after native saved-map reopen')
   mi=U.load_asset(s['candidate']);assert W.graph_proof(N,mi.get_editor_property('parent'))[0]==read(H/'candidate.json')['signature']
   s['saved']=True;s['expected']=expected
   packages={p.relative_to(N.ROOT).as_posix():N.sha(p) for p in (content/'SeaplaneVR/Islands/Island02/SkySeam_V1').glob('*.uasset')};assert len(packages)==2
   r.update(result='SKY_SEAM_SAVED_REOPENED',map_sha256=N.sha(mapfile),built_data_sha256=N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1_BuiltData.uasset'),packages=packages,material=s['candidate'],actors=len(expected['actors']),scope='Only SkyDome slot0 materials/override changed; every other observed field exact')
   (H/'production-world.json.gz').write_bytes(gzip.compress(json.dumps(expected).encode(),mtime=0));N.write(H/'production-manifest.json',r)
  elif mode=='CLOSE':
   assert s and not s['hidden'] and (not s.get('selected') or s.get('saved'));expected=s.get('expected',s['before']);V.C.equal(normal(O.observe(U,V)),expected,'Scene matches declared checkpoint')
   assert U.EditorLoadingAndSavingUtils.load_map(N.MAP)
   N.clean_world();V.C.equal(normal(O.observe(U,V)),expected,'Saved production world verified')
   ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game'])
   r.update(result='VERIFIED_EDITOR_CLOSED',saved=s.get('saved',False));N.write(out/'result.json',r)
   U.SystemLibrary.execute_console_command(ed.get_editor_world(),'QUIT_EDITOR');return json.dumps(r)
  else:raise ValueError(mode)
  N.write(out/'result.json',r);return json.dumps(r)
 except Exception:
  r.update(error=traceback.format_exc());N.write(out/'result.json',r);raise
