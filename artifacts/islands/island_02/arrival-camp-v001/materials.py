"""Destination-only wear materials; local coordinates stay attached during jetty motion."""
NOISE='''struct Noise {float h(float3 p){return frac(sin(dot(p,float3(127.1,311.7,74.7)))*43758.5453);} float n(float3 p){float3 i=floor(p),f=frac(p);f=f*f*(3-2*f);return lerp(lerp(lerp(h(i),h(i+float3(1,0,0)),f.x),lerp(h(i+float3(0,1,0)),h(i+float3(1,1,0)),f.x),f.y),lerp(lerp(h(i+float3(0,0,1)),h(i+float3(1,0,1)),f.x),lerp(h(i+float3(0,1,1)),h(i+1),f.x),f.y),f.z);}};Noise v;'''
def create(N,dest):
 U=N.U;E=U.MaterialEditingLibrary;A=U.AssetToolsHelpers.get_asset_tools();made={}
 def node(mat,cls,**props):
  n=E.create_material_expression(mat,cls)
  for k,value in props.items():n.set_editor_property(k,value)
  return n
 def custom(mat,code,inputs,kind=U.CustomMaterialOutputType.CMOT_FLOAT3):
  n=node(mat,U.MaterialExpressionCustom,code=code,output_type=kind);arr=[]
  for name,src in inputs.items():i=U.CustomInput();i.set_editor_property('input_name',name);arr.append(i)
  n.set_editor_property('inputs',arr)
  for name,src in inputs.items():assert E.connect_material_expressions(src,'',n,name)
  return n
 def local(mat):
  pos=node(mat,U.MaterialExpressionWorldPosition,world_position_shader_offset=U.WorldPositionIncludedOffsets.WPT_CAMERA_RELATIVE_NO_OFFSETS);p=node(mat,U.MaterialExpressionTransformPosition,transform_source_type=U.MaterialPositionTransformSource.TRANSFORMPOSSOURCE_TRANSLATED_WORLD,transform_type=U.MaterialPositionTransformSource.TRANSFORMPOSSOURCE_LOCAL);assert E.connect_material_expressions(pos,'',p,'');return p
 def finish(role,mat):
  errors=E.recompile_material(mat);assert errors is not None and not list(errors),(role,errors);assert U.EditorAssetLibrary.save_loaded_asset(mat,False);made[role]=mat
 # Reuse reviewed local projection/PBR maps; the original dock master is untouched.
 wood=U.EditorAssetLibrary.duplicate_asset('/Game/SeaplaneVR/Materials/DockWood_V1/M_DockWood_V1',dest+'/M_CoveArrival_wood');assert wood
 base=E.get_material_property_input_node(wood,U.MaterialProperty.MP_BASE_COLOR);assert base
 p=next(n for n in E.get_material_expressions(wood) if isinstance(n,U.MaterialExpressionTransformPosition));weather=custom(wood,NOISE+'''float plank=v.h(float3(floor((P.y+1300)/22.3),1,4));float salt=v.n(P/35);float edge=pow(abs(frac((P.y+1300)/22.3)*2-1),8);return Base*float3(.85,.68,.48)*(.77+.36*plank)+edge*float3(.026,.024,.019)+salt*.012;''',{'Base':base,'P':p});assert E.connect_material_property(weather,'',U.MaterialProperty.MP_BASE_COLOR);rough=node(wood,U.MaterialExpressionConstant,r=.86);assert E.connect_material_property(rough,'',U.MaterialProperty.MP_ROUGHNESS);finish('wood',wood)
 colours={'canvas':(.50,.40,.23),'canvas_seam':(.32,.245,.14),'floor':(.10,.075,.047),'rope':(.32,.26,.16),'pole':(.26,.16,.08),'steel':(.085,.091,.088),'bedroll':(.19,.22,.13),'leather':(.09,.044,.018),'blue_barrel':(.034,.10,.125),'pale_barrel':(.35,.33,.235),'rust':(.17,.068,.025),'rubber':(.018,.022,.019)}
 for role,rgb in colours.items():
  mat=A.create_asset('M_CoveArrival_'+role,dest,U.Material,U.MaterialFactoryNew());assert mat
  mat.set_editor_property('two_sided',role in ['canvas','canvas_seam','floor']);p=local(mat);col='float3('+','.join(str(x) for x in rgb)+')'
  if 'barrel' in role:
   code=NOISE+f'''float broad=v.n(P/12);float fine=v.n(P/1.8);float chips=smoothstep(.62,.74,broad*.82+fine*.30);float dirt=v.n(P*float3(.10,.10,.022));return lerp({col}*(.78+.4*broad),float3(.12,.043,.017)*(.65+.5*fine),chips)*(1-.20*dirt);'''
  elif role in ['canvas','canvas_seam','floor','bedroll']:
   code=NOISE+f'''float broad=v.n(P/24);float damp=1-smoothstep(-20,35,P.z);float footprint=max(length(ddx(P)),length(ddy(P)));float aa=1-smoothstep(.025,.12,footprint);float weave=sin(P.x*90)*sin((P.y+P.z)*90)*.018*aa;return {col}*(.90+.16*broad-damp*.15+weave);'''
  elif role=='rust':code=NOISE+f'return {col}*(.55+.7*v.n(P/2.5)+.2*v.n(P/.23));'
  elif role=='rope':code=NOISE+f'''float aa=1-smoothstep(.03,.2,max(length(ddx(P)),length(ddy(P))));return {col}*(.75+.30*v.n(P/5)+.06*aa*sin((P.x+P.y+P.z)*25));'''
  elif role=='rubber':code=NOISE+f'return {col}*(.8+.3*v.n(P/7));'
  else:code=NOISE+f'return {col}*(.85+.25*v.n(P/4));'
  colour=custom(mat,code,{'P':p});assert E.connect_material_property(colour,'',U.MaterialProperty.MP_BASE_COLOR)
  for prop,val in [(U.MaterialProperty.MP_ROUGHNESS,.91 if role in ['canvas','canvas_seam','rope','floor','bedroll'] else .79),(U.MaterialProperty.MP_METALLIC,.45 if role=='steel' else .12 if role=='rust' else 0.0),(U.MaterialProperty.MP_SPECULAR,.35)]:
   c=node(mat,U.MaterialExpressionConstant,r=val);assert E.connect_material_property(c,'',prop)
  finish(role,mat)
 return made

