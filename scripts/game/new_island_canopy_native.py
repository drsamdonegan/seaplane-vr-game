"""Read-only inspection of existing native foliage for the island_02 wooded-rim pass."""
from pathlib import Path
import json
import os
import re
import traceback

ROOT = Path(__file__).resolve().parents[2]


def main(N, mode, run_id):
    if mode.startswith('REPROJECT21_'):
        return N.module('new_island_canopy_reprojection_v21_native').main(N,mode[12:],run_id)
    if mode.startswith('REPROJECT_'):
        return N.module('new_island_canopy_reprojection_native').main(N,mode[10:],run_id)
    if mode.startswith('PILOT_'):
        return N.module('new_island_canopy_pilot_native').main(N,mode[6:],run_id)
    if mode in ('PREFLIGHT','PLACE','CHECK','SAVE','AUDIT'):
        return N.module('new_island_canopy_placement').main(N,mode,run_id)
    if mode != 'INSPECT' or not re.fullmatch(r'[a-z0-9-]{1,70}', run_id):
        raise ValueError('Declared read-only canopy inspection required')
    out = Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id
    out.mkdir(parents=True, exist_ok=False)
    record = dict(mode='CANOPY_INSPECT', pid=os.getpid(), result='FAIL', script_sha256=N.sha(Path(__file__)))
    try:
        U = N.U
        N.clean_world()
        p = json.loads((ROOT/'scripts/game/new_island_massing_v5.json').read_text())
        preserved, _ = N.preserve_home(p, True)
        meshes, groups = {}, []
        sub = U.get_editor_subsystem(U.StaticMeshEditorSubsystem)
        for actor in U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors():
            for c in actor.get_components_by_class(U.HierarchicalInstancedStaticMeshComponent):
                mesh = c.static_mesh
                if not mesh:
                    continue
                row = N.mesh_record(c)
                row.update(actor=actor.get_path_name(), actor_class=actor.get_class().get_path_name(),
                           instances=c.get_instance_count(), cull_distances=list(c.get_cull_distances()),
                           forced_lod_model=c.get_editor_property('forced_lod_model'))
                groups.append(row)
                if mesh.get_path_name() in meshes:
                    continue
                box = mesh.get_bounding_box()
                meshes[mesh.get_path_name()] = dict(
                    triangles=[mesh.get_num_triangles(i) for i in range(mesh.get_num_lods())],
                    screen_sizes=list(sub.get_lod_screen_sizes(mesh)),
                    bounds_cm=[N.xyz(box.min), N.xyz(box.max)],
                    slots=[str(s.get_editor_property('material_slot_name')) for s in mesh.get_editor_property('static_materials')],
                    default_materials=[mesh.get_material(i).get_path_name() if mesh.get_material(i) else None
                                       for i in range(len(mesh.get_editor_property('static_materials')))])
        N.write(out/'meshes.json', meshes)
        N.write(out/'groups.json', groups)
        N.clean_world()
        after, _ = N.preserve_home(p, True)
        record.update(result='CANOPY_INSPECT_PASS', preservation=after,
                      prototypes=len(meshes), groups=len(groups), instances=sum(g['instances'] for g in groups),
                      scope='Existing native assets and bindings inspected only; no new island vegetation placed')
        N.write(out/'result.json', record)
        return json.dumps(record)
    except Exception:
        record['error'] = traceback.format_exc()
        N.write(out/'result.json', record)
        raise
