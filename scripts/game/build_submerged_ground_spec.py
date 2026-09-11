"""Remove the glossy dry-interface response from sand below the water surface."""
import unreal as U
E=U.MaterialEditingLibrary

def inspect(p,S,F):
    S.require({r['actor'].rsplit('_',1)[1] for r in p['targets']}=={'216','219','224','230','237'},'Five inspected ground components')
    rows=[]
    for path in p['input_material_mapping']:
        mi=U.load_asset(path);mat=mi.get_editor_property('parent')
        outputs={key:dict(node=E.get_material_property_input_node(mat,getattr(U.MaterialProperty,'MP_'+key)).get_name(),output=E.get_material_property_input_node_output_name(mat,getattr(U.MaterialProperty,'MP_'+key))) for key in ['BASE_COLOR','NORMAL','ROUGHNESS','SPECULAR']}
        rows.append(dict(material=path,parent=mat.get_path_name(),outputs=outputs))
    return rows

def main(p,S,F):
    before=inspect(p,S,F);S.require(not U.EditorAssetLibrary.list_assets(p['destination'],True,False),'Fresh submerged interface destination')
    G=F.module('_submerged_spec_graph','build_forest_floor_materials.py');rows=[]
    for path,name in p['input_material_mapping'].items():
        original=U.load_asset(path);mat=U.EditorAssetLibrary.duplicate_asset(original.get_editor_property('parent').get_path_name(),p['destination']+'/'+name.replace('MI_','M_'));S.require(mat,'Copy saved mineral-bed material')
        old={k:(E.get_material_property_input_node(mat,getattr(U.MaterialProperty,'MP_'+k)),E.get_material_property_input_node_output_name(mat,getattr(U.MaterialProperty,'MP_'+k))) for k in ['BASE_COLOR','NORMAL','ROUGHNESS','SPECULAR']};S.require(all(n and not pin for n,pin in old.values()),'Inspected full material outputs')
        g=G.Graph(mat);pos=g.node('WorldPosition');mask=g.custom('Submerged ground interface fade',f'return smoothstep({p["fade_cm"][0]},{p["fade_cm"][1]},-P.z);',dict(P=pos),1)
        rough=g.custom('Submerged sand roughness floor',f'return lerp(R,max(R,{p["roughness_floor"]}),Wet);',dict(R=old['ROUGHNESS'][0],Wet=mask),1)
        spec=g.custom('Submerged mineral specular response',f'return lerp(S,S*{p["specular_gain"]},Wet);',dict(S=old['SPECULAR'][0],Wet=mask),1)
        g.out(rough,'ROUGHNESS');g.out(spec,'SPECULAR')
        S.require(all(E.get_material_property_input_node(mat,getattr(U.MaterialProperty,'MP_'+k))==old[k][0] for k in ['BASE_COLOR','NORMAL']),'Selected substrate colours and normals preserved')
        errors=E.recompile_material(mat);S.require(errors is not None and not list(errors),'Compile submerged interface');S.require(U.EditorAssetLibrary.save_loaded_asset(mat,False),'Save submerged ground parent')
        mi=U.EditorAssetLibrary.duplicate_asset(path,p['destination']+'/'+name);S.require(mi,'Copy current substrate instance');E.set_material_instance_parent(mi,mat);E.update_material_instance(mi);S.require(U.EditorAssetLibrary.save_loaded_asset(mi,False),'Save submerged ground instance')
        rows.append(dict(material=mi.get_path_name(),compile_errors=list(errors),roughness_floor=p['roughness_floor'],specular_gain=p['specular_gain'],fade_cm=p['fade_cm']))
    return dict(before=before,materials=rows,scope='Only roughness/specular beneath sea level; dry sand, colour/normal layers, water, geometry and collision preserved.')
