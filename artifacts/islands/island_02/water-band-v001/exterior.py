"""Offline front-coast reflection prototype; no runtime capture or shared rebuild."""
import json
def capture(N,s,mode,H,DEST,observe):
 U=N.U;A=U.get_editor_subsystem(U.EditorActorSubsystem);assert s['selected']=='Original'
 if mode=='CAP_PREP':
  assert not s.get('capture_actor');path=DEST+'/RT_Entrance01';assert not U.EditorAssetLibrary.does_asset_exist(path);rt=U.EditorAssetLibrary.duplicate_asset('/Game/SeaplaneVR/Islands/Island02/WaterBake_V1Trial/RT_LagoonBake01',path);assert rt.get_editor_property('size_x')==1024;assert U.EditorAssetLibrary.save_loaded_asset(rt,False);a=A.spawn_actor_from_class(U.SceneCaptureCube,U.Vector(231900,309200,100),U.Rotator(pitch=0,yaw=0,roll=0));a.set_actor_label('Island02_Entrance_OfflineCapture');c=a.get_component_by_class(U.SceneCaptureComponentCube)
  for k,v in dict(capture_every_frame=False,capture_on_movement=False,capture_rotation=False,max_view_distance_override=60000.0,lod_distance_factor=1.0).items():c.set_editor_property(k,v)
  c.hide_component(U.find_object(None,s['component']));c.set_editor_property('texture_target',rt);s.update(capture_actor=a.get_path_name(),capture_component=c.get_path_name(),rt=rt.get_path_name());s['capture_world']=observe()['actors'][s['capture_actor']];return dict(result='ENTRANCE_CAPTURE_PREPARED',position_cm=[231900,309200,100],target=s['rt'])
 if mode=='CAP_RUN':
  assert s.get('capture_actor') and not s.get('captured');U.find_object(None,s['capture_component']).capture_scene();s['captured']=True;return dict(result='ENTRANCE_CAPTURE_REQUESTED')
 assert mode in ('CAP_SAVE','CAP_RETRY_SAVE') and s.get('captured');path=DEST+'/T_Entrance01'
 if mode=='CAP_RETRY_SAVE':
  cube=U.find_object(None,path+'.T_Entrance01');assert cube and s.get('capture_actor')
 else:
  assert not U.EditorAssetLibrary.does_asset_exist(path);cube=U.RenderingLibrary.render_target_create_static_texture_cube_editor_only(U.load_asset(s['rt']),path,U.TextureCompressionSettings.TC_HDR_COMPRESSED,U.TextureMipGenSettings.TMGS_SIMPLE_AVERAGE)
 assert cube and not cube.get_editor_property('srgb');assert U.EditorAssetLibrary.save_loaded_asset(cube,False);assert A.destroy_actor(U.find_object(None,s['capture_actor']));s.pop('capture_actor');s.pop('capture_world');r=dict(result='ENTRANCE_CUBE_SAVED',cube=cube.get_path_name(),position_cm=[231900,309200,100],face_resolution=1024,target=s['rt'],capture_actor_removed=True);N.write(H/'exterior-capture.json',r);return r

