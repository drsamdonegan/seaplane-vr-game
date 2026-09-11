"""Isolate the normal contribution to the shaded waterline without changing waves."""
import unreal as U
E=U.MaterialEditingLibrary

def values(mi):
    return {str(n):float(E.get_material_instance_scalar_parameter_value(mi,n)) for n in E.get_scalar_parameter_names(mi)}

def inspect(p,S,F):
    S.require(len(p['targets'])==1 and p['targets'][0]['component']==p['component'],'Exact current water component')
    mi=U.load_asset(p['input_material']);parent=mi.get_editor_property('parent');S.require(parent.get_path_name()==p['parent'],'Inspected current parent')
    def ancestors(prop):
        seen=set();todo=[E.get_material_property_input_node(parent,prop)]
        while todo:
            n=todo.pop()
            if n is None or n.get_path_name() in seen:continue
            seen.add(n.get_path_name());todo.extend(E.get_inputs_for_material_expression(parent,n))
        return seen
    normal=ancestors(U.MaterialProperty.MP_NORMAL);wpo=ancestors(U.MaterialProperty.MP_WORLD_POSITION_OFFSET)
    for name in p['scalars']:
        nodes=[n for n in E.get_material_expressions(parent) if isinstance(n,U.MaterialExpressionScalarParameter) and str(n.get_editor_property('parameter_name'))==name]
        S.require(len(nodes)==1 and nodes[0].get_path_name() in normal and nodes[0].get_path_name() not in wpo,'Scalar affects normals only: '+name)
    return dict(material=mi.get_path_name(),parent=parent.get_path_name(),scalars=values(mi),displacement_unchanged=True)

def main(p,S,F):
    before=inspect(p,S,F);S.require(not U.EditorAssetLibrary.list_assets(p['destination'],True,False),'Fresh contact control')
    mi=U.EditorAssetLibrary.duplicate_asset(p['input_material'],p['destination']+'/MI_ShallowWater');S.require(mi,'Copy current water instance')
    for name,value in p['scalars'].items():E.set_material_instance_scalar_parameter_value(mi,name,value)
    E.update_material_instance(mi);after=values(mi);expected={**before['scalars'],**p['scalars']};S.require(set(after)==set(expected) and all(abs(after[k]-v)<1e-5 for k,v in expected.items()),'Only declared normal scalars changed')
    S.require(U.EditorAssetLibrary.save_loaded_asset(mi,False),'Save normal control instance')
    return dict(before=before,after=after,material=mi.get_path_name())

