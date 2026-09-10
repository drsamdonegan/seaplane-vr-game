"""Unreal MCP: sedimentary colour and normal detail on the reviewed wall chart."""
import math
import unreal as U
E=U.MaterialEditingLibrary

def main(dest,S,F):
    source='/Game/SeaplaneVR/Environment/CliffMaterialFinish_V3/M_CliffFront'
    texture_root='/Game/SeaplaneVR/Environment/CliffMaterialFinish_V4'
    textures={r:U.load_asset(texture_root+'/T_Limestone_'+r) for r in ['Base','Normal']}
    S.require(all(isinstance(t,U.Texture2D) for t in textures.values()),'Inspect existing sedimentary textures')
    S.require(textures['Base'].get_editor_property('srgb') and not textures['Normal'].get_editor_property('srgb'),'Reviewed texture encodings')
    S.require(not U.EditorAssetLibrary.does_asset_exist(dest+'/M_Bedding'),'Fresh reversible material')
    mat=U.EditorAssetLibrary.duplicate_asset(source,dest+'/M_Bedding');S.require(mat,'Duplicate selected limestone graph')
    old_colour=E.get_material_property_input_node(mat,U.MaterialProperty.MP_BASE_COLOR)
    old_normal=E.get_material_property_input_node(mat,U.MaterialProperty.MP_NORMAL)
    S.require(old_colour and old_normal,'Retain selected material outside the patch')
    g=F.module('_bedding_graph','build_forest_floor_materials.py').Graph(mat)
    pos=g.node('WorldPosition');normal=g.node('VertexNormalWS')
    chart=g.custom('Compact lagoon sedimentary chart',
        'float2 q=float2(P.x/70,(-P.y-5700)/70-100);return float3(atan2(q.y,q.x)*100,P.z/100,length(q));',dict(P=pos),3)
    coord=g.custom('Eight by seven metre bedding scale','return float2(Q.x*.7/8,Q.y/7);',dict(Q=chart),2)
    mask=g.custom('Blend into untouched cliff seam',
        'return smoothstep(-8.72665,-5.72665,Q.x)*smoothstep(73.30383,70.30383,Q.x)*smoothstep(2,5,Q.y)*smoothstep(26,23,Q.y)*smoothstep(75,78,Q.z)*smoothstep(190,187,Q.z);',dict(Q=chart),1)
    # Literal offsets reproduce the source's double-precision random values;
    # GPU sin hashes would choose different tiles from the authored geometry.
    def h(x,y,k):
        v=math.sin(x*127.1+y*311.7+k*73.23)*43758.5453123
        return v-math.floor(v)
    table=','.join('float2(%.9f,%.9f)'%(h(x,y,1),h(x,y,2)) for y in range(-2,9) for x in range(-4,17))
    samples={r:[] for r in textures};weights=[]
    for ix,iy in [(0,0),(1,0),(0,1),(1,1)]:
        cell=g.custom('Source tile cell',f'return floor(UV)+float2({ix},{iy});',dict(UV=coord),2)
        offset=g.custom('Frozen source tile offsets',
            f'const float2 offsets[231]={{{table}}};int2 c=clamp(int2(Cell),int2(-4,-2),int2(16,8));return offsets[(c.y+2)*21+c.x+4];',dict(Cell=cell),2)
        uv=g.custom('Source-aligned cliff UV','float2 p=UV-Cell+Offset;return float2(p.x,1-p.y);',dict(UV=coord,Cell=cell,Offset=offset),2)
        w=g.custom('Source blend weight','float2 d=abs(UV-Cell);float w=max(0,1-d.x)*max(0,1-d.y);return w*w*(3-2*w);',dict(UV=coord,Cell=cell),1);weights.append(w)
        dx=g.custom('Continuous source derivative X','return ddx(UV)*float2(1,-1);',dict(UV=coord),2)
        dy=g.custom('Continuous source derivative Y','return ddy(UV)*float2(1,-1);',dict(UV=coord),2)
        for role,t in textures.items():
            texture=g.node('TextureObject',texture=t,sampler_type=U.MaterialSamplerType.SAMPLERTYPE_COLOR if role=='Base' else U.MaterialSamplerType.SAMPLERTYPE_NORMAL)
            code='return Texture2DSampleGrad(T,TSampler,UV,DX,DY).rgb;' if role=='Base' else 'float2 n=Texture2DSampleGrad(T,TSampler,UV,DX,DY).rg*2-1;return float3(n,sqrt(saturate(1-dot(n,n))));'
            samples[role].append(g.custom('Filtered sedimentary '+role,code,dict(T=texture,UV=uv,DX=dx,DY=dy),3))
    blended={}
    for role in textures:
        inputs=dict(zip(['A','B','C','D'],samples[role]));inputs.update(dict(zip(['Wa','Wb','Wc','Wd'],weights)))
        blended[role]=g.custom('Nonperiodic sedimentary '+role,'return (A*Wa+B*Wb+C*Wc+D*Wd)/max(Wa+Wb+Wc+Wd,.0001);',inputs,3)
    colour=g.custom('Pale limestone mineral colour','float lum=max(dot(C,float3(.2126,.7152,.0722)),.001);return saturate(pow(lum/.2,.65)*float3(.48,.455,.405));',dict(C=blended['Base']),3)
    mapped=g.custom('Bedding normals in the curved cliff chart',
        'float a=Q.x/100;float3 gn=normalize(N),tx=float3(-sin(a),-cos(a),0);tx=normalize(tx-gn*dot(tx,gn));float3 ty=float3(0,0,-1);ty=normalize(ty-gn*dot(ty,gn));return normalize(gn+(.5*T.x*tx+.5*T.y*ty));',dict(Q=chart,N=normal,T=blended['Normal']),3)
    g.out(g.lerp(old_colour,colour,mask),'BASE_COLOR')
    result_normal=g.custom('Normalize transition','return normalize(lerp(A,B,W));',dict(A=old_normal,B=mapped,W=mask),3);g.out(result_normal,'NORMAL')
    errors=E.recompile_material(mat);S.require(errors is not None and not list(errors),'Compile failed: '+str(errors))
    S.require(U.EditorAssetLibrary.save_loaded_asset(mat,False),'Save new material')
    mi=U.AssetToolsHelpers.get_asset_tools().create_asset('MI_Bedding',dest,U.MaterialInstanceConstant,U.MaterialInstanceConstantFactoryNew());S.require(mi,'Create instance')
    E.set_material_instance_parent(mi,mat);E.update_material_instance(mi);S.require(U.EditorAssetLibrary.save_loaded_asset(mi,False),'Save instance')
    return dict(material=mi.get_path_name(),compile_errors=list(errors),source_textures={r:t.get_path_name() for r,t in textures.items()},source_offset_count=231,physical_scale_m=[8,7],geometry_unchanged=True)
