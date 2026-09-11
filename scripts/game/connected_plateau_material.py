"""Unreal MCP: match exposed plateau sides to limestone, retaining ground litter."""
import unreal as U

def main(B,p,mode):
    S=B.S; E=U.MaterialEditingLibrary
    part=next(x for x in p['parts'] if x['renderer']==239)
    source='/Game/SeaplaneVR/Environment/CliffMaterialFinish_V9/MI_CliffFront'
    mat_path=p['destination']+'/M_PlateauLimestone';mi_path=p['destination']+'/MI_PlateauLimestone'
    if mode=='MATERIAL_EXTEND_INSPECT':
        S.require(part.get('preview_material')==mi_path,'Reviewed right plateau material first');rows=[]
        for i in [238,240]:
            c=U.load_object(None,B.S.MAP+'.L_IslandJourney_V1:PersistentLevel.StaticMeshActor_'+str(i)).static_mesh_component
            mats=[c.get_material(j).get_path_name() for j in range(c.get_num_materials())]
            S.require(all(m==part['material']+'.'+part['material'].rsplit('/',1)[1] for m in mats),'Same existing forest floor input')
            rows.append(dict(renderer=i,component=c.get_path_name(),mesh=c.static_mesh.get_path_name(),materials=mats))
        p['additional_material_inspected']=True;return dict(bindings=rows,scope='Read-only adjoining plateau surfaces.')
    if mode=='MATERIAL_EXTEND_PREVIEW':
        S.require(p.get('additional_material_inspected') and not p.get('additional_material_bindings'),'Inspected adjoining plateau surfaces')
        p['additional_material_bindings']=[]
        for i in [238,240]:
            c=U.load_object(None,B.S.MAP+'.L_IslandJourney_V1:PersistentLevel.StaticMeshActor_'+str(i)).static_mesh_component;c.modify()
            for j in range(c.get_num_materials()):c.set_material(j,U.load_asset(mi_path))
            p['additional_material_bindings'].append(dict(renderer=i,material=mi_path))
        return dict(bindings=p['additional_material_bindings'],scope='Same reviewed limestone/litter shader on left and rear plateau renderers; no geometry or collision change.')
    if mode=='MATERIAL_INSPECT':
        rows=[]
        for path in [source,part['material']]:
            mi=U.load_asset(path);mat=mi.get_editor_property('parent')
            rows.append(dict(instance=mi.get_path_name(),parent=mat.get_path_name(),tangent_space_normal=bool(mat.get_editor_property('tangent_space_normal')),outputs={key:str(E.get_material_property_input_node(mat,getattr(U.MaterialProperty,'MP_'+key))) for key in ['BASE_COLOR','NORMAL','ROUGHNESS','AMBIENT_OCCLUSION']},statistics={key:int(E.get_statistics(mat).get_editor_property(key)) for key in ['num_pixel_shader_instructions','num_samplers']}))
        S.require(not U.EditorAssetLibrary.does_asset_exist(mat_path) and not U.EditorAssetLibrary.does_asset_exist(mi_path),'Fresh plateau material destination')
        p['plateau_material_inspected']=True
        return dict(inputs=rows,scope='Native source material inspection only; no shader change.')
    if mode=='MATERIAL_BUILD':
        S.require(p.get('plateau_material_inspected') and not p.get('plateau_material_built'),'Inspected source materials')
        mi=U.load_asset(source);parent=mi.get_editor_property('parent');S.require(not parent.get_editor_property('tangent_space_normal'),'Existing limestone world-space normal')
        mat=U.EditorAssetLibrary.duplicate_asset(parent.get_path_name(),mat_path);S.require(mat,'Copy limestone graph')
        old={key:(E.get_material_property_input_node(mat,getattr(U.MaterialProperty,'MP_'+key)),E.get_material_property_input_node_output_name(mat,getattr(U.MaterialProperty,'MP_'+key))) for key in ['BASE_COLOR','NORMAL','ROUGHNESS','AMBIENT_OCCLUSION']}
        G=B.module('_connected_forest_layer','build_forest_floor_materials.py');g=G.Graph(mat)
        textures={role:U.load_asset('/Game/SeaplaneVR/Environment/ForestFloor_V1/T_ForestFloor_'+suffix) for role,suffix in [('Base','Base'),('Normal','Normal'),('ARM','ARM')]}
        S.require(all(isinstance(t,U.Texture2D) for t in textures.values()),'Existing forest litter textures')
        layers=G.layers(g,dict(tile_cm=230),textures)
        for key,kind in [('BASE_COLOR','colour'),('NORMAL','normal'),('ROUGHNESS','rough'),('AMBIENT_OCCLUSION','ao')]:
            node,pin=old[key]
            if node is None:node=g.node('Constant',r=1);pin=''
            g.out(g.lerp(node,layers[kind],layers['mask'],pin),key)
        errors=E.recompile_material(mat);S.require(errors is not None and not list(errors),'Compile plateau limestone/litter material')
        S.require(U.EditorAssetLibrary.save_loaded_asset(mat,False),'Save plateau parent')
        instance=U.EditorAssetLibrary.duplicate_asset(source,mi_path);S.require(instance,'Copy source limestone instance');E.set_material_instance_parent(instance,mat);E.update_material_instance(instance)
        S.require(U.EditorAssetLibrary.save_loaded_asset(instance,False),'Save plateau instance');p['plateau_material_built']=True
        return dict(material=mi_path,compile_errors=list(errors),scope='Existing V9 limestone graph plus existing 230cm forest litter layer with its original slope/macro coverage. Exposed vertical surfaces retain limestone; unbound shader.')
    S.require(mode=='MATERIAL_PREVIEW' and p.get('plateau_material_built') and not part.get('preview_material'),'Prepared unbound plateau material')
    c=U.load_object(None,B.S.MAP+'.L_IslandJourney_V1:PersistentLevel.StaticMeshActor_239').static_mesh_component;c.modify()
    for i in range(c.get_num_materials()):c.set_material(i,U.load_asset(mi_path))
    part['preview_material']=mi_path
    return dict(material=mi_path,component=c.get_path_name(),scope='Unsaved plateau renderer material preview only; collision defaults and all other materials preserved.')
