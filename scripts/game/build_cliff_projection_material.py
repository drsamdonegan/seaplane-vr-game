"""Separate native cliff candidate; preserve the existing colour/depth chain."""
from pathlib import Path
import hashlib
import unreal as U
E=U.MaterialEditingLibrary
ROOT=Path(__file__).resolve().parents[2]

def main(p,S):
    S.require(p['source_cycles_used']==1,'Reviewed source comparison required')
    S.require(hashlib.sha256((ROOT/p['source_blend']).read_bytes()).hexdigest()==p['source_blend_sha256'],'Reviewed source differs')
    dest=p['destination'];S.require(not U.EditorAssetLibrary.list_assets(dest,True,False),'Inspect any partial candidate before retrying')
    original=U.load_asset(p['material']);parent=original.get_editor_property('parent')
    S.require(parent.get_path_name()=='/Game/SeaplaneVR/Environment/Materials/M_Rock_Island.M_Rock_Island','Inspected parent required')
    scale=E.get_material_instance_scalar_parameter_value(original,'RockWorldScale');S.require(abs(scale-.0005259999888949096)<1e-10,'Reviewed tile scale differs')
    base=E.get_material_instance_texture_parameter_value(original,'RockBaseA');normal=E.get_material_instance_texture_parameter_value(original,'RockNrmA')
    S.require(base==E.get_material_instance_texture_parameter_value(original,'RockBaseB') and normal==E.get_material_instance_texture_parameter_value(original,'RockNrmB'),'Reviewed same-source directional bindings required')
    functions={key:U.load_asset('/Engine/Functions/Engine_MaterialFunctions01/Texturing/'+name+'.'+name) for key,name in [('base','WorldAlignedTexture'),('normal','WorldAlignedNormal')]}
    S.require(all(functions.values()),'Engine projection functions required')
    mat=U.EditorAssetLibrary.duplicate_asset(parent.get_path_name(),dest+'/M_CliffProjection')
    S.require(mat,'Parent duplication failed')
    existing={n.get_name():n for n in E.get_material_expressions(mat)}
    tint=existing['MaterialExpressionMultiply_1']
    S.require([n.get_name() for n in E.get_inputs_for_material_expression(mat,tint)]==['MaterialExpressionLinearInterpolate_0','MaterialExpressionVectorParameter_0'],'Reviewed colour tint input changed')
    def node(cls,**values):
        n=E.create_material_expression(mat,cls,-1500,len(E.get_material_expressions(mat))*80)
        S.require(n,'Expression creation failed')
        for key,value in values.items():n.set_editor_property(key,value)
        return n
    def link(a,out,b,pin):S.require(E.connect_material_expressions(a,out,b,pin),'Projection edge failed: '+pin)
    size=node(U.MaterialExpressionConstant3Vector,constant=U.LinearColor(1/scale,1/scale,1/scale,1))
    calls={}
    for role,texture in [('base',base),('normal',normal)]:
        tex=node(U.MaterialExpressionTextureObject,texture=texture)
        call=node(U.MaterialExpressionMaterialFunctionCall);S.require(call.set_material_function(functions[role]),'Function assignment failed')
        link(tex,'',call,'TextureObject');link(size,'',call,'TextureSize');calls[role]=call
    truth=node(U.MaterialExpressionStaticBool,value=True)
    link(truth,'',calls['normal'],'WorldSpace');link(truth,'',calls['normal'],'Use High Quality Normals')
    link(calls['base'],'XYZ Texture',tint,'A')
    S.require(E.connect_material_property(calls['normal'],'XYZ Texture',U.MaterialProperty.MP_NORMAL),'Normal output failed')
    mat.set_editor_property('tangent_space_normal',False)
    errors=E.recompile_material(mat);S.require(errors is not None and not list(errors),'Shader compile errors: '+str(errors))
    S.require(U.EditorAssetLibrary.save_loaded_asset(mat,False),'Explicit material save failed')
    mi=U.EditorAssetLibrary.duplicate_asset(original.get_path_name(),dest+'/MI_CliffProjection');S.require(mi,'Instance duplication failed')
    E.set_material_instance_parent(mi,mat);E.update_material_instance(mi)
    S.require(U.EditorAssetLibrary.save_loaded_asset(mi,False),'Explicit instance save failed')
    stats=E.get_statistics(mat)
    return dict(material=mi.get_path_name(),parent=mat.get_path_name(),compile_errors=list(errors),tile_cm=1/scale,world_space_normal=True,normal_strength='Engine world-aligned normal, unit strength; old whole-vector multiplier disconnected',colour_chain='Only original tint Multiply_1.A replaced; downstream tint/cavity/depth/roughness/specular and instance overrides preserved',statistics={k:int(stats.get_editor_property(k)) for k in ['num_vertex_shader_instructions','num_pixel_shader_instructions','num_samplers']})
