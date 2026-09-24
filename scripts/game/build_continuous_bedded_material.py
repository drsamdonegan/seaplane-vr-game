"""Unreal MCP: coherent bedding coordinates, without blending unrelated bed rows."""
from pathlib import Path
import unreal as U
E=U.MaterialEditingLibrary

def main(dest,S,F,revision=1):
    suffix='' if revision==1 else str(revision)
    matname='M_Bedded'+suffix;miname='MI_Bedded'+suffix
    textures={role:U.load_asset('/Game/SeaplaneVR/Environment/CliffMaterialFinish_V4/T_Limestone_'+role) for role in ['Base','Normal']}
    S.require(all(isinstance(t,U.Texture2D) for t in textures.values()),'Existing inspected cliff_side maps')
    S.require(not U.EditorAssetLibrary.does_asset_exist(dest+'/'+matname),'Fresh bedding material')
    mat=U.AssetToolsHelpers.get_asset_tools().create_asset(matname,dest,U.Material,U.MaterialFactoryNew());mat.set_editor_property('tangent_space_normal',False)
    if revision>=2:
        S.require(U.EditorAssetLibrary.delete_asset(dest+'/'+matname),'Replace empty graph with selected limestone parent')
        mat=U.EditorAssetLibrary.duplicate_asset('/Game/SeaplaneVR/Environment/CliffMaterialFinish_V3/M_CliffFront',dest+'/'+matname)
        old_color=E.get_material_property_input_node(mat,U.MaterialProperty.MP_BASE_COLOR)
        old_normal=E.get_material_property_input_node(mat,U.MaterialProperty.MP_NORMAL)
    g=F.module('_continuous_bedded_graph','build_forest_floor_materials.py').Graph(mat)
    pos=g.node('WorldPosition');gn=g.node('VertexNormalWS')
    # About 100 m radius in the compact scene. This scale is explicitly nominal;
    # it is a texture chart only and does not drive the arc-length mesh fitting.
    chart=g.custom('Continuous coastal bedding chart','float2 q=float2(P.x,-P.y-12700)/100;float a=atan2(q.y,q.x);return float3(a*100,P.z/100,a);',dict(P=pos),3)
    uv=g.custom('Continuous four metre bedding','float u=Q.x/4+.18*sin(Q.y*.17)+.05*sin(Q.x*.43);float v=-Q.y/4+.03*sin(Q.x*.3)+.015*sin(Q.x*.97);return float2(u,v);',dict(Q=chart),2)
    base=g.node('TextureSample',texture=textures['Base'],sampler_type=U.MaterialSamplerType.SAMPLERTYPE_COLOR);g.link(uv,base,'UVs')
    normal=g.node('TextureSample',texture=textures['Normal'],sampler_type=U.MaterialSamplerType.SAMPLERTYPE_NORMAL);g.link(uv,normal,'UVs')
    colour=g.custom('Pale stone preserves sedimentary variation',('float y=max(dot(C.rgb,float3(.2126,.7152,.0722)),.008);return min(pow(y,.6)*1.7,.78)*float3(1.03,1,.94);' if revision==1 else 'float y=max(dot(C.rgb,float3(.2126,.7152,.0722)),.008);return min(pow(y,.6)*1.35,.62)*float3(1.06,1.02,.93);'),dict(C=base),3)
    mapped=g.custom('Bedding normal follows the continuous wall','float3 n=normalize(N);float3 t=float3(-sin(Q.z),-cos(Q.z),0);float3 d=t*T.x+float3(0,0,-T.y);d-=n*dot(d,n);return normalize(n+d*.7);',dict(N=gn,Q=chart,T=normal),3)
    if revision>=3:
        weight=g.custom('Wall-facing projection weight','float2 w=pow(abs(N.xy),8);return w/max(w.x+w.y,.0001);',dict(N=gn),2)
        coords=[]
        for axis,code in [('X','return float2(P.y*sign(N.x),-P.z)/400;'),('Y','return float2(-P.x*sign(N.y),-P.z)/400;')]:
            coords.append(g.custom('Four metre vertical '+axis,code,dict(P=pos,N=gn),2))
        samples={}
        for role in ['Base','Normal']:
            samples[role]=[]
            for coord in coords:
                sample=g.node('TextureSample',texture=textures[role],sampler_type=U.MaterialSamplerType.SAMPLERTYPE_COLOR if role=='Base' else U.MaterialSamplerType.SAMPLERTYPE_NORMAL)
                g.link(coord,sample,'UVs');samples[role].append(sample)
        raw=g.custom('Coherent bedding across wall orientations','return A.rgb*W.x+B.rgb*W.y;',dict(A=samples['Base'][0],B=samples['Base'][1],W=weight),3)
        colour=g.custom('Warm pale bedded limestone',('float y=max(dot(C.rgb,float3(.2126,.7152,.0722)),.008);return pow(y,.65)*.82*float3(1.06,1.02,.93);' if revision>=4 else 'float y=max(dot(C.rgb,float3(.2126,.7152,.0722)),.008);return min(pow(y,.6)*1.25,.6)*float3(1.06,1.02,.93);'),dict(C=raw),3)
        mapped=g.custom('Wall-normal bedding projection','float3 n=normalize(N);float3 d=float3(0,X.x*sign(N.x),-X.y)*W.x+float3(-Y.x*sign(N.y),0,-Y.y)*W.y;d-=n*dot(d,n);return normalize(n+d*.55);',dict(N=gn,W=weight,X=samples['Normal'][0],Y=samples['Normal'][1]),3)
    if revision>=2:
        if revision>=4:
            old_color=g.custom('Restrained sloping limestone albedo','return C.rgb*.72;',dict(C=old_color),3)
        mask=g.custom('Keep unlayered roof and ledge shading','return 1-smoothstep(.55,.85,abs(N.z));',dict(N=gn),1)
        colour=g.lerp(old_color,colour,mask);mapped=g.lerp(old_normal,mapped,mask)
    g.out(colour,'BASE_COLOR');g.out(mapped,'NORMAL');g.out(g.node('Constant',r=.86),'ROUGHNESS');g.out(g.node('Constant',r=.25),'SPECULAR')
    errors=E.recompile_material(mat);S.require(errors is not None and not list(errors),'Compiled coherent bedding');S.require(U.EditorAssetLibrary.save_loaded_asset(mat,False),'Save material')
    mi=U.AssetToolsHelpers.get_asset_tools().create_asset(miname,dest,U.MaterialInstanceConstant,U.MaterialInstanceConstantFactoryNew());E.set_material_instance_parent(mi,mat);S.require(U.EditorAssetLibrary.save_loaded_asset(mi,False),'Save instance')
    chart='World-facing vertical planar projections at 4m physical scale; preserve prior roof and ledge shading' if revision>=3 else 'Nominal 4m tile at 100m radius; coherent rows, no stochastic vertical blending'
    return dict(material=mi.get_path_name(),compile_errors=list(errors),chart=chart,textures=[t.get_path_name() for t in textures.values()])
