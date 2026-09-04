"""Build broken outer-coast surf ribbons for the Unreal T3 reference island.

Run with Blender in background mode.  The mesh follows the exact analytic T3
coastline, stays just above the ocean surface, and leaves the entrance channel
open.  Three irregular ribbons read as separate breaker/swash lines instead of
one artificial white outline.
"""

from pathlib import Path
import math
import sys

import bpy
import numpy as np


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts" / "lib"))

import island_field as IF  # noqa: E402
from params import SEED, t3_variant_params  # noqa: E402


P = t3_variant_params()


def coastline_radii(theta: np.ndarray) -> np.ndarray:
    cx, cy = P["outer_centre"]
    probes = np.linspace(35.0, max(P["outer_radii"]) * 1.55, 520)
    x = cx + np.cos(theta)[:, None] * probes[None, :]
    y = cy + np.sin(theta)[:, None] * probes[None, :]
    field = IF.outer_plan(x.ravel(), y.ravel(), P, SEED).reshape(x.shape)
    crossed = field > 0.0
    idx = np.argmax(crossed, axis=1)
    idx = np.maximum(idx, 1)
    return probes[idx]


def include_segment(theta: float, band: int) -> bool:
    deg = math.degrees(math.atan2(math.sin(theta), math.cos(theta)))
    if -118.0 < deg < -66.0:  # open lagoon/channel mouth
        return False
    wave = (math.sin(theta * (9.0 + band * 2.0) + band * 1.7)
            + 0.55 * math.sin(theta * 23.0 - band * 0.9))
    thresholds = (-1.15, -0.25, 0.35)
    return wave > thresholds[band]


def build() -> bpy.types.Object:
    count = 960
    theta = np.linspace(0.0, math.tau, count, endpoint=False)
    radius = coastline_radii(theta)
    cx, cy = P["outer_centre"]
    plan_scale = P["plan_scale"]

    vertices = []
    uvs = []
    faces = []
    # The marching-cubes cliff foot expands beyond the analytic top outline.
    # Put the visible breakers across the shallow shelf, not under that overhang.
    # Keep each breaker thin.  Wider ribbons read as an opaque circular shelf
    # from the aerial camera instead of the narrow lace edge in the references.
    bands = ((7.0, 10.5), (13.5, 16.5), (20.0, 22.8))
    for band, (inner, outer) in enumerate(bands):
        base = len(vertices)
        for i, angle in enumerate(theta):
            wobble = (0.65 * math.sin(angle * 17.0 + band)
                      + 0.35 * math.sin(angle * 41.0 - band * 0.7))
            width_scale = 0.78 + 0.22 * math.sin(angle * 13.0 + band * 2.1)
            for side, offset in enumerate((inner + wobble, outer * width_scale + wobble)):
                rr = radius[i] + offset
                vertices.append(((cx + math.cos(angle) * rr) * plan_scale,
                                 (cy + math.sin(angle) * rr) * plan_scale,
                                 0.20 + band * 0.035))
                uvs.append((i / count * 26.0 + band * 0.37,
                            float(side) + band * 0.19))
        for i, angle in enumerate(theta):
            j = (i + 1) % count
            if include_segment(angle, band) and include_segment(theta[j], band):
                a = base + i * 2
                b = base + j * 2
                faces.append((a, a + 1, b + 1, b))

    mesh = bpy.data.meshes.new("SM_T3_SurfFoam_Ribbons_v5")
    mesh.from_pydata(vertices, (), faces)
    mesh.update()
    uv_layer = mesh.uv_layers.new(name="SurfFoamUV")
    for poly in mesh.polygons:
        for loop_index in poly.loop_indices:
            vi = mesh.loops[loop_index].vertex_index
            uv_layer.data[loop_index].uv = uvs[vi]
    mesh.materials.append(bpy.data.materials.new("M_Island_SurfFoam"))
    obj = bpy.data.objects.new("SM_T3_SurfFoam_Ribbons_v5", mesh)
    bpy.context.collection.objects.link(obj)
    return obj


def main() -> None:
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    obj = build()
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    output = ROOT / "exports" / "fbx" / "SM_T3_SurfFoam_Ribbons_v5.fbx"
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
    print("UNREAL_T3_SURF_DONE", output)


if __name__ == "__main__":
    main()
