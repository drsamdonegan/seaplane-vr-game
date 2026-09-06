"""Unreal MCP: six on-foot mappings and one opaque unlit teleport preview material."""
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import traceback
import unreal as U
ROOT=Path(__file__).resolve().parents[2]
CONTENT=ROOT/'unreal/SeaplaneVR/Content'
CONTEXT='/Game/SeaplaneVR/Input/Journey/IMC_VR_OnFoot'
MATERIAL='/Game/SeaplaneVR/Locomotion/M_TeleportPreview'
BASE_SHA='71938388a3af3a4f99466423e2c38d40843d5eb67f0f5695d2cecada625fedb9'
AUTHOR='p2-teleport-assets-apply-1'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def require(ok,message):
    if not ok:raise RuntimeError(message)
def file(path):return CONTENT/(path[6:]+'.uasset')
def module(name,path):
    s=importlib.util.spec_from_file_location(name,ROOT/path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def clean():
    require(not U.get_editor_subsystem(U.LevelEditorSubsystem).is_in_play_in_editor(),'Stop PIE')
    require(not list(U.EditorLoadingAndSavingUtils.get_dirty_map_packages())
            and not list(U.EditorLoadingAndSavingUtils.get_dirty_content_packages()),'Clean saved editor required')
def rows(asset):return list(asset.get_editor_property('default_key_mappings').get_editor_property('mappings'))
def read_rows(asset):
    result=[]
    for row in rows(asset):
        require(not list(row.get_editor_property('triggers')),'Unexpected mapping trigger')
        kinds=[]
        for m in row.get_editor_property('modifiers'):
            if isinstance(m,U.InputModifierSwizzleAxis):
                require(m.get_editor_property('order')==U.InputAxisSwizzle.YXZ,'Wrong swizzle');kinds.append('swizzle_y')
            elif isinstance(m,U.InputModifierNegate):
                require(all(m.get_editor_property(k) for k in ('x','y','z')),'Wrong negation');kinds.append('negate')
            elif isinstance(m,U.InputModifierDeadZone):
                require(abs(m.get_editor_property('lower_threshold')-.18)<1e-6
                        and m.get_editor_property('upper_threshold')==1
                        and m.get_editor_property('type')==U.DeadZoneType.RADIAL,'Wrong deadzone');kinds.append('deadzone')
            else:raise RuntimeError('Unexpected mapping modifier')
        result.append((row.get_editor_property('action').get_name()[3:],
                       str(row.get_editor_property('key').get_editor_property('key_name')),kinds))
    return result
def material_facts(asset):
    E=U.MaterialEditingLibrary
    require(isinstance(asset,U.Material) and asset.get_editor_property('shading_model')==U.MaterialShadingModel.MSM_UNLIT
            and asset.get_editor_property('blend_mode')==U.BlendMode.BLEND_OPAQUE
            and asset.get_editor_property('two_sided') and asset.get_editor_property('used_with_instanced_static_meshes'),'Preview material flags differ')
    nodes=list(E.get_material_expressions(asset));require(len(nodes)==1,'Exactly one color parameter required')
    node=nodes[0];require(isinstance(node,U.MaterialExpressionVectorParameter)
        and str(node.get_editor_property('parameter_name'))=='Color'
        and E.get_material_property_input_node(asset,U.MaterialProperty.MP_EMISSIVE_COLOR)==node
        and E.get_material_property_input_node_output_name(asset,U.MaterialProperty.MP_EMISSIVE_COLOR)=='RGB','Wrong emissive parameter link')
    color=node.get_editor_property('default_value');require(max(abs(a-b) for a,b in zip(
        (color.r,color.g,color.b,color.a),(.02,.75,.9,1)))<1e-6,'Wrong color')
    stats=E.get_statistics(asset)
    pixels=int(stats.get_editor_property('num_pixel_shader_instructions'));require(pixels>0,'Compiled shader statistics required')
    return {'opaque':True,'unlit':True,'instanced_static_meshes':True,'color':[color.r,color.g,color.b,color.a],'pixel_instructions':pixels}
def author_material(asset):
    E=U.MaterialEditingLibrary
    asset.set_editor_property('shading_model',U.MaterialShadingModel.MSM_UNLIT)
    asset.set_editor_property('blend_mode',U.BlendMode.BLEND_OPAQUE)
    asset.set_editor_property('two_sided',True);asset.set_editor_property('used_with_instanced_static_meshes',True)
    n=E.create_material_expression(asset,U.MaterialExpressionVectorParameter,-300,0)
    n.set_editor_property('parameter_name',U.Name('Color'));n.set_editor_property('default_value',U.LinearColor(.02,.75,.9,1))
    require(E.connect_material_property(n,'RGB',U.MaterialProperty.MP_EMISSIVE_COLOR),'Emissive link failed')
    errors=E.recompile_material(asset);require(errors is not None and not list(errors),'Preview compile failed: '+str(errors))
    return material_facts(asset)
def main(mode,run_id):
    require(mode in ('PREFLIGHT','APPLY','AUDIT') and re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]{0,79}',run_id or ''),'Mode/run invalid')
    run=ROOT/'gates/mcp'/run_id;run.mkdir(parents=True,exist_ok=False)
    report={'schema':'journey-teleport-assets-v1','mode':mode,'run_id':run_id,'pid':os.getpid(),'result':'FAIL','mutation_started':False,
            'physical_psvr2_proof':False,'whole_game_acceptance':False}
    try:
        clean();require(Path(U.Paths.project_dir()).resolve()==(ROOT/'unreal/SeaplaneVR').resolve(),'Wrong project')
        A=module('_teleport_file_helpers','scripts/game/instruments/unreal_assets.py')
        P=module('_teleport_input_profile','scripts/game/journey_input_profile.py')
        N=module('_teleport_world_helpers','scripts/game/make_navigation_scene.py')
        O=module('_teleport_world_observe','scripts/game/assign_production_cockpit.py')
        map_path='/Game/SeaplaneVR/Maps/L_IslandJourney_V1'
        map_file=CONTENT/'SeaplaneVR/Maps/L_IslandJourney_V1.umap'
        require(N.world(U).get_outermost().get_path_name()==map_path
                and sha(map_file)=='e7d4d95b76165ecdd3613b0e44a16b6892e68dd5b22bd0a1902df345f89ea259','Current production map required')
        observed=O.observe(U,N)
        baseline=json.loads((ROOT/'gates/mcp/p2-clearance-audit-1/world-0-after.json').read_text(encoding='utf-8'))
        N.C.equal(observed,baseline,'Unchanged complete production world')
        (run/'world.json').write_text(json.dumps(observed,indent=2)+'\n',encoding='utf-8')
        report.update(map=map_path,map_sha256=sha(map_file),actor_count=len(U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors()))
        before=A.files();context=U.load_asset(CONTEXT)
        require(isinstance(context,U.InputMappingContext),'Missing on-foot context')
        require(not context.get_editor_property('mapping_profile_overrides'),'Unexpected context overrides')
        previous=json.loads((ROOT/'gates/mcp'/AUTHOR/'result.json').read_text(encoding='utf-8')) if mode=='AUDIT' else None
        if previous:
            require(previous['result']=='SAVED_VERIFIED' and previous['pid']!=os.getpid(),'Fresh editor and successful author required')
            require(all(sha(ROOT/p)==h for p,h in previous['packages'].items()),'Saved packages changed')
        else:
            require(sha(file(CONTEXT))==BASE_SHA and not file(MATERIAL).exists()
                and not U.EditorAssetLibrary.does_asset_exist(MATERIAL),'Preserve existing/partial assets')
        require(read_rows(context)==(P.MAPPINGS['VROnFoot'] if previous else P.MAPPINGS['VROnFoot'][:-6]),'Existing mappings differ')
        report['before_mappings']=read_rows(context)
        bound=[Path(__file__),ROOT/'scripts/game/journey_input_profile.py',
            ROOT/'unreal/SeaplaneVR/Binaries/Win64/UnrealEditor-SeaplaneVR.dll',
            ROOT/'unreal/SeaplaneVR/Binaries/Win64/UnrealEditor-SeaplaneVRTests.dll',map_file]
        report['input_sha256']={str(p.relative_to(ROOT)):sha(p) for p in bound}
        keys=[]
        for semantic,name,kinds in P.TELEPORT_MAPPINGS:
            key=U.Key();key.set_editor_property('key_name',name);require(U.InputLibrary.key_is_valid(key),'Unregistered key '+name)
            action=U.load_asset(P.PACKAGE+'/IA_'+semantic)
            require(isinstance(action,U.InputAction) and not list(action.get_editor_property('triggers')),'Canonical untriggered action required')
            keys.append((action,key,kinds))
        if mode=='PREFLIGHT':
            report['material']=author_material(U.new_object(U.Material))
        elif mode=='APPLY':
            require(run_id==AUTHOR,'Pinned author operation required');report['mutation_started']=True
            material=U.AssetToolsHelpers.get_asset_tools().create_asset('M_TeleportPreview','/Game/SeaplaneVR/Locomotion',U.Material,U.MaterialFactoryNew())
            report['material']=author_material(material)
            require(U.EditorAssetLibrary.save_loaded_asset(material,False),'Material save failed')
            for action,key,_ in keys:context.map_key(action,key)
            mapped=rows(context);require(len(mapped)==len(P.MAPPINGS['VROnFoot']),'Mapping append count differs')
            for row,(_,_,kinds) in zip(mapped[-6:],keys):
                mods=[]
                for kind in kinds:
                    m=U.new_object(U.InputModifierSwizzleAxis if kind=='swizzle_y' else U.InputModifierDeadZone,outer=context)
                    if kind=='swizzle_y':m.set_editor_property('order',U.InputAxisSwizzle.YXZ)
                    else:
                        m.set_editor_property('type',U.DeadZoneType.RADIAL)
                        m.set_editor_property('lower_threshold',.18);m.set_editor_property('upper_threshold',1.)
                    mods.append(m)
                row.set_editor_property('modifiers',mods);row.set_editor_property('triggers',[])
            data=U.InputMappingContextMappingData();data.set_editor_property('mappings',mapped)
            context.set_editor_property('default_key_mappings',data)
            require(read_rows(context)==P.MAPPINGS['VROnFoot'],'Appended semantic mappings differ')
            require(U.EditorAssetLibrary.save_loaded_asset(context,False),'Context save failed')
        else:report['material']=material_facts(U.load_asset(MATERIAL))
        allowed={str(file(p).relative_to(CONTENT)) for p in (CONTEXT,MATERIAL)} if mode=='APPLY' else set()
        after=A.files();require({k:v for k,v in before.items() if k not in allowed}=={k:v for k,v in after.items() if k not in allowed},'Other Content changed')
        require(all(sha(ROOT/p)==h for p,h in report['input_sha256'].items()),'Author/audit inputs changed')
        report.update(result='SAVED_VERIFIED' if mode=='APPLY' else 'VERIFIED',protected_unchanged=True,after_mappings=read_rows(context),
            packages={str(file(p).relative_to(ROOT)):sha(file(p)) for p in (CONTEXT,MATERIAL) if file(p).exists()})
        clean()
    except Exception as e:report.update(result='FAIL',error=str(e),traceback=traceback.format_exc())
    (run/'result.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    require(report['result']!='FAIL',report.get('error','Asset operation failed')+'; '+str(run/'result.json'))
    return json.dumps(report)
