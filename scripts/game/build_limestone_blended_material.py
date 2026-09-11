"""Native limestone material with blended horizontal patches and a shared bed height."""
import unreal as U
E=U.MaterialEditingLibrary

def inputs():
    return dict(Base=U.load_asset('/Game/SeaplaneVR/Environment/CliffMaterialFinish_V4/T_Limestone_Base'),
                Normal=U.load_asset('/Game/SeaplaneVR/Environment/CliffMaterialFinish_V4/T_Limestone_Normal'))

def inspect(p,S,F):
    textures=inputs();S.require(all(isinstance(t,U.Texture2D) for t in textures.values()),'Existing licensed surface maps')
    roof=U.load_asset('/Game/SeaplaneVR/Environment/CliffMaterialFinish_V3/M_CliffFront')
    S.require(roof and not roof.get_editor_property('tangent_space_normal'),'Existing world-space roof graph')
    return dict(textures={k:dict(path=t.get_path_name(),size=[t.blueprint_get_size_x(),t.blueprint_get_size_y()],srgb=bool(t.get_editor_property('srgb'))) for k,t in textures.items()},
                roof_parent=roof.get_path_name(),roof_textures=sorted(set(n.get_editor_property('texture').get_path_name() for n in E.get_material_expressions(roof) if isinstance(n,U.MaterialExpressionTextureObject) and n.get_editor_property('texture'))),
                method='Two texture-guided narrow blends per 2.52m horizontal patch share the same bed height; continuous sample derivatives. Original nonperiodic roof/ledge stone; no displaced geometry.')

