"""Preserve water optics; replace destination specular IBL with a baked local scene."""
from pathlib import Path
H=Path(__file__).parent
def prepare(N,s,dest,out):
 U=N.U;E=U.MaterialEditingLibrary;W=N.module('new_island_water_native')
 assert not U.EditorAssetLibrary.does_asset_exist(dest+'/M_WaterBake01')
 mat=U.EditorAssetLibrary.duplicate_asset(s['parent'],dest+'/M_WaterBake01');assert mat
 def old(name):
  n=U.find_object(None,mat.get_path_name()+':'+name);assert n;return n
 def custom(label,code,sources,kind=U.CustomMaterialOutputType.CMOT_FLOAT3):
  n=E.create_material_expression(mat,U.MaterialExpressionCustom);n.set_editor_property('description',label);n.set_editor_property('code',code);n.set_editor_property('output_type',kind);pins=[]
  for k in sources:
   p=U.CustomInput();p.set_editor_property('input_name',U.Name(k));pins.append(p)
  n.set_editor_property('inputs',pins)
  for k,(v,port) in sources.items():assert E.connect_material_expressions(v,port,n,k)
  return n
 world=E.create_material_expression(mat,U.MaterialExpressionTransform);world.set_editor_property('transform_source_type',U.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_TANGENT);world.set_editor_property('transform_type',U.MaterialVectorCoordTransform.TRANSFORM_WORLD);assert E.connect_material_expressions(old('MaterialExpressionCustom_17'),'',world,'')
 mask=custom('Baked reflection limited to the destination lagoon',
 '''float2 d=P.xy-float2(243669.6,324892.8);float2 q=float2(.8*d.x-.6*d.y,.6*d.x+.8*d.y);float radius=length(q/float2(9500,10500));return (1-smoothstep(.7,1.15,radius))*(1-saturate(F))*smoothstep(0,12,D.x);''',
 dict(P=(old('MaterialExpressionWorldPosition_5'),'XYZ'),F=(old('MaterialExpressionCustom_6'),''),D=(old('MaterialExpressionCustom_19'),'')),U.CustomMaterialOutputType.CMOT_FLOAT1)
 spec=custom('Fade built-in specular only inside the baked lagoon', 'return S*(1-M);',dict(S=(old('MaterialExpressionScalarParameter_8'),''),M=(mask,'')),U.CustomMaterialOutputType.CMOT_FLOAT1)
 cube=E.create_material_expression(mat,U.MaterialExpressionTextureObject);cube.set_editor_property('texture',U.load_asset(s['cube']));cube.set_editor_property('sampler_type',U.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
 code='''[branch] if(M<=0) return E;
float3 V=normalize(Eye-P),n=normalize(N),R=reflect(-V,n);
float3 centre=float3(243669.6,324892.8,100);
float3 d=P-centre;
float3 localP=float3(.8*d.x-.6*d.y,.6*d.x+.8*d.y,d.z);
float3 localR=float3(.8*R.x-.6*R.y,.6*R.x+.8*R.y,R.z);
float3 radii=float3(7500,9500,8000);
float3 q=localP/radii,v=localR/radii;
float a=dot(v,v),b=dot(q,v),c=dot(q,q)-1;
float t=(-b+sqrt(max(b*b-a*c,0)))/max(a,1e-10);
float3 hit=localP+localR*max(t,0);
float3 direction=normalize(float3(.8*hit.x+.6*hit.y,-.6*hit.x+.8*hit.y,hit.z));
direction=normalize(lerp(R,direction,1-smoothstep(.95,1.25,length(q.xy))));
float rough=clamp(Rough,0,1),NoV=saturate(dot(n,V));
float4 fit=rough*float4(-1,-.0275,-.572,.022)+float4(1,.0425,1.04,-.04);
float a004=min(fit.x*fit.x,exp2(-9.28*NoV))*fit.x+fit.y;
float2 AB=float2(-1.04,1.04)*a004+fit.zw;
float f0=S*.08;
float brdf=max(f0*AB.x+saturate(50*f0)*AB.y,0);
float3 reflected=TextureCubeSampleLevel(Cube,CubeSampler,direction,rough*7).rgb;
return E+reflected*brdf*M;'''
 emission=custom('Offline lit lagoon reflection with local parallax and engine BRDF fit',code,dict(E=(old('MaterialExpressionCustom_24'),''),P=(old('MaterialExpressionWorldPosition_5'),'XYZ'),Eye=(old('MaterialExpressionCameraPositionWS_2'),''),N=(world,''),M=(mask,''),Rough=(old('MaterialExpressionCustom_9'),''),S=(old('MaterialExpressionScalarParameter_8'),''),Cube=(cube,'')))
 assert E.connect_material_property(spec,'',U.MaterialProperty.MP_SPECULAR);assert E.connect_material_property(emission,'',U.MaterialProperty.MP_EMISSIVE_COLOR)
 errors=list(E.recompile_material(mat));assert not errors,errors;assert U.EditorAssetLibrary.save_loaded_asset(mat,False)
 mi=U.EditorAssetLibrary.duplicate_asset(s['material'],dest+'/MI_WaterBake01');assert mi;E.set_material_instance_parent(mi,mat);E.update_material_instance(mi);assert U.EditorAssetLibrary.save_loaded_asset(mi,False);s['candidate']=mi.get_path_name();signature,graph=W.graph_proof(N,mat);N.write(out/'candidate-graph.json',dict(signature=signature,graph=graph));s['shader']=dict(mask=mask.get_name(),spec=spec.get_name(),emission=emission.get_name(),world=world.get_name(),cube=cube.get_name());N.write(H/'shader-nodes.json',s['shader']);return dict(result='WATER_BAKE1_MATERIAL_PREPARED_UNASSIGNED',material=s['candidate'],compile_errors=errors,signature=signature)
