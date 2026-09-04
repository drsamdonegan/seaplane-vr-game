"""Export a single coherent lagoon jetty for the Unreal T3 reference scene."""

from pathlib import Path

import bpy


ROOT = Path(__file__).resolve().parents[1]


def add_box(name, location, dimensions, material):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=location)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = dimensions
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.data.materials.append(material)
    return obj


def main() -> None:
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)

    timber = bpy.data.materials.new("M_Island_Timber")
    timber_dark = bpy.data.materials.new("M_Island_TimberDark")
    pieces = []

    # Blender Y is inverted by the Unreal FBX importer.  This places the shore
    # end near UE (-3000, 800) and sends the deck leftward into the lagoon to
    # UE (-800, 800), matching the aerial references.
    shore_x, water_x, y = -30.0, -8.0, -8.0
    plank_count = 18
    step = (water_x - shore_x) / plank_count
    for index in range(plank_count):
        x = shore_x + (index + 0.5) * step
        plank = add_box(
            f"Jetty_Plank_{index:02d}",
            (x, y, 1.30),
            (step * 0.91, 2.30, 0.18),
            timber,
        )
        pieces.append(plank)

    # Long dark edge beams and three pairs of posts make the jetty read as a
    # real structure in both the top-down and oblique reference views.
    length = water_x - shore_x
    for side in (-1.0, 1.0):
        pieces.append(add_box(
            f"Jetty_Edge_{'L' if side < 0 else 'R'}",
            ((shore_x + water_x) * 0.5, y + side * 1.02, 1.16),
            (length, 0.13, 0.22),
            timber_dark,
        ))
    for station, x in enumerate((-28.0, -19.0, -9.5)):
        for side in (-1.0, 1.0):
            pieces.append(add_box(
                f"Jetty_Post_{station}_{'L' if side < 0 else 'R'}",
                (x, y + side * 1.04, 0.25),
                (0.22, 0.22, 2.55),
                timber_dark,
            ))

    bpy.ops.object.select_all(action="DESELECT")
    for piece in pieces:
        piece.select_set(True)
    bpy.context.view_layer.objects.active = pieces[0]
    bpy.ops.object.join()
    obj = bpy.context.object
    obj.name = "SM_T3_LagoonJetty_v1"
    obj.data.name = obj.name

    # Deterministic UVs are enough for the project timber material's detail map.
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(island_margin=0.02)
    bpy.ops.object.mode_set(mode="OBJECT")

    output = ROOT / "exports" / "fbx" / "SM_T3_LagoonJetty_v1.fbx"
    output.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.export_scene.fbx(
        filepath=str(output),
        use_selection=True,
        object_types={"MESH"},
        apply_unit_scale=True,
        apply_scale_options="FBX_SCALE_NONE",
        add_leaf_bones=False,
        bake_anim=False,
        path_mode="AUTO",
    )
    print("UNREAL_T3_DOCK_DONE", output)


if __name__ == "__main__":
    main()
