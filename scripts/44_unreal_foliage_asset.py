"""Build reusable photoreal leaf-card trees for the Unreal island.

The existing procedural foliage sources are intentionally lightweight solid
clumps.  These replacements keep similar bounds but use branched trunks and a
dense cloud of alpha-masked photographic leaf cards, which holds up much better
in the reference-matching aerial cameras.

Run with Blender in background mode::

    blender -b --python scripts/44_unreal_foliage_asset.py
"""

from __future__ import annotations

import math
import random
from pathlib import Path

import bpy
from mathutils import Vector


ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "exports" / "fbx"


def reset_scene() -> None:
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    for datablocks in (bpy.data.meshes, bpy.data.curves, bpy.data.materials):
        for block in list(datablocks):
            if block.users == 0:
                datablocks.remove(block)


def material(name: str) -> bpy.types.Material:
    value = bpy.data.materials.get(name)
    return value if value is not None else bpy.data.materials.new(name)


def cone_between(name: str, start: Vector, end: Vector, radius_a: float, radius_b: float):
    delta = end - start
    midpoint = (start + end) * 0.5
    bpy.ops.mesh.primitive_cone_add(
        vertices=12,
        radius1=radius_a,
        radius2=radius_b,
        depth=delta.length,
        location=midpoint,
    )
    obj = bpy.context.object
    obj.name = name
    obj.rotation_mode = "QUATERNION"
    obj.rotation_quaternion = Vector((0.0, 0.0, 1.0)).rotation_difference(delta.normalized())
    obj.data.materials.append(material("M_TropicalTrunk"))
    return obj


def card_basis(rng: random.Random):
    # Most cards face the aerial cameras, while a substantial vertical minority
    # keeps the silhouette full from the oblique and playable viewpoints.
    if rng.random() < 0.66:
        normal = Vector((rng.uniform(-0.35, 0.35), rng.uniform(-0.35, 0.35), 1.0)).normalized()
    else:
        azimuth = rng.uniform(0.0, math.tau)
        normal = Vector((math.cos(azimuth), math.sin(azimuth), rng.uniform(-0.25, 0.45))).normalized()
    helper = Vector((0.0, 0.0, 1.0)) if abs(normal.z) < 0.88 else Vector((1.0, 0.0, 0.0))
    axis_u = helper.cross(normal).normalized()
    axis_v = normal.cross(axis_u).normalized()
    roll = rng.uniform(0.0, math.tau)
    return (
        axis_u * math.cos(roll) + axis_v * math.sin(roll),
        -axis_u * math.sin(roll) + axis_v * math.cos(roll),
    )


def make_leaf_cards(name: str, rng: random.Random, crown_centers, count: int):
    vertices = []
    faces = []
    uvs = []
    for index in range(count):
        center, radii = crown_centers[index % len(crown_centers)]
        # A Gaussian lobe produces natural overlapping crown masses instead of
        # the uniform sphere silhouette of the previous solid-clump meshes.
        position = center + Vector(
            (
                rng.gauss(0.0, radii.x * 0.46),
                rng.gauss(0.0, radii.y * 0.46),
                rng.gauss(0.0, radii.z * 0.40),
            )
        )
        axis_u, axis_v = card_basis(rng)
        half_w = rng.uniform(72.0, 118.0)
        half_h = half_w * rng.uniform(0.78, 1.08)
        base = len(vertices)
        vertices.extend(
            [
                position - axis_u * half_w - axis_v * half_h,
                position + axis_u * half_w - axis_v * half_h,
                position + axis_u * half_w + axis_v * half_h,
                position - axis_u * half_w + axis_v * half_h,
            ]
        )
        faces.append((base, base + 1, base + 2, base + 3))
        uvs.extend(((0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)))

    mesh = bpy.data.meshes.new(name + "_Mesh")
    mesh.from_pydata(vertices, [], faces)
    mesh.update()
    uv_layer = mesh.uv_layers.new(name="UVMap")
    for polygon in mesh.polygons:
        for loop_index, uv in zip(polygon.loop_indices, uvs[polygon.index * 4 : polygon.index * 4 + 4]):
            uv_layer.data[loop_index].uv = uv
        polygon.material_index = 0
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(material("M_TropicalLeaves_Real"))
    return obj


def build_tree(variant: int) -> list[bpy.types.Object]:
    rng = random.Random(7301 + variant * 97)
    height = 610.0 + variant * 32.0
    trunk_top = Vector((rng.uniform(-25, 25), rng.uniform(-25, 25), height * 0.60))
    objects = [cone_between(f"Tree{variant}_Trunk", Vector((0, 0, 0)), trunk_top, 48.0, 19.0)]

    crown_centers = []
    branch_count = 7 + variant
    for branch_index in range(branch_count):
        angle = math.tau * branch_index / branch_count + rng.uniform(-0.28, 0.28)
        distance = rng.uniform(175.0, 300.0)
        endpoint = Vector(
            (
                math.cos(angle) * distance,
                math.sin(angle) * distance,
                rng.uniform(height * 0.62, height * 0.91),
            )
        )
        start = Vector((0.0, 0.0, rng.uniform(height * 0.34, height * 0.58)))
        objects.append(cone_between(f"Tree{variant}_Branch_{branch_index}", start, endpoint, 18.0, 5.0))
        crown_centers.append(
            (
                endpoint + Vector((0.0, 0.0, rng.uniform(20.0, 70.0))),
                Vector((rng.uniform(150.0, 225.0), rng.uniform(145.0, 215.0), rng.uniform(105.0, 175.0))),
            )
        )

    crown_centers.append((Vector((0.0, 0.0, height * 0.88)), Vector((220.0, 210.0, 155.0))))
    objects.append(make_leaf_cards(f"Tree{variant}_Leaves", rng, crown_centers, 280 + variant * 25))
    return objects


def export_tree(variant: int, objects: list[bpy.types.Object]) -> Path:
    bpy.ops.object.select_all(action="DESELECT")
    for obj in objects:
        # The construction constants are authored in centimetres to mirror the
        # Unreal source meshes. FBX uses metres, so bake the conversion here.
        obj.location *= 0.01
        obj.scale = (0.01, 0.01, 0.01)
        obj.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    output = OUT_DIR / f"SM_TropicalTree_Real_{variant:02d}.fbx"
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
    return output


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    outputs = []
    for variant in range(3):
        reset_scene()
        outputs.append(export_tree(variant, build_tree(variant)))
    print("UNREAL_FOLIAGE_ASSETS_DONE")
    for output in outputs:
        print(output)


if __name__ == "__main__":
    main()