def refine(p,S,F):
    if p['refinement']=={'shadow_resolution_control':4096}:
        S.require(not p.get('active_control'),'No active diagnostic');name='r.Shadow.MaxCSMResolution';prior=U.SystemLibrary.get_console_variable_string_value(name);S.require(prior=='2048','Inspected CSM resolution')
        mat=U.load_asset(p['destination']+'/M_ShallowWater');mat.set_editor_property('translucency_lighting_mode',U.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING)
        errors=E.recompile_material(mat);S.require(errors is not None and not list(errors),'Restore original water lighting mode');S.require(U.EditorAssetLibrary.save_loaded_asset(mat,False),'Save restored water mode')
        U.SystemLibrary.execute_console_command(U.get_editor_subsystem(U.UnrealEditorSubsystem).get_editor_world(),name+' 4096');S.require(U.SystemLibrary.get_console_variable_int_value(name)==4096,'Native CSM resolution control');p['active_control']={'name':name,'original':prior};return dict(control=p['active_control'],current=4096)
    if p['refinement']=={'inspect_light':True}:
        c=U.load_object(None,'/Game/SeaplaneVR/Maps/L_IslandJourney_V1.L_IslandJourney_V1:PersistentLevel.DirectionalLight_0.LightComponent0')
        names=['dynamic_shadow_distance_movable_light','dynamic_shadow_distance_stationary_light','dynamic_shadow_cascades','cascade_distribution_exponent','cascade_transition_fraction','shadow_distance_fadeout_fraction','shadow_bias','shadow_slope_bias','shadow_sharpen','shadow_resolution_scale','light_source_angle']
        return dict(component=c.get_path_name(),properties={name:c.get_editor_property(name) for name in names},cvars={n:U.SystemLibrary.get_console_variable_string_value(n) for n in ['r.ShadowQuality','r.Shadow.CSM.MaxCascades','r.Shadow.MaxResolution','r.Shadow.MaxCSMResolution','r.Shadow.FilterMethod','r.Shadow.CSM.TransitionScale']})
    if p['refinement']=={'surface_volume_lighting':True}:
        S.require(not p.get('active_control'),'Normal renderer settings restored')
        mat=U.load_asset(p['destination']+'/M_ShallowWater');before=str(mat.get_editor_property('translucency_lighting_mode'));S.require(mat.get_editor_property('translucency_lighting_mode')==U.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING,'Inspected forward surface lighting')
        mat.set_editor_property('translucency_lighting_mode',U.TranslucencyLightingMode.TLM_SURFACE)
        errors=E.recompile_material(mat);S.require(errors is not None and not list(errors),'Compile surface-volume water lighting');S.require(U.EditorAssetLibrary.save_loaded_asset(mat,False),'Save surface-volume lighting candidate')
        stats=E.get_statistics(mat)
        return dict(before=before,after=str(mat.get_editor_property('translucency_lighting_mode')),compile_errors=list(errors),pixel_instructions=int(stats.get_editor_property('num_pixel_shader_instructions')),samplers=int(stats.get_editor_property('num_samplers')))
    if p['refinement'] in [{'shadow_control':True},{'cascade_control':True}]:
        S.require(not p.get('active_control'),'No active renderer diagnostic')
        source=U.load_asset(p['input_material']).get_editor_property('parent');mat=U.load_asset(p['destination']+'/M_ShallowWater')
        original=E.get_material_property_input_node(source,U.MaterialProperty.MP_NORMAL);node=E.get_material_property_input_node(mat,U.MaterialProperty.MP_NORMAL)
        node.set_editor_property('code',original.get_editor_property('code'));errors=E.recompile_material(mat);S.require(errors is not None and not list(errors),'Restore original animated normal');S.require(U.EditorAssetLibrary.save_loaded_asset(mat,False),'Save restored normal')
        name='r.Shadow.CSM.MaxCascades' if p['refinement'].get('cascade_control') else 'r.ShadowQuality'
        prior=U.SystemLibrary.get_console_variable_string_value(name);S.require(prior not in ['', '0'],'Existing enabled shadow setting')
        U.SystemLibrary.execute_console_command(U.get_editor_subsystem(U.UnrealEditorSubsystem).get_editor_world(),name+' 0');S.require(U.SystemLibrary.get_console_variable_int_value(name)==0,'Disable shadow contribution for comparison');p['active_control']={'name':name,'original':prior}
        return dict(control=p['active_control'],current=0,normal_restored=True)
    if p['refinement']=={'restore_shadow_control':True}:
        c=p['active_control'];S.require(c['name'] in ['r.ShadowQuality','r.Shadow.CSM.MaxCascades','r.Shadow.MaxCSMResolution'],'Known shadow diagnostic')
        U.SystemLibrary.execute_console_command(U.get_editor_subsystem(U.UnrealEditorSubsystem).get_editor_world(),c['name']+' '+c['original']);S.require(U.SystemLibrary.get_console_variable_string_value(c['name'])==c['original'],'Restore exact shadow quality');p.pop('active_control');return dict(restored=c)
    S.require(p['refinement']=={'unit_normal_control':True},'Explicit unit-normal diagnostic')
    original=U.load_asset(p['input_material']);source=original.get_editor_property('parent')
    S.require(not U.EditorAssetLibrary.does_asset_exist(p['destination']+'/M_ShallowWater'),'Fresh normal control parent')
    mat=U.EditorAssetLibrary.duplicate_asset(source.get_path_name(),p['destination']+'/M_ShallowWater');S.require(mat,'Copy current compiled water parent')
    node=E.get_material_property_input_node(mat,U.MaterialProperty.MP_NORMAL);S.require(isinstance(node,U.MaterialExpressionCustom) and node.get_editor_property('description')=='Sheltered small surface ripples','Inspected normal output')
    before=node.get_editor_property('code');node.set_editor_property('code','return float3(0,0,1);')
    errors=E.recompile_material(mat);S.require(errors is not None and not list(errors),'Compile valid unit normal');S.require(U.EditorAssetLibrary.save_loaded_asset(mat,False),'Save normal control parent')
    mi=U.load_asset(p['destination']+'/MI_ShallowWater');E.set_material_instance_parent(mi,mat)
    for name in p['scalars']:E.set_material_instance_scalar_parameter_value(mi,name,values(original)[name])
    E.update_material_instance(mi);S.require(all(abs(values(mi)[k]-v)<1e-5 for k,v in values(original).items()),'Restore current water scalar values');S.require(U.EditorAssetLibrary.save_loaded_asset(mi,False),'Save unit-normal control instance')
    return dict(before_normal=before,after_normal='return float3(0,0,1);',scalar_control_rejected='WaveStrength multiplies the whole vector; zero produced an invalid zero normal, not a unit flat normal',compile_errors=list(errors))
