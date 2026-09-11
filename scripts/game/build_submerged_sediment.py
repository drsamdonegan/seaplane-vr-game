"""Blend native sediment shading into the foot of the submerged limestone."""
import unreal as U
E=U.MaterialEditingLibrary

def inspect(p,S,F):
    P=F.module('_sediment_probe','probe_production_water.py');errors=[]
    rows={}
    for name,path in [('rock',p['input_material']),('sand',p['sediment_material'])]:
        mi=U.load_asset(path);mat=mi.get_editor_property('parent')
        rows[name]=P.material(U,mi,errors,set(),{}, {})
        rows[name]['graph']=P.graph(U,mat,errors)
    S.require(not errors,'Complete source material inspection');return rows

def main(p,S,F):
    S.require(not U.EditorAssetLibrary.list_assets(p['destination'],True,False),'Fresh sediment destination')
    original=U.load_asset(p['input_material']);sand=U.load_asset(p['sediment_material']);source=sand.get_editor_property('parent')
    mat=U.EditorAssetLibrary.duplicate_asset(original.get_editor_property('parent').get_path_name(),p['destination']+'/M_CliffFront');S.require(mat,'Copy inspected limestone')
    G=F.module('_sediment_graph','build_forest_floor_materials.py');g=G.Graph(mat);copied={};edges=[]
    def copy_node(node):
        key=node.get_path_name()
        if key in copied:return copied[key]
        result=E.duplicate_material_expression(mat,None,node);S.require(result,'Copy native sediment expression');copied[key]=result
        if isinstance(node,U.MaterialExpressionScalarParameter):result.set_editor_property('default_value',E.get_material_instance_scalar_parameter_value(sand,node.get_editor_property('parameter_name')))
        elif isinstance(node,U.MaterialExpressionVectorParameter):result.set_editor_property('default_value',E.get_material_instance_vector_parameter_value(sand,node.get_editor_property('parameter_name')))
        elif isinstance(node,U.MaterialExpressionTextureSampleParameter2D):result.set_editor_property('texture',E.get_material_instance_texture_parameter_value(sand,node.get_editor_property('parameter_name')))
        inputs=list(E.get_inputs_for_material_expression(source,node));names=list(E.get_material_expression_input_names(node));S.require(len(inputs)==len(names),'Exact native input order')
        S.require(len([v for v in inputs if v])==len(set(v.get_path_name() for v in inputs if v)),'No ambiguous repeated input edges')
        for pin,child in zip(names,inputs):
            if child:
                output=E.get_input_node_output_name_for_material_expression(node,child);S.require(isinstance(output,str),'Native source output pin')
                g.link(copy_node(child),result,pin,output);edges.append([key,pin,child.get_path_name(),output])
        return result
    sediment=copy_node(E.get_material_property_input_node(source,U.MaterialProperty.MP_BASE_COLOR))
    S.require(not E.get_material_property_input_node_output_name(source,U.MaterialProperty.MP_BASE_COLOR),'Full sediment colour')
    pos=g.node('WorldPosition');mask=g.custom('Deep limestone sediment transition',f'return smoothstep({p["fade_cm"][0]},{p["fade_cm"][1]},-P.z);',dict(P=pos),1)
    old={k:E.get_material_property_input_node(mat,getattr(U.MaterialProperty,'MP_'+k)) for k in ['BASE_COLOR','ROUGHNESS','SPECULAR']}
    g.out(g.lerp(old['BASE_COLOR'],sediment,mask),'BASE_COLOR')
    g.out(g.custom('Sediment interface roughness','return lerp(R,max(R,.72),M);',dict(R=old['ROUGHNESS'],M=mask),1),'ROUGHNESS')
    g.out(g.custom('Sediment interface specular','return lerp(S,.018,M);',dict(S=old['SPECULAR'],M=mask),1),'SPECULAR')
    errors=E.recompile_material(mat);S.require(errors is not None and not list(errors),'Compile sediment transition');S.require(U.EditorAssetLibrary.save_loaded_asset(mat,False),'Save sediment parent')
    mi=U.EditorAssetLibrary.duplicate_asset(original.get_path_name(),p['destination']+'/MI_CliffFront');S.require(mi,'Copy cliff instance');E.set_material_instance_parent(mi,mat);E.update_material_instance(mi);S.require(U.EditorAssetLibrary.save_loaded_asset(mi,False),'Save sediment instance')
    stats=E.get_statistics(mat)
    return dict(material=mi.get_path_name(),copied_nodes=len(copied),edges=edges,compile_errors=list(errors),pixel_instructions=int(stats.get_editor_property('num_pixel_shader_instructions')),samplers=int(stats.get_editor_property('num_samplers')),dry_response='Depth fade zero above sea level; original normals and geometry preserved')

def refine(p,S,F):
    S.require(p['refinement']=={'prune_dry_only':True},'Prune only components outside the depth fade')
    kept=[];restored=[]
    for row in p['targets']:
        c=U.load_object(None,row['component']);centre,extent,_=U.SystemLibrary.get_component_bounds(c);bottom=centre.z-extent.z
        if bottom>=-p['fade_cm'][0]:
            original=U.load_asset(row['materials'][0]);parent=original.get_editor_property('parent')
            S.require(E.get_material_property_input_node(parent,U.MaterialProperty.MP_WORLD_POSITION_OFFSET) is None,'No displacement beyond inspected bounds')
            c.modify();c.set_editor_property('override_materials',[U.load_asset(v) if v else None for v in row['overrides']]);restored.append(dict(component=row['component'],minimum_z_cm=bottom))
        else:kept.append(row)
    S.require(kept and restored,'Keep submerged targets and remove zero-weight dry evaluations')
    p['targets']=kept;p['pruned_dry_components']=restored
    return dict(kept=len(kept),restored=restored,reason='Sediment mask mathematically zero over the entire component; original shader avoids unused sand work')