def material(N,m,H,version=1):
 U=N.U;E=U.MaterialEditingLibrary
 old=lambda name:U.find_object(None,m.get_path_name()+':'+name)
 def custom(label,code,sources,kind):
  n=E.create_material_expression(m,U.MaterialExpressionCustom);n.set_editor_property('description',label);n.set_editor_property('code',code);n.set_editor_property('output_type',kind);pins=[]
  for k in sources:
   p=U.CustomInput();p.set_editor_property('input_name',k);pins.append(p)
  n.set_editor_property('inputs',pins)
  for k,(v,port) in sources.items():assert E.connect_material_expressions(v,port,n,k)
  return n
 mask_code='float2 d=P.xy-float2(234000,312000);float2 q=float2(.8*d.x-.6*d.y,.6*d.x+.8*d.y);float region=(1-smoothstep(11000,16500,abs(q.x)))*smoothstep(-18000,-10000,q.y)*(1-smoothstep(4000,9500,q.y));return region*(1-M)*(1-saturate(F))*smoothstep(0,12,D.x);'
 if version>=2:mask_code=mask_code.replace('smoothstep(4000,9500,q.y)','smoothstep(11000,14500,q.y)')
 mask_sources=dict(P=(old('MaterialExpressionWorldPosition_5'),'XYZ'),M=(old('MaterialExpressionCustom_25'),''),F=(old('MaterialExpressionCustom_6'),''),D=(old('MaterialExpressionCustom_19'),''))
 if version>=3:
  mask_sources.update(Eye=(old('MaterialExpressionCameraPositionWS_2'),''),N=(old('MaterialExpressionTransform_0'),''))
  direction_mask='float3 R=reflect(-normalize(Eye-P),normalize(N));\nfloat3 r=float3(.8*R.x-.6*R.y,.6*R.x+.8*R.y,R.z);\nfloat2 c=(q-float2(0,16116))/float2(12000,11500),v=r.xy/float2(12000,11500);\nfloat aa=dot(v,v),bb=dot(c,v),cc=dot(c,c)-1,disc=bb*bb-aa*cc;\nfloat t=(-bb-sqrt(max(disc,0)))/max(aa,1e-10);\nfloat height=P.z+r.z*max(t,0);\nfloat valid=disc>0&&t>0?1:0;\nregion*=valid*(1-smoothstep(3800,6000,height));\n'
  if version==4:
   direction_mask=direction_mask.replace('float t=(-bb-sqrt(max(disc,0)))/max(aa,1e-10);','float farT=(-bb+sqrt(max(disc,0)))/max(aa,1e-10);float t=max((-bb-sqrt(max(disc,0)))/max(aa,1e-10),0);').replace('disc>0&&t>0','disc>0&&farT>0')
  mask_code=mask_code.replace('return region',direction_mask+'return region')
 mask=custom('Entrance-only offline reflection coverage',mask_code,
 mask_sources,U.CustomMaterialOutputType.CMOT_FLOAT1)
 spec=custom('Preserve engine reflections outside entrance', 'return S*(1-M);',dict(S=(old('MaterialExpressionCustom_26'),''),M=(mask,'')),U.CustomMaterialOutputType.CMOT_FLOAT1)
 cube=E.create_material_expression(m,U.MaterialExpressionTextureObject);cube.set_editor_property('texture',U.load_asset(json.loads((H/'exterior-capture.json').read_text())['cube']));cube.set_editor_property('sampler_type',U.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
 code='''[branch] if(M<=0)return E;
float3 V=normalize(Eye-P),n=normalize(N),R=reflect(-V,n);
float3 d=P-float3(234000,312000,0);
float3 p=float3(.8*d.x-.6*d.y,.6*d.x+.8*d.y,d.z);
float3 r=float3(.8*R.x-.6*R.y,.6*R.x+.8*R.y,R.z);
float t=(2500-p.y)/max(r.y,.001);
float3 hit=p+r*max(t,0)-float3(0,-3500,100);
float3 projected=normalize(float3(.8*hit.x+.6*hit.y,-.6*hit.x+.8*hit.y,hit.z));
float3 direction=normalize(lerp(R,projected,smoothstep(.02,.12,r.y)*(1-smoothstep(2200,2600,p.y))));
float rough=clamp(Rough,0,1),NoV=saturate(dot(n,V));
float4 fit=rough*float4(-1,-.0275,-.572,.022)+float4(1,.0425,1.04,-.04);
float a004=min(fit.x*fit.x,exp2(-9.28*NoV))*fit.x+fit.y;
float2 AB=float2(-1.04,1.04)*a004+fit.zw;
float f0=S*.08;float brdf=max(f0*AB.x+saturate(50*f0)*AB.y,0);
return E+TextureCubeSampleLevel(Cube,CubeSampler,direction,rough*7).rgb*brdf*M;'''
 if version>=2:
  start=code.index('float t=');end=code.index('float rough=')
  code=code[:start]+'''float2 q=(p.xy-float2(0,16116))/float2(12000,11500);
float2 v=r.xy/float2(12000,11500);
float a=dot(v,v),b=dot(q,v),c=dot(q,q)-1,disc=b*b-a*c;
float nearT=(-b-sqrt(max(disc,0)))/max(a,1e-10);
float farT=(-b+sqrt(max(disc,0)))/max(a,1e-10);
float t=nearT>=0?nearT:farT;
float3 hit=p+r*max(t,0)-float3(0,-3500,100);
float3 projected=normalize(float3(.8*hit.x+.6*hit.y,-.6*hit.x+.8*hit.y,hit.z));
float valid=disc>0&&t>0?1:0;
float3 direction=normalize(lerp(R,projected,valid));
'''+code[end:]
 if version==4:code=code.replace('float t=nearT>=0?nearT:farT;','float t=max(nearT,0);').replace('disc>0&&t>0','disc>0&&farT>0')
 emission=custom('Exterior coast offline reflection with front-face parallax',code,dict(E=(old('MaterialExpressionCustom_27'),''),P=(old('MaterialExpressionWorldPosition_5'),'XYZ'),Eye=(old('MaterialExpressionCameraPositionWS_2'),''),N=(old('MaterialExpressionTransform_0'),''),M=(mask,''),Rough=(old('MaterialExpressionCustom_9'),''),S=(old('MaterialExpressionScalarParameter_8'),''),Cube=(cube,'')),U.CustomMaterialOutputType.CMOT_FLOAT3)
 assert E.connect_material_property(spec,'',U.MaterialProperty.MP_SPECULAR);assert E.connect_material_property(emission,'',U.MaterialProperty.MP_EMISSIVE_COLOR)
 return dict(mask=mask.get_name(),spec=spec.get_name(),cube=cube.get_name(),emission=emission.get_name())