def main(p,S,F):
    dest=p['destination'];S.require(not U.EditorAssetLibrary.list_assets(dest,True,False),'Fresh candidate destination')
    textures=inputs();G=F.module('_blend_limestone_graph','build_forest_floor_materials.py')
    mat=U.EditorAssetLibrary.duplicate_asset('/Game/SeaplaneVR/Environment/CliffMaterialFinish_V3/M_CliffFront',dest+'/M_CliffFront')
    S.require(mat,'Retain original nonperiodic roof stone graph');mat.set_editor_property('tangent_space_normal',False);g=G.Graph(mat)
    old_colour=E.get_material_property_input_node(mat,U.MaterialProperty.MP_BASE_COLOR)
    old_normal=E.get_material_property_input_node(mat,U.MaterialProperty.MP_NORMAL)
    pos=g.node('WorldPosition');gn=g.node('VertexNormalWS')
    weights=g.custom('Wall projection weights','float2 w=pow(abs(N.xy),8);return w/max(w.x+w.y,.0001);',dict(N=gn),2)
    projected={}
    for axis,coord in [('X','P.y*sign(N.x)'),('Y','-P.x*sign(N.y)')]:
        uv=g.custom('Shared bed height '+axis,'float u='+coord+'/400;return float2(u,-P.z/400+.025*sin(u*.37));',dict(P=pos,N=gn),2)
        blend=g.custom('Overlapping horizontal patches '+axis,'float f=frac(Q.x/.63);return f*f*(3-2*f);',dict(Q=uv),1)
        coords=[]
        for index in [0,1]:
            coords.append(g.custom('Stable patch phase '+axis+str(index),'float cell=floor(Q.x/.63)+'+str(index)+';float shift=frac(sin(cell*127.1+19.7)*43758.5453);return float2(Q.x+shift*7.31,Q.y);',dict(Q=uv),2))
        sampled={}
        for role in ['Base','Normal']:
            samples=[]
            for uvpart in coords:
                texture=g.node('TextureObject',texture=textures[role],sampler_type=U.MaterialSamplerType.SAMPLERTYPE_NORMAL if role=='Normal' else U.MaterialSamplerType.SAMPLERTYPE_COLOR)
                dx=g.custom('Continuous patch derivative X '+axis,'return ddx(UV);',dict(UV=uv),2)
                dy=g.custom('Continuous patch derivative Y '+axis,'return ddy(UV);',dict(UV=uv),2)
                code='return Texture2DSampleGrad(T,TSampler,UV,DX,DY).rgb;' if role=='Base' else 'float2 xy=Texture2DSampleGrad(T,TSampler,UV,DX,DY).rg*2-1;return float3(xy,sqrt(saturate(1-dot(xy,xy))));'
                samples.append(g.custom('Stable filtering across patch boundary '+axis,code,dict(T=texture,UV=uvpart,DX=dx,DY=dy),3))
            sampled[role]=samples
        blend=g.custom('Sharp texture-guided blend '+axis,'float detail=dot(B-A,float3(.2126,.7152,.0722));float edge=(Mix*2-1)+detail*.55+.10*sin(Q.y*9+sin(Q.x*7));return saturate(edge*7+.5);',dict(A=sampled['Base'][0],B=sampled['Base'][1],Mix=blend,Q=uv),1)
        for role in ['Base','Normal']:projected[(axis,role)]=g.lerp(*sampled[role],blend)
    raw=g.custom('Blend world-facing limestone','return A*W.x+B*W.y;',dict(A=projected['X','Base'],B=projected['Y','Base'],W=weights),3)
    colour=g.custom('Pale stone and broad weathering','float y=max(dot(C,float3(.2126,.7152,.0722)),.008);float m=.96+.035*sin(P.x/1300+sin(P.z/910))+.025*sin(P.y/770+P.z/1430);return pow(y,.65)*.82*float3(1.06,1.02,.93)*m;',dict(C=raw,P=pos),3)
    normal=g.custom('Restrained world-space limestone normal','float3 n=normalize(N);float3 d=float3(0,X.x*sign(N.x),-X.y)*W.x+float3(-Y.x*sign(N.y),0,-Y.y)*W.y;d-=n*dot(d,n);return normalize(n+d*.5);',dict(N=gn,W=weights,X=projected['X','Normal'],Y=projected['Y','Normal']),3)
    roofcolour=g.custom('Retain selected roof albedo','return C.rgb*.72;',dict(C=old_colour),3)
    roofnormal=old_normal
    if p.get('weathered_coverage'):
        mask=g.custom('Weathered stone and surviving stratified faces','''
struct FWeather {
 float h(float3 q){return frac(sin(dot(q,float3(127.1,311.7,74.7)))*43758.5453);}
 float n(float3 q){float3 c=floor(q),f=frac(q);f=f*f*(3-2*f);float v=0;for(int i=0;i<8;i++){float3 d=float3(i&1,(i>>1)&1,(i>>2)&1);float3 w=lerp(1-f,f,d);v+=h(c+d)*w.x*w.y*w.z;}return v;}
};FWeather field;float m=.7*field.n(P/480)+.3*field.n(P/1300+19.7);
return .18+.54*smoothstep(.22,.78,m);
''',dict(P=pos),1)
        colour=g.lerp(roofcolour,colour,mask)
        normal=g.lerp(roofnormal,normal,mask)
    slope=g.custom('Exposed roof transition','return smoothstep(.55,.85,abs(N.z));',dict(N=gn),1)
    outputs=dict(BASE_COLOR=g.lerp(colour,roofcolour,slope),NORMAL=g.lerp(normal,roofnormal,slope),ROUGHNESS=g.node('Constant',r=.86),SPECULAR=g.node('Constant',r=.25),AMBIENT_OCCLUSION=g.node('Constant',r=1))
    for key,n in outputs.items():g.out(n,key)
    reports=[]
    for name,litter in [('CliffFront',False),('PlateauLimestone',True)]:
        if litter:
            mat=U.EditorAssetLibrary.duplicate_asset(mat.get_path_name(),dest+'/M_'+name);S.require(mat,'Copy prepared cliff parent');g=G.Graph(mat)
            old={key:(E.get_material_property_input_node(mat,getattr(U.MaterialProperty,'MP_'+key)),E.get_material_property_input_node_output_name(mat,getattr(U.MaterialProperty,'MP_'+key))) for key in outputs}
            forest={role:U.load_asset('/Game/SeaplaneVR/Environment/ForestFloor_V1/T_ForestFloor_'+role) for role in ['Base','Normal','ARM']}
            layer=G.layers(g,dict(tile_cm=230),forest)
            for key,kind in [('BASE_COLOR','colour'),('NORMAL','normal'),('ROUGHNESS','rough'),('AMBIENT_OCCLUSION','ao')]:g.out(g.lerp(old[key][0],layer[kind],layer['mask'],old[key][1]),key)
        errors=E.recompile_material(mat);S.require(errors is not None and not list(errors),'Compile clean limestone graph: '+str(errors))
        S.require(U.EditorAssetLibrary.save_loaded_asset(mat,False),'Explicit parent save')
        mi=U.AssetToolsHelpers.get_asset_tools().create_asset('MI_'+name,dest,U.MaterialInstanceConstant,U.MaterialInstanceConstantFactoryNew());S.require(mi,'Create material instance');E.set_material_instance_parent(mi,mat);E.update_material_instance(mi);S.require(U.EditorAssetLibrary.save_loaded_asset(mi,False),'Explicit instance save')
        stats=E.get_statistics(mat)
        reports.append(dict(material=mi.get_path_name(),compile_errors=list(errors),statistics={k:int(stats.get_editor_property(k)) for k in ['num_pixel_shader_instructions','num_samplers']}))
    return reports
