"""Build the pale crescent beach inside the T3 reference lagoon."""

from pathlib import Path
import math

import bpy


ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)

    cx, cy = -2.0 * 0.904, 27.0 * 0.904
    rx, ry = 65.0 * 0.904, 57.0 * 0.904
    rotation = math.radians(-8.0)
    segments = 360
    radial = 12
    start = math.radians(-72.0)
    end = math.radians(34.0)

    vertices = []
    uvs = []
    faces = []
    for j in range(radial + 1):
        t = j / radial
        for i in range(segments + 1):
            q = i / segments
            angle = start + (end - start) * q
            # Collapse the inner shoreline into the outer rim at both ends.  This
            # avoids the obviously man-made, square cuts of a constant-width arc
            # and gives the beach the feathered crescent silhouette in the refs.
            width_factor = math.sin(math.pi * q) ** 0.62
            # Keep the cliff-side rim fixed while pushing the waterline farther
            # into the lagoon.  The earlier 0.34 depth photographed as a narrow
            # spear; the references show a broad, softly tapered pebble crescent.
            scale = 1.02 - 0.70 * (1.0 - t) * width_factor
            scallop = (0.012 * math.sin(angle * 17.0)
                       + 0.008 * math.sin(angle * 39.0 + 0.8))
            local_x = rx * (scale + scallop * (0.25 + t)) * math.cos(angle)
            local_y = ry * (scale + scallop * (0.25 + t)) * math.sin(angle)
            x = cx + local_x * math.cos(rotation) - local_y * math.sin(rotation)
            y = cy + local_x * math.sin(rotation) + local_y * math.cos(rotation)
            z = 0.18 + 1.15 * (t ** 1.4) + 0.05 * math.sin(angle * 23.0 + t * 8.0)
            vertices.append((x, y, z))
            uvs.append((q * 7.0, t * 2.2))

    row = segments + 1
    for j in range(radial):
        for i in range(segments):
            a = j * row + i
            faces.append((a, a + 1, a + row + 1, a + row))

    mesh = bpy.data.meshes.new("SM_T3_PebbleBeach_Crescent_v4")
    mesh.from_pydata(vertices, (), faces)
    mesh.update()
    uv_layer = mesh.uv_layers.new(name="BeachUV")
    for poly in mesh.polygons:
        for loop_index in poly.loop_indices:
            vi = mesh.loops[loop_index].vertex_index
            uv_layer.data[loop_index].uv = uvs[vi]
    mesh.materials.append(bpy.data.materials.new("M_Island_PebbleBeach"))

    obj = bpy.data.objects.new("SM_T3_PebbleBeach_Crescent_v4", mesh)
    bpy.context.collection.objects.link(obj)
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj

    output = ROOT / "exports" / "fbx" / "SM_T3_PebbleBeach_Crescent_v4.fbx"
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
    print("UNREAL_T3_BEACH_DONE", output)


if __name__ == "__main__":
    main()
