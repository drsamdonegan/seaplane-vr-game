"""Current baked reflection diagnosis and footprint-aware filtering, serial MCP only."""
from pathlib import Path
import json,gzip,os,copy,traceback,runpy
H=Path(__file__).parent;P=H.with_name('reef-shelf-v001');KEY='_island02_water_filter1';DEST='/Game/SeaplaneVR/Islands/Island02/WaterFilter_V1Trial'

def main(N,mode,run_id):
 U=N.U;E=U.MaterialEditingLibrary;W=N.module('new_island_water_native');R=N.module('probe_production_water');V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit')
 ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);observe=lambda:O.observe(U,V);saved=json.loads((P/'saved-manifest.json').read_text());content=N.ROOT/'unreal/SeaplaneVR/Content';s=getattr(U,KEY,None)
 if mode in ('PERF_STATUS','MOTION_STATUS','MOTION_CANCEL'):
  assert s and s.get('motion',{}).get('run_id')==run_id
  if mode.endswith('CANCEL') and s['motion']['active']:s['motion']['finish']('Explicit cancellation')
  return json.dumps(s['motion']['record'])
 assert not s or not s.get('motion',{}).get('active')
 out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False);(out/'executed-helper.py').write_bytes(Path(__file__).read_bytes());r=dict(result='FAIL',mode=mode,pid=os.getpid(),whole_goal_accepted=False)
 def verify():
  assert s and s['pid']==os.getpid();N.clean_world(False);V.C.equal(observe(),s['after'],'Only declared water preview material changes');assert N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1.umap')==s.get('saved_map_sha',saved['map_sha256']);assert N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1_BuiltData.uasset')==saved['built_data_sha256'];sig,g=W.graph_proof(N,U.load_asset(s['parent']));assert sig==s['signature']
 try:
  if mode=='LOAD_SAVED':
   assert not s;N.clean_world();proof=json.loads((H/'saved-candidate.json').read_text());inspection=json.loads((H/'inspection.json').read_text());before=json.loads(gzip.decompress((H/'world-before.json.gz').read_bytes()));world=observe();V.C.equal(world,json.loads(gzip.decompress((H/'world-candidate.json.gz').read_bytes())),'Fresh saved CrestWaves world');s=dict(pid=os.getpid(),before=before,after=world,camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view(),component=W.recipe()['component'],material=inspection['material'],parent=inspection['parent'],signature=inspection['signature'],graph=inspection['graph'],candidates={'CrestWaves':DEST+'/MI_CrestWaves.MI_CrestWaves'},selected='CrestWaves',saved=True,saved_map_sha=proof['map_sha256']);setattr(U,KEY,s);verify();r.update(runpy.run_path(str(H/'scope-proof.py'))['verify'](N,s,H))
   for path,digest in proof['new_packages'].items():assert N.sha(content/path)==digest,path
   r.update(proof,result='WATER_FILTER_FRESH_EDITOR_VERIFIED',pid=os.getpid(),save_pid=proof['pid']);N.write(H/'saved-manifest.json',r)
  elif mode=='INSPECT':
   assert not s;N.clean_world();world=observe();V.C.equal(world,json.loads(gzip.decompress((P/'world-candidate.json.gz').read_bytes())),'Current ReefShelf world');water=U.find_object(None,W.recipe()['component']);mi=water.get_material(0);mat=mi.get_editor_property('parent');sig,g=W.graph_proof(N,mat);s=dict(pid=os.getpid(),before=world,after=world,camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view(),component=water.get_path_name(),material=mi.get_path_name(),parent=mat.get_path_name(),signature=sig,graph=g,candidates={});setattr(U,KEY,s);extra={}
   for n in E.get_material_expressions(mat):
    if isinstance(n,U.MaterialExpressionTransform):extra[n.get_name()]={k:R.encode(n.get_editor_property(k)) for k in ['transform_source_type','transform_type']}
    if isinstance(n,U.MaterialExpressionTextureObject):
     t=n.get_editor_property('texture');extra[n.get_name()]=dict(texture=t.get_path_name(),properties={k:R.encode(t.get_editor_property(k)) for k in ['mip_gen_settings','srgb','compression_settings','lod_bias','filter']})
   N.write(H/'inspection.json',dict(material=s['material'],parent=s['parent'],signature=sig,graph=g,extra=extra,pid=os.getpid(),actors=len(world['actors'])));(H/'world-before.json.gz').write_bytes(gzip.compress(json.dumps(world).encode(),mtime=0));verify();r.update(result='WATER_FILTER_CURRENT_STATE_INSPECTED',material=s['material'],extra=extra)
  else:
   verify()
   if mode=='PERF_ABAB':
    s['clip']=U.SystemLibrary.get_console_variable_int_value('r.AllowGlobalClipPlane')
    def select(wanted):
     name=('CrestWaves' if wanted else 'Original') if isinstance(wanted,bool) else wanted;path=s['material'] if name=='Original' else s['candidates'][name];c=U.find_object(None,s['component']);c.set_material(0,U.load_asset(path));expected=copy.deepcopy(s['before']);row=expected['actors'][c.get_owner().get_path_name()]['components'][s['component']];row['materials']=row['override_materials']=[path];s.update(after=expected,selected=name)
    return runpy.run_path(str(H/'perf.py'))['start'](N,s,out,run_id,observe,select,True)
   elif mode=='SCOPE_PROOF':r.update(runpy.run_path(str(H/'scope-proof.py'))['verify'](N,s,H))
   elif mode=='SAVE':
    assert s['selected']=='CrestWaves' and not s.get('saved');assert json.loads((H/'visual-review.json').read_text())['decision']=='retain_working_revision';r.update(runpy.run_path(str(H/'scope-proof.py'))['verify'](N,s,H));mapfile=content/'SeaplaneVR/Maps/L_IslandJourney_V1.umap';backup=H/'JourneyBeforeCrestWaves.umap.rollback';assert not backup.exists();backup.write_bytes(mapfile.read_bytes());assert N.sha(backup)==saved['map_sha256'];assert level.save_current_level();N.clean_world();proof=dict(result='WATER_FILTER_SAVED_REOPEN_REQUIRED',pid=os.getpid(),map=N.MAP,map_sha256=N.sha(mapfile),prior_map_sha256=saved['map_sha256'],built_data_sha256=saved['built_data_sha256'],source_sha256=saved['source_sha256'],source_file=saved['source_file'],tree_source_sha256=saved['tree_source_sha256'],actors=593,plants=1162,pebbles=1855,reef_stones=124,new_packages={p.relative_to(content).as_posix():N.sha(p) for p in (content/'SeaplaneVR/Islands/Island02/WaterFilter_V1Trial').glob('*.uasset')});s.update(saved=True,saved_map_sha=proof['map_sha256']);verify();N.write(H/'saved-candidate.json',proof);(H/'world-candidate.json.gz').write_bytes(gzip.compress(json.dumps(observe()).encode(),mtime=0));r.update(proof)
   elif mode=='MOTION_START':return runpy.run_path(str(H/'motion.py'))['start'](N,s,out,run_id,observe)
   elif mode=='CLEAN_PARTIAL':
    path=DEST+'/M_ColumnNormals';assert path not in str(s['candidates']);assert U.EditorAssetLibrary.delete_asset(path);r.update(result='UNASSIGNED_FAILED_PARTIAL_REMOVED');verify()
   elif mode=='VIEW_HOME':r.update(W.home_view(N,out))
   elif mode.startswith('VIEW_'):
    p=json.loads((H.with_name('massing-v035')/'runtime-config.json').read_text());views=dict(water_detail=dict(position=[5,180,1.5],target=[0,60,4]),bowl_waterline=dict(position=[0,145,1.4],target=[0,238,20]),shelf_detail=dict(position=[30,208,3.2],target=[37,217,-1]));p['review_cameras_local_m']=views;name={'VIEW_WATER':'water_detail','VIEW_BOWL':'bowl_waterline','VIEW_SHELF':'shelf_detail'}[mode];r.update(N.capture_view(p,out,name));r['view']=views[name];r['selected']=s.get('selected','Original')
   elif mode.startswith('PREPARE_'):
    name=mode.removeprefix('PREPARE_');assert name in ('Reflection','NoManual','Filtered','ColumnNormals02','ColumnOptics','StableOptics','StableNoManual','WaterContrast','WaveDetail','CrestWaves');assert not U.EditorAssetLibrary.does_asset_exist(DEST+'/M_'+name);mat=U.EditorAssetLibrary.duplicate_asset(s['parent'],DEST+'/M_'+name);node=U.find_object(None,mat.get_path_name()+':MaterialExpressionCustom_27');original=node.get_editor_property('code')
    if name=='NoManual':code='return E;'
    elif name=='Reflection':
     mat.set_editor_property('shading_model',U.MaterialShadingModel.MSM_UNLIT);one=E.create_material_expression(mat,U.MaterialExpressionConstant);one.set_editor_property('r',1);zero=E.create_material_expression(mat,U.MaterialExpressionConstant);zero.set_editor_property('r',0);assert E.connect_material_property(one,'',U.MaterialProperty.MP_OPACITY);assert E.connect_material_property(zero,'',U.MaterialProperty.MP_BASE_COLOR);U.find_object(None,mat.get_path_name()+':MaterialExpressionCustom_10').set_editor_property('code','return 1.0;');code=original.replace('if(M<=0) return E;','if(M<=0) return float3(0,0,0);').replace('return E+reflected*brdf*M;','return reflected*brdf*M;')
    elif name=='ColumnNormals02':
     depth=E.create_material_expression(mat,U.MaterialExpressionCustom);depth.set_editor_property('description','Destination bathymetry for physical ripple and shore fields; independent of background cliff depth');depth.set_editor_property('output_type',U.CustomMaterialOutputType.CMOT_FLOAT2);entries=[]
     for k in ('B','Old','UV'):
      entry=U.CustomInput();entry.set_editor_property('input_name',U.Name(k));entries.append(entry)
     depth.set_editor_property('inputs',entries);depth.set_editor_property('code','float depth=max(B.r*B.r*5000,0);float edge=min(min(UV.x,UV.y),min(1-UV.x,1-UV.y));return lerp(Old,float2(depth,Old.y),smoothstep(0,.02,edge));')
     for source,output,pin in [('MaterialExpressionTextureSample_1','RGB','B'),('MaterialExpressionCustom_3','','Old'),('MaterialExpressionCustom_18','','UV')]:assert E.connect_material_expressions(U.find_object(None,mat.get_path_name()+':'+source),output,depth,pin)
     for index in (6,10,14,17):assert E.connect_material_expressions(depth,'',U.find_object(None,mat.get_path_name()+':MaterialExpressionCustom_'+str(index)),'D')
     code=original
    elif name in ('StableOptics','StableNoManual'):
     node=U.find_object(None,mat.get_path_name()+':MaterialExpressionCustom_19');original=node.get_editor_property('code');assert 'float2(min(Old.x,depth),Old.y)' in original;code=original.replace('float2(min(Old.x,depth),Old.y)','float2(depth,min(Old.y,depth/cosine))')
     if name=='StableNoManual':U.find_object(None,mat.get_path_name()+':MaterialExpressionCustom_27').set_editor_property('code','return E;')
     for index,pin in ((22,'Raw'),(24,'D')):assert E.connect_material_expressions(node,'',U.find_object(None,mat.get_path_name()+':MaterialExpressionCustom_'+str(index)),pin)
    elif name=='CrestWaves':
     node=U.find_object(None,mat.get_path_name()+':MaterialExpressionCustom_14');original=node.get_editor_property('code');start=original.index(' float2 q0=');end=original.index(' localN=',start);code=original[:start]+''' float2 g=float2(0,0);
 g+=waves.gradient(q,T,float2(.8,-.6),190,.075,38,1.3);
 g+=waves.gradient(q,T,float2(.342,.9397),137,.060,32,4.7);
 g+=waves.gradient(q,T,float2(.9397,.342),91,.055,26,2.1);
 g+=waves.gradient(q,T,float2(-.7071,.7071),64,.045,22,5.8);
 g+=waves.gradient(q,T,float2(.2588,.9659),43,.035,18,3.4);
 g+=waves.gradient(q,T,float2(.7071,-.7071),29,.025,15,7.2);
'''+original[end:]
    elif name=='WaveDetail':
     node=U.find_object(None,mat.get_path_name()+':MaterialExpressionCustom_14');original=node.get_editor_property('code');old='float2 g=g0*(.11*a0)+g1*(.10*a1)+g2*(.055*a2)+g3*(.025*a3);';assert old in original;code=original.replace(old,'''float2 g=g0*(.055*a0)+g1*(.065*a1)+g2*(.045*a2)+g3*(.025*a3);
 // Low-amplitude crossing wind wave packets retain directional crests among the fine ripples.
 g+=waves.gradient(q,T,float2(.8,-.6),190,.055,28,1.3);
 g+=waves.gradient(q,T,float2(.342,.9397),137,.035,23,4.7);''')
    elif name=='WaterContrast':
     node=U.find_object(None,mat.get_path_name()+':MaterialExpressionCustom_24');original=node.get_editor_property('code');assert 'C*.85*volume' in original;code=original.replace('C*.85*volume','C*.40*volume')
    elif name=='ColumnOptics':
     node=U.find_object(None,mat.get_path_name()+':MaterialExpressionCustom_19');original=node.get_editor_property('code');assert 'float2(min(Old.x,depth),Old.y)' in original;code=original.replace('float2(min(Old.x,depth),Old.y)','float2(min(Old.x,depth),min(Old.y,depth/cosine))')
    else:
     old='float3 reflected=TextureCubeSampleLevel(Cube,CubeSampler,direction,rough*7).rgb;';assert old in original
     code=original.replace(old,'''// Box-mip approximation for this simple-average offline cube, not engine GGX mips.
float angularWidth=max(rough*rough,1.0/1024.0);
float roughMip=log2(angularWidth*1024.0);
float3 dx=ddx(direction),dy=ddy(direction);
float pixelMip=.5*log2(max(max(dot(dx,dx),dot(dy,dy))*262144.0,1.0));
float mip=clamp(max(roughMip,pixelMip),0,10);
float3 reflected=TextureCubeSampleLevel(Cube,CubeSampler,direction,mip).rgb;''')
    node.set_editor_property('code',code);errors=list(E.recompile_material(mat));assert not errors,errors;assert U.EditorAssetLibrary.save_loaded_asset(mat,False);mi=U.EditorAssetLibrary.duplicate_asset(s['material'],DEST+'/MI_'+name);E.set_material_instance_parent(mi,mat);E.update_material_instance(mi);assert U.EditorAssetLibrary.save_loaded_asset(mi,False);sig,g=W.graph_proof(N,mat);s['candidates'][name]=mi.get_path_name();N.write(H/(name+'-prepared.json'),dict(material=mi.get_path_name(),parent=mat.get_path_name(),signature=sig,graph=g,original_code=original,candidate_code=code,compile_errors=errors));verify();r.update(result='WATER_FILTER_CANDIDATE_PREPARED_UNASSIGNED',name=name,material=mi.get_path_name())
   elif mode.startswith('SELECT_'):
    name=mode.removeprefix('SELECT_');path=s['material'] if name=='Original' else s['candidates'][name];c=U.find_object(None,s['component']);c.get_owner().modify();c.modify();c.set_material(0,U.load_asset(path));expected=copy.deepcopy(s['before']);row=expected['actors'][c.get_owner().get_path_name()]['components'][s['component']];row['materials']=row['override_materials']=[path];s.update(after=expected,selected=name);verify();r.update(result='WATER_FILTER_PREVIEW_SELECTED',name=name)
   elif mode=='CLOSE':
    if s.get('saved'):N.clean_world()
    else:V.C.equal(observe(),s['before'],'Original world restored before discard')
    ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);r.update(result='WATER_FILTER_RESTORED_CLOSED');N.write(out/'result.json',r);U.SystemLibrary.execute_console_command(ed.get_editor_world(),'QUIT_EDITOR');return json.dumps(r)
   else:raise ValueError(mode)
  N.write(out/'result.json',r);return json.dumps(r)
 except Exception:r['error']=traceback.format_exc();N.write(out/'result.json',r);raise
