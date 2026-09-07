"""A single saved diagnostic material isolates alpha texture mip filtering."""
from pathlib import Path
import json
import unreal as U

ROOT = Path(__file__).resolve().parents[2]
SOURCE = '/Game/SeaplaneVR/Environment/PineMaterialParity_V1/M_PineParity_Leaves'
CONTROL = '/Game/SeaplaneVR/Environment/PineDistance_V1/M_PineAlphaMip0_Control'
COVERAGE_TEXTURE = '/Game/SeaplaneVR/Environment/PineDistance_V1/T_PineAlphaCoverage'
COVERAGE_MATERIAL = '/Game/SeaplaneVR/Environment/PineDistance_V1/M_PineLeavesCoverage'
ALPHA_TEXTURE = '/Game/SeaplaneVR/Environment/PineCanopy_V1/T_Pine_Leaves_Alpha'
E = U.MaterialEditingLibrary


def require(value, message):
    if not value:
        raise RuntimeError(message)


def inspect(material, expected_texture=ALPHA_TEXTURE):
    node = E.get_material_property_input_node(material, U.MaterialProperty.MP_OPACITY_MASK)
    require(isinstance(node, U.MaterialExpressionTextureSample), 'Direct opacity texture sample required')
    texture = node.get_editor_property('texture')
    require(texture.get_path_name().split('.')[0] == expected_texture, 'Exact expected opacity texture required')
    return node, {'material':material.get_path_name(), 'node':node.get_name(),
        'opacity_pin':str(E.get_material_property_input_node_output_name(material,U.MaterialProperty.MP_OPACITY_MASK)),
        'clip':material.get_editor_property('opacity_mask_clip_value'),
        'use_alpha_to_coverage':material.get_editor_property('use_alpha_to_coverage'),
        'renderer_cvars':{name:U.SystemLibrary.get_console_variable_int_value(name) for name in
            ['r.ForwardShading','r.AntiAliasingMethod','r.MSAACount']},
        'mip_value_mode':str(node.get_editor_property('mip_value_mode')),
        'const_mip_value':node.get_editor_property('const_mip_value'),
        'texture':texture.get_path_name(),
        'texture_properties':{key:str(texture.get_editor_property(key)) for key in
            ['srgb','compression_settings','mip_gen_settings','do_scale_mips_for_alpha_coverage']},
        'alpha_coverage_thresholds_xyzw':[getattr(texture.get_editor_property('alpha_coverage_thresholds'),axis)
            for axis in ['x','y','z','w']]}


def audit_saved():
    """Read saved candidate facts without requiring or creating a preview actor."""
    allowed = {CONTROL,COVERAGE_TEXTURE,COVERAGE_MATERIAL}
    found = {p.split('.')[0] for p in U.EditorAssetLibrary.list_assets(
        '/Game/SeaplaneVR/Environment/PineDistance_V1',True,False)}
    require(found == allowed, 'Exactly three saved opacity experiment packages required')
    materials = {path:U.load_asset(path) for path in [SOURCE,CONTROL,COVERAGE_MATERIAL]}
    require(all(isinstance(value,U.Material) for value in materials.values()), 'Complete saved materials required')
    texture = U.load_asset(COVERAGE_TEXTURE)
    original = U.load_asset(ALPHA_TEXTURE)
    require(isinstance(texture,U.Texture2D) and isinstance(original,U.Texture2D), 'Saved opacity textures required')
    world = U.get_editor_subsystem(U.UnrealEditorSubsystem).get_editor_world()
    U.SystemLibrary.execute_console_command(world,'Editor.AsyncTextureCompilationFinishAll')
    facts = {}
    for path,material in materials.items():
        _,row = inspect(material,COVERAGE_TEXTURE if path==COVERAGE_MATERIAL else ALPHA_TEXTURE)
        row['material_properties'] = {key:str(material.get_editor_property(key)) for key in
            ['two_sided','tangent_space_normal','blend_mode','shading_model','used_with_instanced_static_meshes']}
        require(row['opacity_pin']=='R' and abs(row['clip']-.33)<1e-6 and not row['use_alpha_to_coverage'],
            'Saved opacity contract differs')
        require(row['mip_value_mode']==str(U.TextureMipValueMode.TMVM_MIP_LEVEL if path==CONTROL else U.TextureMipValueMode.TMVM_NONE)
            and row['const_mip_value']==(0 if path==CONTROL else -1), 'Saved mip sampling differs')
        facts[path] = row
    require(facts[SOURCE]['material_properties']==facts[CONTROL]['material_properties']==facts[COVERAGE_MATERIAL]['material_properties'],
        'Candidate changed source material flags')
    threshold = texture.get_editor_property('alpha_coverage_thresholds')
    require([threshold.x,threshold.y,threshold.z,threshold.w]==[.75,0,0,0]
        and texture.get_editor_property('do_scale_mips_for_alpha_coverage'), 'Saved second candidate coverage differs')
    require(not original.get_editor_property('do_scale_mips_for_alpha_coverage'), 'Original opacity texture changed')
    texture_facts = {}
    for asset in [original,texture]:
        row = {'size':[asset.blueprint_get_size_x(),asset.blueprint_get_size_y()],
            'source':list(asset.get_editor_property('asset_import_data').extract_filenames()),
            'srgb':asset.get_editor_property('srgb'),
            'compression':str(asset.get_editor_property('compression_settings'))}
        require(row['size']==[4096,4096] and not row['srgb'], 'Saved opacity texture size/colour space differs: '+str(row))
        texture_facts[asset.get_path_name()] = row
    require(list(texture_facts.values())[0]==list(texture_facts.values())[1], 'Candidate source/size/compression differs')
    referencers = {}
    for package in sorted(allowed):
        refs = sorted(U.EditorAssetLibrary.find_package_referencers_for_asset(package,True))
        require(set(refs)<=allowed, 'Opacity candidate has external saved referencers: '+package)
        referencers[package] = refs
    return {'materials':facts,'textures':texture_facts,'referencers':referencers,
        'production_rollout':False,'diagnostic_control_is_shipping_candidate':False}


