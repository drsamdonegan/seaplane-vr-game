"""Reuse the saved limestone/litter material on the exposed rear ridge."""
import unreal as U


def inspect(p, S, F):
    E = U.MaterialEditingLibrary
    paths = [next(iter(p['input_material_mapping'])), p['destination'] + '/MI_PlateauLimestone']
    rows = []
    for path in paths:
        instance = U.load_asset(path)
        S.require(isinstance(instance, U.MaterialInstanceConstant), 'Existing saved material instance')
        parent = instance.get_editor_property('parent')
        nodes = E.get_material_expressions(parent)
        custom = {str(n.get_editor_property('description')): str(n.get_editor_property('code'))
                  for n in nodes if isinstance(n, U.MaterialExpressionCustom)}
        textures = sorted({n.get_editor_property('texture').get_path_name()
                           for n in nodes if isinstance(n, U.MaterialExpressionTextureSample)
                           and n.get_editor_property('texture')})
        S.require(not parent.get_editor_property('tangent_space_normal'), 'World-space normals retained')
        rows.append(dict(instance=instance.get_path_name(), parent=parent.get_path_name(),
                         custom=custom, textures=textures))
    for description in ['Ground coverage, tint and tile breakup', 'Physical 230cm XY mapping']:
        S.require(rows[0]['custom'].get(description) and
                  rows[0]['custom'][description] == rows[1]['custom'].get(description),
                  'Identical existing forest litter coverage and physical scale: ' + description)
    litter = [path for path in rows[0]['textures'] if '/ForestFloor_V1/' in path]
    S.require(len(litter) == 3 and set(litter) <= set(rows[1]['textures']), 'Same three forest litter textures')
    S.require('Pale stone and broad weathering' in rows[1]['custom'], 'Reviewed limestone branch')
    return dict(materials=rows, scope='Read-only validation of existing compiled material; no asset edits.')


def main(p, S, F):
    result = inspect(p, S, F)
    result['reused_existing_material'] = True
    return result
