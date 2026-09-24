"""Versioned foliage, beach and local lagoon optics, preserving accepted cliffs."""
from pathlib import Path
import json,copy,gzip,runpy
H=Path(__file__).parent;DEST='/Game/SeaplaneVR/Islands/Island02/LagoonBeauty_V1Trial';STUDY=DEST+'/L_Island02LagoonBeauty01'
REGION='float region=1-smoothstep(24000,32000,length(P.xy-float2(243669.6,324892.8)));'
def main(N,s,mode,out,prior):
 U=N.U;E=U.MaterialEditingLibrary;W=N.module('new_island_water_native');R=N.module('probe_production_water');V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit');observe=lambda:O.observe(U,V);content=N.ROOT/'unreal/SeaplaneVR/Content';inspection=json.loads((H/'inspection.json').read_text());light=runpy.run_path(str(H.with_name('lagoon-water-v001')/'caustic-study.py'))['light_state']
 def bindings():V.C.equal(light(U,s['sun_component']),s['sun_before'],'Accepted caustic sun preserved')
 def packages():return {p.relative_to(content).as_posix():N.sha(p) for p in (content/DEST[6:]).iterdir() if p.suffix in ('.uasset','.umap')}
 def params(mi):return {kind:{str(n):R.encode(getattr(E,'get_material_instance_'+kind+'_parameter_value')(mi,n)) for n in getattr(E,'get_'+kind+'_parameter_names')(mi)} for kind in ('scalar','vector','texture')}
 def add_custom(mat,code,inputs,output_type=None):
  n=E.create_material_expression(mat,U.MaterialExpressionCustom);n.set_editor_property('code',code);n.set_editor_property('output_type',output_type or U.CustomMaterialOutputType.CMOT_FLOAT3);entries=[]
  for name in inputs:
   e=U.CustomInput();e.set_editor_property('input_name',U.Name(name));entries.append(e)
  n.set_editor_property('inputs',entries)
  for name,(node,output) in inputs.items():assert E.connect_material_expressions(node,output,n,name)
  return n
 if mode=='PREPARE':
  assert not s['applied'] and not U.EditorAssetLibrary.list_assets(DEST,True,False);records={}
  for index,(path,row) in enumerate(inspection['materials'].items()):
   source=U.load_asset(row['parent']);source_mi=U.load_asset(path);assert W.graph_proof(N,source)[0]==row['signature'];role=row['role'];name=('Water' if role=='water' else 'Sand' if role=='sand' else 'Leaves%02d'%index);parent=U.EditorAssetLibrary.duplicate_asset(source.get_path_name(),DEST+'/M_'+name);assert parent;nodes={n.get_name():n for n in E.get_material_expressions(parent)};edited={};added=[];original=json.loads(json.dumps(row['graph']).replace(source.get_path_name(),parent.get_path_name()));extra_before=json.loads(json.dumps(row['extra_outputs']).replace(source.get_path_name(),parent.get_path_name()))
   def setprop(node,key,value):
    node.set_editor_property(key,value);edited.setdefault(node.get_path_name(),{})[key]=R.encode(node.get_editor_property(key))
   if role=='leaf':
    tint=next(n for n in nodes.values() if isinstance(n,U.MaterialExpressionConstant3Vector));c=tint.get_editor_property('constant')
    if 'SmallPlants' in path:colour=[c.r*.92,c.g*1.02,c.b*.91,1]
    elif 'CrownPrototype' in path:colour=[c.r*.92,c.g*1.06,c.b*.90,1]
    elif 'LeafClusters' in path:colour=[.205,.248,.205,1]
    else:colour=[.32,.43,.245,1]
    setprop(tint,'constant',U.LinearColor(*colour));rough=U.find_object(None,original['outputs']['MP_ROUGHNESS']['node']);spec=U.find_object(None,original['outputs']['MP_SPECULAR']['node']);setprop(rough,'r',.76);setprop(spec,'r',.20)
    subs=U.find_object(None,extra_before['MP_SUBSURFACE_COLOR']['node']);setprop(subs,'const_b',.46)
    base=U.find_object(None,original['outputs']['MP_BASE_COLOR']['node']);random=E.create_material_expression(parent,U.MaterialExpressionPerInstanceRandom);variation=add_custom(parent,'return C*lerp(float3(.88,.94,.88),float3(1.08,1.12,1.0),R);',dict(C=(base,original['outputs']['MP_BASE_COLOR']['output']),R=(random,'')));added=[random.get_path_name(),variation.get_path_name()];assert E.connect_material_property(variation,'',U.MaterialProperty.MP_BASE_COLOR);original['outputs']['MP_BASE_COLOR']=dict(node=variation.get_path_name(),output='')
   elif role=='sand':
    base=U.find_object(None,original['outputs']['MP_BASE_COLOR']['node']);pos=nodes['MaterialExpressionWorldPosition_0'];mask=nodes['MaterialExpressionCustom_9']
    code='struct Field {float h(float2 p){return frac(sin(dot(p,float2(127.1,311.7)))*43758.5453);}float n(float2 p){float2 i=floor(p),f=frac(p);f=f*f*(3-2*f);return lerp(lerp(h(i),h(i+float2(1,0)),f.x),lerp(h(i+float2(0,1)),h(i+1),f.x),f.y);}};Field field;float dry=smoothstep(0,35,P.z)*M;float variation=lerp(.90,1.06,field.n(P.xy/420));return C*lerp(1,variation,dry);'
    variation=add_custom(parent,code,dict(C=(base,original['outputs']['MP_BASE_COLOR']['output']),P=(pos,''),M=(mask,'')));added=[variation.get_path_name()];assert E.connect_material_property(variation,'',U.MaterialProperty.MP_BASE_COLOR);original['outputs']['MP_BASE_COLOR']=dict(node=variation.get_path_name(),output='')
   else:
    n=nodes['MaterialExpressionCustom_20'];code=n.get_editor_property('code');assert 'region*0.55' in code and 'D.y/4500' in code
    code=code.replace('region*0.55','region*0.85').replace('D.y/4500','D.y/6500').replace('float3(0.012,0.22,0.15)','float3(0.018,0.255,0.21)').replace('float3(0.003,0.19,0.17)','float3(0.004,0.225,0.215)').replace('float3(0.0015,0.022,0.06)','float3(0.002,0.035,0.085)');setprop(n,'code',code)
    n=nodes['MaterialExpressionCustom_21'];code=n.get_editor_property('code');assert 'D.y/4000' in code;setprop(n,'code',code.replace('D.y/4000','D.y/6000'))
    n=nodes['MaterialExpressionCustom_17'];code=n.get_editor_property('code');old='return normalize(float3(N.xy/max(N.z,.1)+direction*rolling*(1-saturate(F)),1));';assert old in code;setprop(n,'code',code.replace(old,REGION+'return normalize(float3((N.xy/max(N.z,.1)+direction*rolling*(1-saturate(F)))*lerp(1,.72,region),1));'))
    n=nodes['MaterialExpressionCustom_13'];code=n.get_editor_property('code');old='return float3(0.01,0.17,0.14)*0.55*depth*path*(1-saturate(F));';assert old in code
    entry=U.CustomInput();entry.set_editor_property('input_name',U.Name('P'));n.set_editor_property('inputs',list(n.get_editor_property('inputs'))+[entry]);pos=nodes['MaterialExpressionWorldPosition_5'];assert E.connect_material_expressions(pos,'',n,'P');setprop(n,'code',code.replace(old,REGION+'return lerp(float3(0.01,0.17,0.14)*0.55,float3(0.012,0.19,0.18)*1.1,region)*depth*path*(1-saturate(F));'))
    expected_node=next(x for x in original['nodes'] if x['node']==n.get_path_name());expected_node['input_pin_names'].append('P');expected_node['input_nodes_in_native_order'].append(pos.get_path_name());expected_node['input_source_outputs'].append(dict(node=pos.get_path_name(),output='XYZ',status='NATIVE_HELPER_RETURN'))
   for node in original['nodes']:
    node['properties'].update(edited.get(node['node'],{}))
   signature,g=W.graph_proof(N,parent);filtered=copy.deepcopy(g);filtered['nodes']=[n for n in filtered['nodes'] if n['node'] not in added];V.C.equal(filtered,original,'Only declared art graph changes')
   extra={prop:dict(node=R.encode(E.get_material_property_input_node(parent,getattr(U.MaterialProperty,prop))),output=E.get_material_property_input_node_output_name(parent,getattr(U.MaterialProperty,prop))) for prop in extra_before};V.C.equal(extra,extra_before,'Leaf masks and subsurface wiring preserved')
   errors=E.recompile_material(parent);assert errors is not None and not list(errors),str(errors);assert U.EditorAssetLibrary.save_loaded_asset(parent,False);instance=None;newparams=None;wanted={}
   if source_mi!=source:
    instance=U.EditorAssetLibrary.duplicate_asset(path,DEST+'/MI_'+name);assert instance;E.set_material_instance_parent(instance,parent)
    if role=='sand':
     wanted=dict(scalar=dict(SandBrightness=2.45,SandDesaturation=.48,CoastWetTop=46,CoastWetFade=66,CoastWetBrightness=.62,CoastWetRoughness=.42),vector=dict(SandTint=[1.16,1.065,.89,1]))
     for k,v in wanted['scalar'].items():E.set_material_instance_scalar_parameter_value(instance,k,v)
     for k,v in wanted['vector'].items():E.set_material_instance_vector_parameter_value(instance,k,U.LinearColor(*v))
    E.update_material_instance(instance);newparams=params(instance);expected=copy.deepcopy(row['parameters'])
    for kind,vals in wanted.items():
     for k,v in vals.items():expected[kind][k]=newparams[kind][k]
    V.C.equal(newparams,expected,'Only declared instance parameters changed');assert U.EditorAssetLibrary.save_loaded_asset(instance,False)
   assert W.graph_proof(N,source)[0]==row['signature'];records[path]=dict(role=role,source_parent=row['parent'],source_signature=row['signature'],parent=parent.get_path_name(),material=(instance or parent).get_path_name(),signature=signature,edited=edited,added_nodes=added,graph=g,extra_outputs=extra,parameters=newparams,requested_parameters=wanted,compile_errors=list(errors));N.write(H/'preparation-progress.json',dict(prepared=records))
  N.write(H/'material-proof.json',dict(materials=records));N.write(H/'native-packages.json',dict(packages=packages(),assigned=False));V.C.equal(observe(),s['before'],'Material preparation preserves world');bindings();return dict(result='LAGOON_BEAUTY1_MATERIALS_PREPARED',materials=len(records))
 proof=json.loads((H/'material-proof.json').read_text())
 for path,row in proof['materials'].items():
  assert W.graph_proof(N,U.load_asset(row['parent']))[0]==row['signature']
  if row['parameters'] is not None:V.C.equal(params(U.load_asset(row['material'])),row['parameters'],'Saved material instance parameters exact')
  assert W.graph_proof(N,U.load_asset(row['source_parent']))[0]==row['source_signature']
 bindings()
 if mode=='REFINE_DETAIL':
  assert s['applied'] and not (H/'material-proof-wide-gravel.json').exists()
  path,row=next((p,r) for p,r in proof['materials'].items() if r['role']=='sand');mat=U.load_asset(row['parent']);expected=copy.deepcopy(row['graph']);cfg=json.loads((H/'beach-detail-config.json').read_text());N.write(H/'material-proof-wide-gravel.json',proof)
  for nodepath,key in zip(row['beach_detail']['added_nodes'],['mask_code','colour_code','normal_code']):
   node=U.find_object(None,nodepath);assert node.get_editor_property('code')==row['beach_detail']['config'][key];node.set_editor_property('code',cfg[key]);next(n for n in expected['nodes'] if n['node']==nodepath)['properties']['code']=cfg[key]
  signature,g=W.graph_proof(N,mat);V.C.equal(g,expected,'Only gravel mask and colour tuning');errors=E.recompile_material(mat);assert errors is not None and not list(errors),str(errors);assert U.EditorAssetLibrary.save_loaded_asset(mat,False);row.update(signature=signature,graph=g);row['beach_detail'].update(config=cfg,compile_errors=list(errors));N.write(H/'material-proof.json',proof);N.write(H/'native-packages.json',dict(packages=packages(),assigned=True,map_saved=False));V.C.equal(observe(),s['after'],'Gravel refinement world exact');bindings();return dict(result='LAGOON_BEAUTY1_BEACH_DETAIL_REFINED',signature=signature,compile_errors=list(errors))
 if mode=='REVISE':
  assert s['applied'] and not (H/'material-proof-pre-beach-detail.json').exists()
  V.C.equal(observe(),s['after'],'Before beach detail world exact')
  path,row=next((p,r) for p,r in proof['materials'].items() if r['role']=='sand');mat=U.load_asset(row['parent']);nodes={n.get_name():n for n in E.get_material_expressions(mat)};expected=copy.deepcopy(row['graph']);cfg=json.loads((H/'beach-detail-config.json').read_text());added=[]
  N.write(H/'material-proof-pre-beach-detail.json',proof)
  code=cfg['mask_code'];mask=add_custom(mat,code,dict(P=(nodes['MaterialExpressionWorldPosition_0'],''),M=(nodes['MaterialExpressionCustom_9'],'')),U.CustomMaterialOutputType.CMOT_FLOAT1);added.append(mask.get_path_name())
  for prop,source,code in [('MP_BASE_COLOR','MaterialExpressionLinearInterpolate_15',cfg['colour_code']),('MP_NORMAL','MaterialExpressionTransform_1',cfg['normal_code'])]:
   old=expected['outputs'][prop];n=add_custom(mat,code,dict(A=(U.find_object(None,old['node']),old['output']),B=(nodes[source],''),M=(mask,'')));added.append(n.get_path_name());assert E.connect_material_property(n,'',getattr(U.MaterialProperty,prop));expected['outputs'][prop]=dict(node=n.get_path_name(),output='')
  signature,g=W.graph_proof(N,mat);filtered=copy.deepcopy(g);filtered['nodes']=[n for n in filtered['nodes'] if n['node'] not in added];V.C.equal(filtered,expected,'Only new dry beach detail graph nodes and outputs')
  errors=E.recompile_material(mat);assert errors is not None and not list(errors),str(errors);assert U.EditorAssetLibrary.save_loaded_asset(mat,False)
  row.update(signature=signature,graph=g,added_nodes=row['added_nodes']+added,beach_detail=dict(config=cfg,added_nodes=added,compile_errors=list(errors)))
  N.write(H/'material-proof.json',proof);N.write(H/'native-packages.json',dict(packages=packages(),assigned=True,map_saved=False));V.C.equal(observe(),s['after'],'Beach detail preserves all scene bindings and geometry');bindings()
  return dict(result='LAGOON_BEAUTY1_BEACH_DETAIL_REVISED',signature=signature,new_nodes=added,compile_errors=list(errors),added_texture_samples=0)
 if mode=='APPLY':
  assert not s['applied'];expected=copy.deepcopy(s['before']);groups={}
  for row in inspection['bindings']:groups.setdefault(row['component'],[]).append(row)
  for ck,rows in groups.items():
   c=U.find_object(None,ck);assert c;c.modify()
   for row in rows:
    assert c.get_material(row['slot']).get_path_name()==row['material'];new=proof['materials'][row['material']]['material'];c.set_material(row['slot'],U.load_asset(new));expected['actors'][row['actor']]['components'][ck]['materials'][row['slot']]=new
   expected['actors'][rows[0]['actor']]['components'][ck]['override_materials']=[R.encode(m) for m in c.get_editor_property('override_materials')]
  actual=observe();V.C.equal(actual,expected,'Only foliage sand and sea material bindings change');s.update(after=actual,applied=True);(H/'world-after.json.gz').write_bytes(gzip.compress(json.dumps(actual).encode()));bindings();return dict(result='LAGOON_BEAUTY1_MATERIALS_APPLIED',components=len(groups),bindings=len(inspection['bindings']))
 if mode=='SAVE':
  assert s['applied'];review=json.loads((H/'visual-review.json').read_text());assert review['decision']=='retain_working_revision' and review['signatures']=={p:r['signature'] for p,r in proof['materials'].items()};assert not U.EditorAssetLibrary.does_asset_exist(STUDY);V.C.equal(observe(),s['after'],'Reviewed beauty world');assert not U.EditorLoadingAndSavingUtils.get_dirty_content_packages()
  assert U.EditorLoadingAndSavingUtils.save_map(U.get_editor_subsystem(U.UnrealEditorSubsystem).get_editor_world(),STUDY);assert U.EditorLoadingAndSavingUtils.load_map(STUDY);actual=observe();normalize=lambda x:json.loads(json.dumps(x).replace(STUDY,prior['map']).replace('.L_Island02LagoonBeauty01:','.L_Island02LagoonShore01:'));V.C.equal(normalize(actual),s['after'],'Saved reopened beauty world exact');sun=s['sun_component'].replace(prior['map'],STUDY).replace('.L_Island02LagoonShore01:','.L_Island02LagoonBeauty01:');V.C.equal(light(U,sun),s['sun_before'],'Saved caustic sun exact');pkgs=packages();key=STUDY[6:]+'.umap';(H/'study-world.json.gz').write_bytes(gzip.compress(json.dumps(actual).encode()));N.write(H/'native-packages.json',dict(packages=pkgs,assigned=True));record=dict(result='LAGOON_BEAUTY1_WORKING_MAP_SAVED_REOPENED',map=STUDY,map_sha256=pkgs[key],source_sha256=prior['source_sha256'],prior_map=prior['map'],retained_packages=pkgs,all_saved_world_exact=True,production_promoted=False,whole_goal_accepted=False);N.write(H/'study-manifest.json',record);assert U.EditorLoadingAndSavingUtils.load_map(prior['map']);V.C.equal(observe(),s['before'],'Prior accepted cliffs map restored');s.update(after=s['before'],applied=False);bindings();return record
 if mode in ('REOPEN','RESTORE'):
  target=STUDY if mode=='REOPEN' else prior['map'];old=s['active_map'];name=old.rsplit('/',1)[1];newname=target.rsplit('/',1)[1]
  if mode=='REOPEN':
   assert not s['applied'];record=json.loads((H/'study-manifest.json').read_text())
   for k,d in record['retained_packages'].items():assert N.sha(content/k)==d,k
   expected=json.loads(gzip.decompress((H/'study-world.json.gz').read_bytes()))
  else:expected=s['before']
  assert U.EditorLoadingAndSavingUtils.load_map(target);actual=observe();V.C.equal(actual,expected,'Exact selected saved beauty world');s.update(active_map=target,after=actual,applied=mode=='REOPEN',sun_component=s['sun_component'].replace(old,target).replace('.'+name+':','.'+newname+':'));bindings();return dict(result='LAGOON_BEAUTY1_SAVED_REOPENED' if mode=='REOPEN' else 'LAGOON_BEAUTY1_BASELINE_RESTORED',map=target)
 raise ValueError(mode)
