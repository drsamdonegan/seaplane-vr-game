"""Build the small beach landmarks visible in the locked cove references.

The pier, tent and umbrella are intentionally lightweight procedural meshes. The
runtime exporter packages them separately from the island and authors intentional
query/safety collision for the pier; decorative props remain non-colliding.

blender -b blender/Island_Master.blend --python scripts/17_lagoon_props.py -- [--save]
"""
import argparse
import math
import os
import sys

import bpy

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import blender_common as BC

ROOT = BC.ROOT
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--save", action="store_true")
A = ap.parse_args(argv)


def material(name, colour, roughness=0.8):
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*colour, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    return mat


def relink(ob, collection):
    for old in list(ob.users_collection):
        old.objects.unlink(ob)
    collection.objects.link(ob)
    return ob


def box(name, location, dimensions, mat, yaw=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=location,
                                    rotation=(0.0, 0.0, yaw))
    ob = bpy.context.object
    ob.name = name
    ob.dimensions = dimensions
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    ob.data.materials.append(mat)
    return ob


def build_pier(dst, timber, timber_dark):
    # T4 projection: shore (.50,.36) -> water (.46,.46). The deck sits just above
    # the 1.2 m dry-beach back and continues over the lagoon surface.
    shore = (5.2, 44.0)
    water = (0.0, 33.9)
    dx, dy = water[0] - shore[0], water[1] - shore[1]
    length = math.hypot(dx, dy)
    ux, uy = dx / length, dy / length
    yaw = math.atan2(dy, dx) - math.pi * 0.5  # local Y follows the pier
    planks = 14
    for i in range(planks):
        t = (i + 0.5) / planks
        x, y = shore[0] + dx*t, shore[1] + dy*t
        ob = box(f"SM_Pier_Plank_{i:02d}", (x, y, 1.34),
                 (1.55, length/planks*0.90, 0.13), timber, yaw)
        relink(ob, dst)
    # Four paired supports make the structure legible from water level as well as
    # from above; all remain below the deck and do not widen its aerial footprint.
    px, py = -uy*0.58, ux*0.58
    for j, t in enumerate((0.12, 0.38, 0.64, 0.90)):
        cx, cy = shore[0] + dx*t, shore[1] + dy*t
        for side in (-1.0, 1.0):
            bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.085, depth=2.7,
                location=(cx + px*side, cy + py*side, 0.02))
            ob = bpy.context.object
            ob.name = f"SM_Pier_Post_{j:02d}_{'L' if side < 0 else 'R'}"
            ob.data.materials.append(timber_dark)
            relink(ob, dst)


def build_tent(dst, canvas, opening):
    w, length, h = 3.2, 2.5, 2.25
    verts = [(-w/2, -length/2, 0), (w/2, -length/2, 0), (0, -length/2, h),
             (-w/2,  length/2, 0), (w/2,  length/2, 0), (0,  length/2, h)]
    # Two roof sheets and a closed rear; the entrance is a separate dark triangle.
    faces = [(0, 3, 5, 2), (1, 2, 5, 4), (3, 4, 5)]
    me = bpy.data.meshes.new("SM_BeachTent")
    me.from_pydata(verts, [], faces)
    me.materials.append(canvas)
    ob = bpy.data.objects.new("SM_BeachTent", me)
    dst.objects.link(ob)
    ob.location = (24.5, 44.0, 1.18)
    ob.rotation_euler[2] = math.radians(-20.0)

    me2 = bpy.data.meshes.new("SM_BeachTent_Entrance")
    me2.from_pydata([(-w*0.38, -length/2-0.018, 0.05),
                     ( w*0.38, -length/2-0.018, 0.05),
                     (0.0, -length/2-0.018, h*0.82)], [], [(0, 1, 2)])
    me2.materials.append(opening)
    ent = bpy.data.objects.new("SM_BeachTent_Entrance", me2)
    dst.objects.link(ent)
    ent.location = ob.location
    ent.rotation_euler[2] = ob.rotation_euler[2]


def build_umbrella(dst, pole_mat, canopy_mat):
    base = (32.3, 37.7, 1.32)
    bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=0.045, depth=2.5,
        location=(base[0], base[1], base[2] + 1.25))
    pole = bpy.context.object
    pole.name = "SM_BeachUmbrella_Pole"
    pole.data.materials.append(pole_mat)
    relink(pole, dst)
    bpy.ops.mesh.primitive_cone_add(vertices=20, radius1=1.22, radius2=0.10,
        depth=0.25, location=(base[0], base[1], base[2] + 2.46))
    canopy = bpy.context.object
    canopy.name = "SM_BeachUmbrella_Canopy"
    canopy.data.materials.append(canopy_mat)
    relink(canopy, dst)


def main():
    BC.ensure_collections()
    BC.clear_collection("10_LAGOON_PROPS")
    dst = BC.coll("10_LAGOON_PROPS")
    timber = material("MAT_Pier_Timber", (0.25, 0.14, 0.065), 0.86)
    timber_dark = material("MAT_Pier_Post", (0.105, 0.063, 0.035), 0.92)
    canvas = material("MAT_Tent_Canvas", (0.67, 0.50, 0.27), 0.94)
    opening = material("MAT_Tent_Opening", (0.055, 0.042, 0.029), 1.0)
    metal = material("MAT_Umbrella_Pole", (0.18, 0.17, 0.15), 0.58)
    canopy = material("MAT_Umbrella_Canopy", (0.28, 0.27, 0.24), 0.92)
    build_pier(dst, timber, timber_dark)
    build_tent(dst, canvas, opening)
    build_umbrella(dst, metal, canopy)
    if A.save:
        BC.save_blend(os.path.join(ROOT, "blender", "Island_Master.blend"))
    print("LAGOON_PROPS_DONE", len(dst.objects), flush=True)


if __name__ == "__main__":
    main()