def main(mode, component):
    source = U.load_asset(SOURCE)
    require(isinstance(source,U.Material), 'Saved source foliage material required')
    original, facts = inspect(source)
    result = {'source':facts,'control_path':CONTROL,'material_created':False,'production_rollout':False}
    if mode.startswith('COVERAGE_'):
        return coverage(mode,component,source,result)
    if mode == 'ALPHA_INSPECT':
        result['control_exists'] = U.EditorAssetLibrary.does_asset_exist(CONTROL)
        result['mip_enum_names'] = [name for name in dir(U.TextureMipValueMode) if 'MIP' in name or 'NONE' in name]
        result['duplicate_api'] = U.EditorAssetLibrary.duplicate_asset.__doc__
        return result
    require(component.static_mesh.get_path_name().startswith('/Game/SeaplaneVR/Environment/PineMaterialParity_V1/'), 'Repaired transient tree required')
    if mode == 'ALPHA_CREATE':
        prerequisite = json.loads((ROOT/'gates/mcp/pine-island-alpha-inspect-2/result.json').read_text(encoding='utf-8'))
        require(prerequisite['result']=='PINE_ISLAND_ALPHA_INSPECT_PASS', 'Native alpha inspection required')
        require(not U.EditorAssetLibrary.does_asset_exist(CONTROL), 'Inspect existing control before any retry')
        require(not list(U.EditorAssetLibrary.list_assets('/Game/SeaplaneVR/Environment/PineDistance_V1',True,False)), 'New diagnostic folder must be empty')
        material = U.EditorAssetLibrary.duplicate_asset(SOURCE,CONTROL)
        require(isinstance(material,U.Material), 'Diagnostic material duplication failed')
        node, _ = inspect(material)
        node.set_editor_property('mip_value_mode',U.TextureMipValueMode.TMVM_MIP_LEVEL)
        node.set_editor_property('const_mip_value',0)
        errors = E.recompile_material(material)
        require(errors is not None and not list(errors), 'Diagnostic material failed to compile: '+str(errors))
        require(U.EditorAssetLibrary.save_loaded_asset(material,False), 'Explicit control material save failed')
        result['material_created'] = True
        result['compile_errors'] = list(errors)
    material = U.load_asset(CONTROL)
    require(isinstance(material,U.Material), 'Prepared alpha diagnostic material required')
    _, result['control'] = inspect(material)
    require(result['control']['mip_value_mode']==str(U.TextureMipValueMode.TMVM_MIP_LEVEL)
            and result['control']['const_mip_value']==0, 'Control must force only opacity mip zero')
    if mode == 'ALPHA_APPLY':
        slots = [str(s.get_editor_property('imported_material_slot_name')) for s in component.static_mesh.get_editor_property('static_materials')]
        require(slots.count('pine_tree_01_twig')==1 and not list(component.get_editor_property('override_materials')), 'Unmodified source material slots required')
        component.set_material(slots.index('pine_tree_01_twig'),material)
        component.set_forced_lod_model(1)
    elif mode == 'ALPHA_RESTORE':
        require(material in list(component.get_editor_property('override_materials')), 'Applied diagnostic material required')
        component.set_editor_property('override_materials',[])
    result['overrides_after'] = [m.get_path_name() if m else None for m in component.get_editor_property('override_materials')]
    return result


