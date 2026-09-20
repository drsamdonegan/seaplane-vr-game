"""Inspect and preview destination sky composition through serial official Unreal MCP."""
from pathlib import Path
import json,gzip,copy,os,runpy,traceback
H=Path(__file__).parent;KEY='_island02_sky_composition1';DEST='/Game/SeaplaneVR/Islands/Island02/SkyComposition_V1Trial'
def main(N,mode,run_id):
 U=N.U;V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit');W=N.module('new_island_water_native');P=N.module('probe_production_water');E=U.MaterialEditingLibrary;ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);actors=U.get_editor_subsystem(U.EditorActorSubsystem);observe=lambda:O.observe(U,V);proof=json.loads((H/'baseline.json').read_text())['saved'];content=N.ROOT/'unreal/SeaplaneVR/Content';s=getattr(U,KEY,None);owners=[json.loads(p.read_text(encoding='utf-8-sig')) for p in (N.ROOT/'gates/mcp').glob('aaa48-sky-composition-*/editor-process.json')];assert sum(o['pid']==os.getpid() for o in owners)==1
 if mode in ('MOTION_STATUS','MOTION_CANCEL'):
  assert s and s.get('motion',{}).get('run_id')==run_id
  if mode.endswith('_CANCEL') and s['motion']['active']:s['motion']['finish']('Explicit cancellation')
  return json.dumps(s['motion']['record'])
 assert not s or not s.get('motion',{}).get('active')
 out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False);(out/'executed-helper.py').write_bytes(Path(__file__).read_bytes());r=dict(result='FAIL',pid=os.getpid(),mode=mode,whole_goal_accepted=False)
 def verify():
  N.clean_world(False);V.C.equal(observe(),s['after'],'Only declared sky material binding');assert N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1.umap')==s.get('saved_map_sha',proof['map_sha256']);assert N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1_BuiltData.uasset')==proof['built_data_sha256'];assert W.graph_proof(N,U.load_asset(proof['parent']))[0]==proof['signature']
  for path,digest in s['asset_pins'].items():assert N.sha(content/path)==digest,path
 def select(enabled):
  assert s.get('candidate');c=U.find_object(None,s['component']);path=s['candidate'] if enabled else s['original'];c.get_owner().modify();c.modify();c.set_material(0,U.load_asset(path));wanted=copy.deepcopy(s['before']);row=wanted['actors'][s['actor']]['components'][s['component']];row['materials'][0]=path;row['override_materials'][0]=path;s.update(after=wanted,selected='RegionalSky01' if enabled else 'Original');verify()
 try:
  if mode=='INSPECT':
   assert not s;N.clean_world();world=observe();V.C.equal(world,json.loads(gzip.decompress((H/'world-baseline.json.gz').read_bytes())),'Current AAA45 world');a=next(a for a in actors.get_all_level_actors() if a.get_actor_label()=='SkyDome');c=a.static_mesh_component;mi=c.get_material(0);assert mi.get_path_name()=='/Game/SeaplaneVR/Environment/Materials/MI_Sky_Island.MI_Sky_Island';parent=mi.get_editor_property('parent');sig,graph=W.graph_proof(N,parent);params={kind:{str(n):P.encode(getattr(E,'get_material_instance_'+kind+'_parameter_value')(mi,n)) for n in getattr(E,'get_'+kind+'_parameter_names')(mi)} for kind in ('scalar','vector','texture')};tex=E.get_material_instance_texture_parameter_value(mi,'SkyTex');assets={mi.get_path_name(),parent.get_path_name(),tex.get_path_name()};pins={p.split('.')[0][6:]+'.uasset':N.sha(content/(p.split('.')[0][6:]+'.uasset')) for p in assets};nodes=[]
   for n in E.get_material_expressions(parent):
    props={}
    for k in ('coordinate_index','u_tiling','v_tiling','un_mirror_u','un_mirror_v','code','parameter_name','default_value','const_a','const_b'):
     try:props[k]=P.encode(n.get_editor_property(k))
     except Exception:pass
    nodes.append(dict(name=n.get_name(),type=n.get_class().get_name(),properties=props))
   texture=dict(path=tex.get_path_name(),size=[tex.blueprint_get_size_x(),tex.blueprint_get_size_y()],settings={k:P.encode(tex.get_editor_property(k)) for k in ('srgb','compression_settings','lod_group','never_stream','max_texture_size','address_x','address_y')});s=dict(pid=os.getpid(),before=world,after=world,actor=a.get_path_name(),component=c.get_path_name(),original=mi.get_path_name(),parent=parent.get_path_name(),asset_pins=pins,camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view(),selected='Original');setattr(U,KEY,s);N.write(H/'sky-inspection.json',dict(actor=s['actor'],component=s['component'],material=s['original'],parent=s['parent'],signature=sig,graph=graph,parameters=params,nodes=nodes,texture=texture,asset_pins=pins));(H/'world-before.json.gz').write_bytes(gzip.compress(json.dumps(world).encode(),mtime=0));verify();r.update(result='SKY_COMPOSITION_INSPECTED',material=mi.get_path_name(),parent=parent.get_path_name(),signature=sig,parameters=params,texture=texture)
  elif mode=='LOAD_SAVED':
   assert not s;N.clean_world();saved=json.loads((H/'saved-candidate.json').read_text());assert saved['pid']!=os.getpid();world=observe();V.C.equal(world,json.loads(gzip.decompress((H/'world-candidate.json.gz').read_bytes())),'Exact saved RegionalSky01 world');info=json.loads((H/'sky-inspection.json').read_text());c=U.find_object(None,info['component']);assert c.get_material(0).get_path_name()==saved['sky_material'];N.write(out/'reopened-material-proof.json',runpy.run_path(str(H/'material.py'))['verify'](N,H))
   for path,digest in saved['new_packages'].items():assert N.sha(content/path)==digest,path
   s=dict(pid=os.getpid(),before=json.loads(gzip.decompress((H/'world-before.json.gz').read_bytes())),after=world,actor=info['actor'],component=info['component'],original=info['material'],parent=info['parent'],asset_pins=info['asset_pins'],candidate=saved['sky_material'],selected='RegionalSky01',saved=True,saved_map_sha=saved['map_sha256'],camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view());setattr(U,KEY,s);verify();r.update(saved,result='SKY_COMPOSITION_FRESH_EDITOR_VERIFIED',pid=os.getpid(),save_pid=saved['pid'],mode=mode);N.write(H/'saved-manifest.json',r)
  else:
   assert s and s['pid']==os.getpid();verify()
   if mode=='INSPECT_PARTIAL_TEXTURE':
    tex=U.load_asset(DEST+'/T_SunflowersSky01');assert tex;assert not U.EditorAssetLibrary.does_asset_exist(DEST+'/M_RegionalSky01');r.update(result='PARTIAL_TEXTURE_INSPECTED',texture=tex.get_path_name(),size=[tex.blueprint_get_size_x(),tex.blueprint_get_size_y()],dirty=O.dirty_package_names(U),settings={k:P.encode(tex.get_editor_property(k)) for k in ('srgb','compression_settings','lod_group','never_stream','max_texture_size','address_x','address_y')});N.write(H/'partial-texture.json',r)
   elif mode=='PREPARE':
    assert not s.get('candidate');result=runpy.run_path(str(H/'material.py'))['prepare'](N,H,DEST);s['candidate']=result['material'];r.update({k:v for k,v in result.items() if k!='graph'});verify()
   elif mode in ('SELECT_CANDIDATE','SELECT_ORIGINAL'):
    select(mode=='SELECT_CANDIDATE');r.update(result='SKY_PREVIEW_SELECTED',selected=s['selected'])
   elif mode=='TIMING_START':return runpy.run_path(str(H/'perf.py'))['start'](N,s,out,run_id,observe,select,True)
   elif mode=='MOTION_START':return runpy.run_path(str(H/'motion.py'))['start'](N,s,out,run_id,observe)
   elif mode.startswith('VIEW_'):
    views=json.loads((N.ROOT/'scripts/game/new_island_art_views.json').read_text())['views'];views.update(bowl_waterline=dict(position=[0,145,1.4],target=[0,238,20]),sky_bowl=dict(position=[0,180,3],target=[0,180,100]),shelf_detail=dict(position=[4,217,2.2],target=[18,226,-.6]));name={'VIEW_BEACH':'beach_to_water','VIEW_BOWL':'bowl_waterline','VIEW_SKY':'sky_bowl','VIEW_SHELF':'shelf_detail','VIEW_WHOLE':'whole_island','VIEW_HOME':'home_water','VIEW_HOME_SKY':'home_sky'}[mode];p=json.loads((H.with_name('massing-v035')/'runtime-config.json').read_text());p['review_cameras_local_m']=views
    if name in ('home_water','home_sky'):
     p['world_transform']=dict(location_cm=[0,0,0],yaw_deg=0);p['review_cameras_local_m'][name]=dict(position=[60,-155,2.9],target=[-22.1343,-116.696, -39.3618 if name=='home_water' else 40])
    r.update(N.capture_view(p,out,name));r['selected']=s['selected']
   elif mode=='SCOPE_PROOF':verify();(out/'world-observed.json.gz').write_bytes(gzip.compress(json.dumps(observe()).encode(),mtime=0));r.update(result='SKY_SCOPE_PASS',actors=len(observe()['actors']),selected=s['selected'])
   elif mode=='SAVE':
    assert s['selected']=='RegionalSky01' and not s.get('saved');review=json.loads((H/'visual-review.json').read_text());assert review['decision']=='retain_working_revision';assert json.loads((Path('D:/SeaplaneVR-Authoring/new-island/art-native')/review['timing_run']/'metrics.json').read_text())['result']=='NATIVE_SKY_TIMINGS_VERIFIED';assert json.loads((Path('D:/SeaplaneVR-Authoring/new-island/art-native')/review['motion_run']/'result.json').read_text())['result']=='SKY_COMPOSITION1_MOTION_RESTORED';N.write(out/'save-material-proof.json',runpy.run_path(str(H/'material.py'))['verify'](N,H));mapfile=content/'SeaplaneVR/Maps/L_IslandJourney_V1.umap';backup=H/'JourneyBeforeSkyComposition.umap.rollback';assert not backup.exists();backup.write_bytes(mapfile.read_bytes());assert N.sha(backup)==proof['map_sha256'];assert level.save_current_level();N.clean_world();sky=json.loads((H/'material-prepared.json').read_text());saved=copy.deepcopy(proof);saved.pop('save_pid',None);saved.update(mode=mode,result='SKY_COMPOSITION_SAVED_REOPEN_REQUIRED',pid=os.getpid(),map=N.MAP,map_sha256=N.sha(mapfile),prior_map_sha256=proof['map_sha256'],sky_material=sky['material'],sky_parent=sky['parent'],sky_texture=sky['texture'],sky_signature=sky['signature'],material_bindings=1,all_other_observed_fields_exact=True,new_packages={p.relative_to(content).as_posix():N.sha(p) for p in (content/'SeaplaneVR/Islands/Island02/SkyComposition_V1Trial').glob('*.uasset')});assert len(saved['new_packages'])==3;s.update(saved=True,saved_map_sha=saved['map_sha256']);verify();N.write(H/'saved-candidate.json',saved);(H/'world-candidate.json.gz').write_bytes(gzip.compress(json.dumps(observe()).encode(),mtime=0));r.update(saved)
   elif mode=='CLOSE':
    assert s['selected']=='Original' or s.get('saved');N.clean_world();verify();ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);r['result']='SKY_COMPOSITION_CLOSED';N.write(out/'result.json',r);U.SystemLibrary.execute_console_command(ed.get_editor_world(),'QUIT_EDITOR');return json.dumps(r)
   else:raise ValueError(mode)
  N.write(out/'result.json',r);return json.dumps(r)
 except Exception:r['error']=traceback.format_exc();N.write(out/'result.json',r);raise
