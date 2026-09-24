"""Destination-only scanned limestone grain on existing pebble meshes."""
import json
def prepare(N,H,DEST,revision=1):
 U=N.U;E=U.MaterialEditingLibrary;W=N.module('new_island_water_native');cfg=json.loads((H/'recipe.json').read_text());textures={};facts={}
 root='/Game/SeaplaneVR/Environment/CliffMaterialFinish_V4'
 for role in ['Base','Normal']:
  t=U.load_asset(root+'/T_Limestone_'+role);assert isinstance(t,U.Texture2D)
  textures[role]=t;facts[role]=dict(path=t.get_path_name(),srgb=t.get_editor_property('srgb'),compression=str(t.get_editor_property('compression_settings')),size=[t.blueprint_get_size_x(),t.blueprint_get_size_y()])
 assert facts['Base']['srgb'] and not facts['Normal']['srgb']
 N.write(H/'texture-inspection.json',facts)
 if revision==2:cfg.update(stone_tile_cm=24,stone_normal_strength=.55,palette_warm=[.42,.37,.29],palette_chalk=[.50,.46,.395],palette_grey=[.27,.255,.225])
 if revision==3:cfg.update(stone_tile_cm=24,stone_normal_strength=.55,palette_warm=[.52,.36,.21],palette_chalk=[.64,.50,.34],palette_grey=[.30,.26,.20])
 name='M_BeachPebble'+str(revision).zfill(2);assert not U.EditorAssetLibrary.does_asset_exist(DEST+'/'+name)
 mat=U.AssetToolsHelpers.get_asset_tools().create_asset(name,DEST,U.Material,U.MaterialFactoryNew());assert mat
 mat.set_editor_property('used_with_instanced_static_meshes',True);mat.set_editor_property('tangent_space_normal',False)
 g=N.module('build_forest_floor_materials').Graph(mat);pos=g.node('WorldPosition');normal=g.node('VertexNormalWS');rand=g.node('PerInstanceRandom')
 weight=g.custom('Smooth stone projection weights','float3 w=pow(abs(N),4);return w/max(dot(w,1),.0001);',dict(N=normal),3)
 uv=[g.custom('Physical grain '+axis,code,dict(P=pos,N=normal),2) for axis,code in [('X',f'return float2(P.y*sign(N.x),-P.z)/{cfg["stone_tile_cm"]};'),('Y',f'return float2(-P.x*sign(N.y),-P.z)/{cfg["stone_tile_cm"]};'),('Z',f'return P.xy/{cfg["stone_tile_cm"]};')]]
 samples={}
 for role,t in textures.items():
  samples[role]=[]
  for v in uv:
   n=g.node('TextureSample',texture=t,sampler_type=U.MaterialSamplerType.SAMPLERTYPE_COLOR if role=='Base' else U.MaterialSamplerType.SAMPLERTYPE_NORMAL);g.link(v,n,'UVs');samples[role].append(n)
 base=g.custom('Blended limestone grain','return X.rgb*W.x+Y.rgb*W.y+Z.rgb*W.z;',dict(X=samples['Base'][0],Y=samples['Base'][1],Z=samples['Base'][2],W=weight),3)
 vec=lambda key:'float3('+','.join(str(x) for x in cfg[key])+')'
 modulation='clamp(.72+sqrt(max(lum,.001))*.60,.72,1.15)' if revision==1 else 'clamp(.48+lum*.82,.5,1.1)'
 colour=g.custom('Chalk cream and occasional weathered grey pebbles',f'float lum=dot(C,float3(.2126,.7152,.0722));float3 tone=R<.86?lerp({vec("palette_warm")},{vec("palette_chalk")},saturate(R/.86)):{vec("palette_grey")};return tone*{modulation};',dict(C=base,R=rand),3);g.out(colour,'BASE_COLOR')
 mapped=g.custom('Fine limestone surface normal',f'float3 gn=normalize(N);float3 d=float3(0,X.x*sign(N.x),-X.y)*W.x+float3(-Y.x*sign(N.y),0,-Y.y)*W.y+float3(Z.x,Z.y,0)*W.z;d-=gn*dot(d,gn);return normalize(gn+d*{cfg["stone_normal_strength"]});',dict(N=normal,W=weight,X=samples['Normal'][0],Y=samples['Normal'][1],Z=samples['Normal'][2]),3);g.out(mapped,'NORMAL')
 g.out(g.node('Constant',r=.86),'ROUGHNESS');g.out(g.node('Constant',r=.22),'SPECULAR')
 errors=E.recompile_material(mat);assert errors is not None and not list(errors),errors;assert U.EditorAssetLibrary.save_loaded_asset(mat,False)
 sig,graph=W.graph_proof(N,mat);stats=E.get_statistics(mat);proof=dict(result='BEACH_SCATTER1_MATERIAL_SAVED',material=mat.get_path_name(),signature=sig,graph=graph,textures=facts,statistics={k:int(stats.get_editor_property(k)) for k in ['num_vertex_shader_instructions','num_pixel_shader_instructions','num_samplers']},compile_errors=list(errors))
 proof.update(revision=revision,recipe=cfg);N.write(H/('material-proof'+str(revision)+'.json'),proof);return {k:v for k,v in proof.items() if k!='graph'}