def coverage(mode,component,source,result):
    experiment_file = ROOT/'gates/pine-island-preview/opacity-experiment.json'
    experiment = json.loads(experiment_file.read_text(encoding='utf-8'))
    require(experiment['maximum_candidate_visual_cycles']==3 and
            (mode not in ['COVERAGE_CREATE','COVERAGE_APPLY','COVERAGE_REFINE'] or experiment['candidate_visual_cycles_used']<3),
            'Opacity coverage candidate cycle cap closed')
    if mode=='COVERAGE_CREATE':
        require(not U.EditorAssetLibrary.does_asset_exist(COVERAGE_TEXTURE)
                and not U.EditorAssetLibrary.does_asset_exist(COVERAGE_MATERIAL), 'Inspect partial coverage candidate before retry')
        texture = U.EditorAssetLibrary.duplicate_asset(ALPHA_TEXTURE,COVERAGE_TEXTURE)
        require(isinstance(texture,U.Texture2D), 'Coverage texture copy failed')
        clip = source.get_editor_property('opacity_mask_clip_value')
        texture.set_editor_property('do_scale_mips_for_alpha_coverage',True)
        texture.set_editor_property('alpha_coverage_thresholds',U.Vector4(x=clip,y=0,z=0,w=0))
        world = U.get_editor_subsystem(U.UnrealEditorSubsystem).get_editor_world()
        U.SystemLibrary.execute_console_command(world,'Editor.AsyncTextureCompilationFinishAll')
        require(U.EditorAssetLibrary.save_loaded_asset(texture,False), 'Explicit coverage texture save failed')
        material = U.EditorAssetLibrary.duplicate_asset(SOURCE,COVERAGE_MATERIAL)
        require(isinstance(material,U.Material), 'Coverage material copy failed')
        node,_ = inspect(material)
        node.set_editor_property('texture',texture)
        errors = E.recompile_material(material)
        require(errors is not None and not list(errors),'Coverage material compile failed: '+str(errors))
        require(U.EditorAssetLibrary.save_loaded_asset(material,False), 'Explicit coverage material save failed')
        result['material_created'] = True
        result['compile_errors'] = list(errors)
    material = U.load_asset(COVERAGE_MATERIAL)
    texture = U.load_asset(COVERAGE_TEXTURE)
    require(isinstance(material,U.Material) and isinstance(texture,U.Texture2D), 'Complete saved coverage candidate required')
    if mode=='COVERAGE_REFINE':
        require(experiment['candidate_visual_cycles_used']==1 and experiment['coverage_threshold']==0.75,
                'One explicit second coverage candidate only')
        prior = texture.get_editor_property('alpha_coverage_thresholds')
        require(abs(prior.x-source.get_editor_property('opacity_mask_clip_value'))<1e-7
                and prior.y==prior.z==prior.w==0, 'Expected rejected first coverage settings')
        texture.set_editor_property('alpha_coverage_thresholds',U.Vector4(x=0.75,y=0,z=0,w=0))
        world = U.get_editor_subsystem(U.UnrealEditorSubsystem).get_editor_world()
        U.SystemLibrary.execute_console_command(world,'Editor.AsyncTextureCompilationFinishAll')
        require(U.EditorAssetLibrary.save_loaded_asset(texture,False),'Explicit refined coverage texture save failed')
        experiment['candidate_visual_cycles_used'] += 1
        experiment_file.write_text(json.dumps(experiment,indent=2),encoding='utf-8')
    _,result['coverage'] = inspect(material,COVERAGE_TEXTURE)
    threshold = texture.get_editor_property('alpha_coverage_thresholds')
    result['coverage_thresholds_xyzw'] = [threshold.x,threshold.y,threshold.z,threshold.w]
    require(texture.get_editor_property('do_scale_mips_for_alpha_coverage') and
            abs(threshold.x-experiment.get('coverage_threshold',source.get_editor_property('opacity_mask_clip_value')))<1e-7
            and threshold.y==threshold.z==threshold.w==0, 'Preserve coverage on the opacity R channel only')
    require(result['coverage']['mip_value_mode']==str(U.TextureMipValueMode.TMVM_NONE), 'Candidate must use ordinary derivative-based texture mip selection')
    if mode=='COVERAGE_APPLY':
        require(not list(component.get_editor_property('override_materials')), 'Restore prior diagnostic material first')
        slots = [str(s.get_editor_property('imported_material_slot_name')) for s in component.static_mesh.get_editor_property('static_materials')]
        require(slots.count('pine_tree_01_twig')==1,'Exactly one foliage slot required')
        component.set_material(slots.index('pine_tree_01_twig'),material)
        component.set_forced_lod_model(1)
        experiment['candidate_visual_cycles_used'] += 1
        experiment_file.write_text(json.dumps(experiment,indent=2),encoding='utf-8')
    elif mode=='COVERAGE_RESTORE':
        require(material in list(component.get_editor_property('override_materials')), 'Coverage candidate is not applied')
        component.set_editor_property('override_materials',[])
    result['overrides_after'] = [m.get_path_name() if m else None for m in component.get_editor_property('override_materials')]
    return result
