"""Unreal MCP combat assets/review. No map save; rival spawns at runtime."""
from pathlib import Path
import json
import traceback
import unreal as U

ROOT = Path(__file__).resolve().parents[2]
DEST = '/Game/SeaplaneVR/Combat'


def save(asset):
    assert U.EditorAssetLibrary.save_loaded_asset(asset, only_if_is_dirty=False), asset.get_path_name()


def material(name, glow=False):
    saved = ROOT / 'unreal/SeaplaneVR/Content/SeaplaneVR/Combat' / (name + '.uasset')
    if saved.is_file():
        return U.load_asset(DEST + '/' + name).get_path_name()
    E = U.MaterialEditingLibrary
    if U.EditorAssetLibrary.does_asset_exist(DEST + '/' + name):
        # Rebuild only this operation's unassigned, unsaved partial material.
        mat = U.load_asset(DEST + '/' + name)
        E.delete_all_material_expressions(mat)
    else:
        mat = U.AssetToolsHelpers.get_asset_tools().create_asset(name, DEST, U.Material, U.MaterialFactoryNew())
    if glow:
        mat.set_editor_property('shading_model', U.MaterialShadingModel.MSM_UNLIT)
        n = E.create_material_expression(mat, U.MaterialExpressionConstant3Vector, -200, 0)
        n.set_editor_property('constant', U.LinearColor(12, 3.5, .35, 1))
        assert E.connect_material_property(n, '', U.MaterialProperty.MP_EMISSIVE_COLOR)
    else:
        base = '/Game/SeaplaneVR/Aircraft/Reference_V1/T_Reference_'
        textures = {}
        for i, kind in enumerate(('Base', 'Normal', 'ORM')):
            node = E.create_material_expression(mat, U.MaterialExpressionTextureSample, -650, i * 220)
            node.set_editor_property('texture', U.load_asset(base + kind))
            node.set_editor_property('sampler_type', U.MaterialSamplerType.SAMPLERTYPE_NORMAL if kind == 'Normal' else U.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR if kind == 'ORM' else U.MaterialSamplerType.SAMPLERTYPE_COLOR)
            textures[kind] = node
        gray = E.create_material_expression(mat, U.MaterialExpressionDesaturation, -420, 0)
        assert E.connect_material_expressions(textures['Base'], 'RGB', gray, '')
        color = E.create_material_expression(mat, U.MaterialExpressionConstant3Vector, -400, -160)
        color.set_editor_property('constant', U.LinearColor(.22, .72, 1.2, 1))
        mult = E.create_material_expression(mat, U.MaterialExpressionMultiply, -160, 0)
        assert E.connect_material_expressions(gray, '', mult, 'A')
        assert E.connect_material_expressions(color, '', mult, 'B')
        assert E.connect_material_property(mult, '', U.MaterialProperty.MP_BASE_COLOR)
        assert E.connect_material_property(textures['Normal'], 'RGB', U.MaterialProperty.MP_NORMAL)
        for pin, prop in [('R', 'AMBIENT_OCCLUSION'), ('G', 'ROUGHNESS'), ('B', 'METALLIC')]:
            assert E.connect_material_property(textures['ORM'], pin, getattr(U.MaterialProperty, 'MP_' + prop))
    errors = E.recompile_material(mat)
    assert errors is not None and not list(errors), str(errors)
    save(mat)
    return mat.get_path_name()


def _main(mode):
    assert Path(U.Paths.project_dir()).resolve() == (ROOT / 'unreal/SeaplaneVR').resolve()
    editor = U.get_editor_subsystem(U.UnrealEditorSubsystem)
    world = editor.get_game_world() if mode in ('PIE_REPORT', 'REVIEW_PLAYER', 'REVIEW_RIVAL') else editor.get_editor_world()
    assert world and 'L_IslandJourney_V1' in world.get_path_name()
    actors = U.GameplayStatics.get_all_actors_of_class(world, U.SeaplaneJourneyAircraft)
    assert len(actors) == 1
    player = actors[0]
    result = dict(mode=mode, map=world.get_path_name(), player=player.get_path_name())
    if mode == 'INSPECT':
        result['parts'] = [dict(name=c.get_name(), mesh=c.static_mesh.get_path_name() if c.static_mesh else None,
                                tags=[str(t) for t in c.component_tags], pose=str(c.get_relative_transform()))
                           for c in player.get_components_by_class(U.StaticMeshComponent)]
        result['game_mode'] = str(world.get_world_settings().get_editor_property('default_game_mode'))
        result['combat_assets'] = list(U.EditorAssetLibrary.list_assets(DEST, True, False))
    elif mode == 'ASSETS':
        result['materials'] = [material('M_Tracer', True), material('M_RivalSurface')]
        if not U.EditorAssetLibrary.does_asset_exist(DEST + '/S_Gunshot'):
            task = U.AssetImportTask()
            task.filename = str(ROOT / 'artifacts/combat/S_Gunshot.wav')
            task.destination_path = DEST
            task.destination_name = 'S_Gunshot'
            task.automated = True
            task.replace_existing = False
            task.save = True
            U.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
            assert len(task.imported_object_paths) == 1
        sound = U.load_asset(DEST + '/S_Gunshot')
        save(sound)
        result['sound'] = sound.get_path_name()
    elif mode in ('PIE_REPORT', 'REVIEW_PLAYER', 'REVIEW_RIVAL'):
        rivals = U.GameplayStatics.get_all_actors_of_class(world, U.SeaplaneRivalAircraft)
        result['rivals'] = [dict(name=r.get_path_name(), position=str(r.get_actor_location()),
                                  state=str(r.get_editor_property('state')), health=r.guns.health,
                                  rounds=r.guns.rounds_fired, parts=len(r.get_components_by_class(U.StaticMeshComponent))) for r in rivals]
        result['player_health'] = player.guns.health
        result['player_rounds'] = player.guns.rounds_fired
        result['explorers'] = len(U.GameplayStatics.get_all_actors_of_class(world, U.VRExplorerCharacter))
        if mode.startswith('REVIEW_'):
            U.GameplayStatics.set_game_paused(world, True)
            subject = rivals[0] if mode == 'REVIEW_RIVAL' else player
            transform = subject.get_actor_transform()
            eye = transform.transform_location(U.Vector(850, -1200, 650))
            target = transform.transform_location(U.Vector(40, 0, 30))
            U.EditorLevelLibrary.set_level_viewport_camera_info(eye, U.MathLibrary.find_look_at_rotation(eye, target))
        else:
            U.GameplayStatics.set_game_paused(world, False)
    elif mode == 'CLOSE':
        assert not U.EditorLoadingAndSavingUtils.get_dirty_content_packages()
        assert not U.EditorLoadingAndSavingUtils.get_dirty_map_packages()
        U.SystemLibrary.execute_console_command(world, 'QUIT_EDITOR')
    directory = ROOT / 'gates/combat'
    directory.mkdir(parents=True, exist_ok=True)
    (directory / (mode.lower() + '.json')).write_text(json.dumps(result, indent=2) + '\n')
    return result


def main(mode):
    try:
        return _main(mode)
    except Exception:
        error = traceback.format_exc()
        (ROOT / 'gates/combat/editor-operation-error.txt').write_text(error)
        return dict(mode=mode, error=error)
