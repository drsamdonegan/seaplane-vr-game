"""Unreal MCP: one limestone surface across walls, sloping feet and ledges."""
import unreal as U
E=U.MaterialEditingLibrary

def main(p,S,F):
    dest=p['destination']
    S.require(not U.EditorAssetLibrary.does_asset_exist(dest+'/M_CliffFront'),'Fresh surface destination')
    textures={role:U.load_asset('/Game/SeaplaneVR/Environment/CliffMaterialFinish_V4/T_Limestone_'+role) for role in ['Base','Normal']}
    S.require(all(isinstance(t,U.Texture2D) for t in textures.values()),'Inspected limestone texture dependencies')
    mat=U.AssetToolsHelpers.get_asset_tools().create_asset('M_CliffFront',dest,U.Material,U.MaterialFactoryNew())
    mat.set_editor_property('tangent_space_normal',False)
    g=F.module('_continuous_limestone_graph','build_forest_floor_materials.py').Graph(mat)
    pos=g.node('WorldPosition');gn=g.node('VertexNormalWS')
    weights=g.custom('Continuous rock projection weights','float3 w=pow(abs(N),8);return w/max(dot(w,1),.0001);',dict(N=gn),3)
    coords=[g.custom('Physical limestone '+axis,code,dict(P=pos,N=gn),2) for axis,code in [
        ('X','return float2(P.y*sign(N.x),-P.z)/400;'),
        ('Y','return float2(-P.x*sign(N.y),-P.z)/400;'),
        ('Z','return float2(P.x,-P.y*sign(N.z))/250;')]]
    samples={}
    for role in ['Base','Normal']:
        samples[role]=[]
        for coord in coords:
            sample=g.node('TextureSample',texture=textures[role],sampler_type=U.MaterialSamplerType.SAMPLERTYPE_COLOR if role=='Base' else U.MaterialSamplerType.SAMPLERTYPE_NORMAL)
            g.link(coord,sample,'UVs');samples[role].append(sample)
    raw=g.custom('Same limestone through the foot and face','return X.rgb*W.x+Y.rgb*W.y+Z.rgb*W.z;',dict(X=samples['Base'][0],Y=samples['Base'][1],Z=samples['Base'][2],W=weights),3)
    colour=g.custom('Pale bedded limestone','float y=max(dot(C.rgb,float3(.2126,.7152,.0722)),.008);return min(pow(y,.6)*1.25,.6)*float3(1.06,1.02,.93);',dict(C=raw),3)
    mapped=g.custom('World-space rock relief on all orientations','float3 n=normalize(N);float3 d=float3(0,X.x*sign(N.x),-X.y)*W.x+float3(-Y.x*sign(N.y),0,-Y.y)*W.y+float3(Z.x,-Z.y*sign(N.z),0)*W.z;d-=n*dot(d,n);return normalize(n+d*.55);',dict(N=gn,W=weights,X=samples['Normal'][0],Y=samples['Normal'][1],Z=samples['Normal'][2]),3)
    g.out(colour,'BASE_COLOR');g.out(mapped,'NORMAL');g.out(g.node('Constant',r=.86),'ROUGHNESS');g.out(g.node('Constant',r=.25),'SPECULAR')
    errors=E.recompile_material(mat);S.require(errors is not None and not list(errors),'Compile continuous limestone')
    S.require(U.EditorAssetLibrary.save_loaded_asset(mat,False),'Explicit material save')
    mi=U.AssetToolsHelpers.get_asset_tools().create_asset('MI_CliffFront',dest,U.MaterialInstanceConstant,U.MaterialInstanceConstantFactoryNew())
    E.set_material_instance_parent(mi,mat);E.update_material_instance(mi);S.require(U.EditorAssetLibrary.save_loaded_asset(mi,False),'Explicit instance save')
    stats=E.get_statistics(mat)
    return dict(material=mi.get_path_name(),compile_errors=list(errors),textures=[t.get_path_name() for t in textures.values()],statistics={k:int(stats.get_editor_property(k)) for k in ['num_vertex_shader_instructions','num_pixel_shader_instructions','num_samplers']},wall_tile_cm=400,ledge_tile_cm=250,normal_strength=.55,scope='Material only; same lighting, geometry and collision.')