def refine(N,dest):
 U=N.U;E=U.MaterialEditingLibrary;changes={}
 for role in ['blue_barrel','pale_barrel']:
  mat=U.load_asset(dest+'/M_CoveArrival_'+role);node=E.get_material_property_input_node(mat,U.MaterialProperty.MP_BASE_COLOR);code=node.get_editor_property('code');assert 'smoothstep(.62,.74' in code;code=code.replace('smoothstep(.62,.74','smoothstep(.70,.83');node.set_editor_property('code',code);errors=E.recompile_material(mat);assert errors is not None and not list(errors);assert U.EditorAssetLibrary.save_loaded_asset(mat,False);changes[role]='Reduced chip coverage; original broad surface variation retained.'
 mat=U.load_asset(dest+'/M_CoveArrival_canvas');colour=E.get_material_property_input_node(mat,U.MaterialProperty.MP_BASE_COLOR);code=colour.get_editor_property('code').replace('float3(0.5,0.4,0.23)','float3(0.55,0.405,0.215)');colour.set_editor_property('code',code)
 uv=E.create_material_expression(mat,U.MaterialExpressionTextureCoordinate);normal=E.create_material_expression(mat,U.MaterialExpressionCustom);normal.set_editor_property('output_type',U.CustomMaterialOutputType.CMOT_FLOAT3);i=U.CustomInput();i.set_editor_property('input_name','UV');normal.set_editor_property('inputs',[i]);normal.set_editor_property('code',NOISE+'''float3 q=float3(UV.x*13,UV.y*19,1.7);float h=v.n(q);float2 grad=float2(v.n(q+float3(.02,0,0))-h,v.n(q+float3(0,.02,0))-h)/.02;float aa=1-smoothstep(.001,.003,max(length(ddx(UV)),length(ddy(UV))));float2 weave=float2(sin(UV.x*3900),sin(UV.y*4500))*.045*aa;return normalize(float3(-grad*.18+weave,1));''');assert E.connect_material_expressions(uv,'',normal,'UV') and E.connect_material_property(normal,'',U.MaterialProperty.MP_NORMAL);errors=E.recompile_material(mat);assert errors is not None and not list(errors);assert U.EditorAssetLibrary.save_loaded_asset(mat,False);changes['canvas']='Warmer unbleached canvas, soft irregular cloth normal and distance-filtered weave. No geometry or WPO changes.'
 return changes
