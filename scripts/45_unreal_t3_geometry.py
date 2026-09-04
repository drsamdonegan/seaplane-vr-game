"""Export the authored large-lagoon T3 island variant for Unreal/Nanite.

Run against ``blender/Island_T3.blend``.  The source objects are already authored
in metres; Unreal's FBX importer converts them to centimetres.
"""

from pathlib import Path
import math

import bpy


ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "exports" / "fbx"


def add_reference_box_uv(obj: bpy.types.Object, tile_metres: float = 12.0) -> None:
    """Add a stable world-scale UV channel for the reference limestone atlas.

    The authored T3 macro mesh deliberately had no UVs because its Blender
    material used generated coordinates.  Unreal texture samples need a real UV
    channel, so project walls in local XY/Z space and ledges in local XY space.
    Using Z as V on walls preserves the horizontal sediment bands visible in the
    photographic reference.
    """

    mesh = obj.data
    old = mesh.uv_layers.get("ReferenceBoxUV")
    if old is not None:
        mesh.uv_layers.remove(old)
    uv_layer = mesh.uv_layers.new(name="ReferenceBoxUV")
    inv_tile = 1.0 / tile_metres

    for poly in mesh.polygons:
        normal = poly.normal
        top_facing = abs(normal.z) >= 0.68
        x_wall = abs(normal.x) >= abs(normal.y)
        for loop_index in poly.loop_indices:
            co = mesh.vertices[mesh.loops[loop_index].vertex_index].co
            if top_facing:
                uv = (co.x * inv_tile, co.y * inv_tile)
            elif x_wall:
                uv = (co.y * inv_tile, co.z * inv_tile)
            else:
                uv = (co.x * inv_tile, co.z * inv_tile)
            uv_layer.data[loop_index].uv = uv


def export_object(
    object_name: str,
    output_name: str,
    *,
    add_limestone_uv: bool = False,
) -> Path:
    obj = bpy.data.objects.get(object_name)
    if obj is None or obj.type != "MESH":
        raise RuntimeError(f"Missing mesh object: {object_name}")
    if add_limestone_uv:
        add_reference_box_uv(obj)
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    output = OUT_DIR / output_name
    bpy.ops.export_scene.fbx(
        filepath=str(output),
        use_selection=True,
        object_types={"MESH"},
        apply_unit_scale=True,
        apply_scale_options="FBX_SCALE_NONE",
        add_leaf_bones=False,
        bake_anim=False,
        path_mode="AUTO",
        use_tspace=add_limestone_uv,
    )
    return output


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    outputs = (
        export_object(
            "SM_Island_Macro",
            "SM_Island_T3_Reference_Nanite.fbx",
            add_limestone_uv=True,
        ),
        export_object("SM_Island_Seabed", "SM_Island_T3_Seabed.fbx"),
    )
    print("UNREAL_T3_GEOMETRY_DONE")
    for output in outputs:
        print(output)


if __name__ == "__main__":
    main()
