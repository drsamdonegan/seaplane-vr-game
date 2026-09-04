"""Build the game-ready S.21 from primitives (GAME-RUNBOOK P0.G1; decision D-G6).

    blender -b --python scripts/aircraft/build_s21.py -- scripts/aircraft/s21_params.json exports/aircraft/S21_L0.fbx

Pass 0 = boxes and cylinders at the true dimensions, but the TOPOLOGY is final: every part a
game needs is its own named object with its origin where the game needs it --
  hinged surfaces (AileronL/R, Elevator, Rudder) have their origin ON the hinge line,
  PropHub's origin is the hub with the spin axis along local +X,
  SOCKET_* empties become static-mesh sockets, PROBE_* empties are the buoyancy points,
  UCX_* boxes become simple collision on import (FBX convention).
Nothing here is random. The same JSON always gives the same FBX. Pass 1 replaces the shapes
(lofted hull, aerofoil wing, struts) inside the same object names.
"""
import json
import math
import os
import sys

import bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
if len(argv) < 2:
    raise SystemExit("usage: build_s21.py -- <s21_params.json> <out.fbx>")
P = json.load(open(argv[0]))
OUT = os.path.abspath(argv[1])
os.makedirs(os.path.dirname(OUT), exist_ok=True)

# ---------------------------------------------------------------- scene
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = "METRIC"
scene.unit_settings.scale_length = 1.0

root = bpy.data.objects.new("S21_Root", None)
scene.collection.objects.link(root)

mat_paint = bpy.data.materials.new("M_S21_Paint")
mat_paint.diffuse_color = (*P["paint_rgb"], 1.0)
mat_metal = bpy.data.materials.new("M_S21_Metal"); mat_metal.diffuse_color = (0.35, 0.36, 0.38, 1.0)
mat_wood = bpy.data.materials.new("M_S21_Wood");   mat_wood.diffuse_color = (0.42, 0.27, 0.13, 1.0)
mat_glass = bpy.data.materials.new("M_S21_Glass"); mat_glass.diffuse_color = (0.7, 0.85, 0.95, 0.3)

MADE = []


def box(name, size, origin, mat=mat_paint, parent=root, offset=(0, 0, 0)):
    """A cuboid `size` (x,y,z) whose OBJECT ORIGIN is at `origin`; the geometry is centred at
    origin+offset. Hinges use offset so the mesh sits behind its own pivot."""
    mesh = bpy.data.meshes.new(name)
    sx, sy, sz = [s / 2.0 for s in size]
    ox, oy, oz = offset
    verts = [Vector((ox + x, oy + y, oz + z)) for x in (-sx, sx) for y in (-sy, sy) for z in (-sz, sz)]
    faces = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    ob = bpy.data.objects.new(name, mesh)
    ob.location = Vector(origin)
    ob.parent = parent
    if mat is not None:
        ob.data.materials.append(mat)
    scene.collection.objects.link(ob)
    MADE.append(name)
    return ob


def cylinder(name, radius, length, origin, axis="x", mat=mat_metal, segments=16, parent=root):
    mesh = bpy.data.meshes.new(name)
    verts, faces = [], []
    h = length / 2.0
    for end in (-h, h):
        for i in range(segments):
            a = 2.0 * math.pi * i / segments
            c, s = radius * math.cos(a), radius * math.sin(a)
            v = {"x": (end, c, s), "y": (c, end, s), "z": (c, s, end)}[axis]
            verts.append(Vector(v))
    for i in range(segments):
        j = (i + 1) % segments
        faces.append((i, j, segments + j, segments + i))
    faces.append(tuple(range(segments - 1, -1, -1)))
    faces.append(tuple(range(segments, 2 * segments)))
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    ob = bpy.data.objects.new(name, mesh)
    ob.location = Vector(origin)
    ob.parent = parent
    ob.data.materials.append(mat)
    scene.collection.objects.link(ob)
    MADE.append(name)
    return ob


def empty(name, origin, parent=root):
    ob = bpy.data.objects.new(name, None)
    ob.empty_display_type = "PLAIN_AXES"
    ob.empty_display_size = 0.15
    ob.location = Vector(origin)
    ob.parent = parent
    scene.collection.objects.link(ob)
    MADE.append(name)
    return ob


# ---------------------------------------------------------------- hull
H = P["hull"]
hull_z = H["keel_z_m"] + H["height_m"] / 2.0
box("Hull", (H["length_m"], H["width_m"], H["height_m"]), (0.0, 0.0, hull_z), mat_wood)
# the open cockpit: a darker inset block standing proud of the deck marks the opening in Pass 0
C = P["cockpit"]
box("CockpitWell", (C["opening_length_m"], C["opening_width_m"], 0.05),
    (C["seat_m"][0] + 0.3, 0.0, H["keel_z_m"] + H["height_m"] + 0.025), mat_metal)
box("Seat", (0.45, 0.45, 0.08), tuple(C["seat_m"]), mat_wood)
box("Panel", (0.06, 0.6, 0.3), tuple(C["panel_m"]), mat_metal)
box("Stick", (0.04, 0.04, 0.45), (C["stick_m"][0], C["stick_m"][1], C["stick_m"][2] + 0.225), mat_metal)
box("Throttle", (0.15, 0.04, 0.1), tuple(C["throttle_m"]), mat_metal)
box("Windscreen", (0.03, 0.7, 0.35), tuple(C["windscreen_m"]), mat_glass)

# ---------------------------------------------------------------- wing (parasol) and struts
W = P["wing"]
span, chord = P["span_m"], W["chord_m"]
box("Wing", (chord, span, W["thickness_m"]), (W["x_m"], 0.0, W["z_m"]))
S = P["struts"]
for side, sgn in (("L", 1.0), ("R", -1.0)):
    for i, sx in enumerate(S["x_m"]):
        top = W["z_m"] - W["thickness_m"] / 2.0
        bottom = H["keel_z_m"] + H["height_m"]
        cylinder("Strut%s%d" % (side, i + 1), S["radius_m"], top - bottom,
                 (sx, sgn * S["y_m"], (top + bottom) / 2.0), axis="z")

# control surfaces: origin on the hinge line (trailing edge of the fixed surface), mesh behind it
CT = P["control"]
ail_span = span / 2.0 * CT["aileron_span_frac"]
ail_chord = chord * CT["aileron_chord_frac"]
hinge_x = W["x_m"] - chord / 2.0 + ail_chord          # trailing edge of the fixed part
for side, sgn in (("L", 1.0), ("R", -1.0)):
    yc = sgn * (span / 2.0 - ail_span / 2.0)
    box("Aileron" + side, (ail_chord, ail_span, W["thickness_m"] * 0.7), (hinge_x, yc, W["z_m"]),
        offset=(-ail_chord / 2.0, 0.0, 0.0))

# ---------------------------------------------------------------- engine nacelle and propeller
E = P["engine"]
cylinder("Nacelle", E["radius_m"], E["length_m"], (E["x_m"], 0.0, E["z_m"]), axis="x", mat=mat_metal, segments=20)
cylinder("Pylon", 0.12, E["z_m"] - W["z_m"] - E["radius_m"] + 0.05,
         (E["x_m"], 0.0, (W["z_m"] + E["z_m"] - E["radius_m"]) / 2.0), axis="z")
PR = P["prop"]
prop = cylinder("PropHub", PR["hub_radius_m"], 0.25, (PR["x_m"], 0.0, PR["z_m"]), axis="x", mat=mat_metal)
# the disc as a child of the hub so it spins with it; zero-ish thickness is deliberate (a blur disc)
disc = cylinder("PropDisc", PR["diameter_m"] / 2.0, PR["disc_thickness_m"], (0.0, 0.0, 0.0),
                axis="x", mat=mat_glass, segments=32, parent=prop)
disc.location = Vector((-0.1, 0.0, 0.0))

# ---------------------------------------------------------------- floats
F = P["floats"]
for side, sgn in (("L", 1.0), ("R", -1.0)):
    box("Float" + side, (F["length_m"], F["width_m"], F["height_m"]), (F["x_m"], sgn * F["y_m"], F["z_m"]))
    cylinder("FloatStrut" + side, 0.03, W["z_m"] - F["z_m"] - F["height_m"] / 2.0,
             (F["x_m"], sgn * F["y_m"], (W["z_m"] + F["z_m"]) / 2.0), axis="z")

# ---------------------------------------------------------------- tail with hinged surfaces
T = P["tail"]
fin_fixed = T["fin_chord_m"] * (1.0 - CT["rudder_chord_frac"])
rud_chord = T["fin_chord_m"] * CT["rudder_chord_frac"]
fin_z = H["keel_z_m"] + H["height_m"] + T["fin_height_m"] / 2.0
box("Fin", (fin_fixed, 0.08, T["fin_height_m"]), (T["fin_x_m"] + rud_chord / 2.0, 0.0, fin_z))
# hinge = the fin's trailing edge
box("Rudder", (rud_chord, 0.06, T["fin_height_m"] * 0.9),
    (T["fin_x_m"] + rud_chord / 2.0 - fin_fixed / 2.0, 0.0, fin_z),
    offset=(-rud_chord / 2.0, 0.0, 0.0))
stab_fixed = T["stab_chord_m"] * (1.0 - CT["elevator_chord_frac"])
elev_chord = T["stab_chord_m"] * CT["elevator_chord_frac"]
box("Stabiliser", (stab_fixed, T["stab_span_m"], 0.08), (T["stab_x_m"] + elev_chord / 2.0, 0.0, T["stab_z_m"]))
box("Elevator", (elev_chord, T["stab_span_m"] * 0.95, 0.06),
    (T["stab_x_m"] + elev_chord / 2.0 - stab_fixed / 2.0, 0.0, T["stab_z_m"]),
    offset=(-elev_chord / 2.0, 0.0, 0.0))

# ---------------------------------------------------------------- sockets, probes, collision
for name, pos in P["sockets"].items():
    empty(name, tuple(pos))
box("UCX_Hull", (H["length_m"], H["width_m"], H["height_m"]), (0.0, 0.0, hull_z), None)
box("UCX_Wing", (chord, span, W["thickness_m"]), (W["x_m"], 0.0, W["z_m"]), None)
box("UCX_FloatL", (F["length_m"], F["width_m"], F["height_m"]), (F["x_m"], F["y_m"], F["z_m"]), None)
box("UCX_FloatR", (F["length_m"], F["width_m"], F["height_m"]), (F["x_m"], -F["y_m"], F["z_m"]), None)
box("UCX_Nacelle", (E["length_m"], E["radius_m"] * 2, E["radius_m"] * 2), (E["x_m"], 0.0, E["z_m"]), None)

# ---------------------------------------------------------------- report and export
# matrix_world is identity until the depsgraph runs; without this the bounds are local extents
bpy.context.view_layer.update()
# bounds over the render parts (UCX_ excluded) in metres -- the import gate compares these
xs, ys, zs = [], [], []
origins = {}
for ob in bpy.data.objects:
    origins[ob.name] = [round(c, 4) for c in ob.matrix_world.translation]
    if ob.type != "MESH" or ob.name.startswith("UCX_"):
        continue
    for v in ob.data.vertices:
        w = ob.matrix_world @ v.co
        xs.append(w.x); ys.append(w.y); zs.append(w.z)
report = {
    "objects": sorted(MADE),
    # every part's pivot in aircraft space (metres). The actor attaches each part's component at
    # this offset; hinged parts rotate about it. Sockets are entries here, not FBX sockets.
    "origins_m": origins,
    "bounds_m": {"x": [round(min(xs), 3), round(max(xs), 3)], "y": [round(min(ys), 3), round(max(ys), 3)],
                 "z": [round(min(zs), 3), round(max(zs), 3)]},
    "span_m": round(max(ys) - min(ys), 3), "length_m": round(max(xs) - min(xs), 3),
    "required": ["Hull", "Wing", "PropHub", "AileronL", "AileronR", "Elevator", "Rudder", "FloatL", "FloatR",
                 "Seat", "Panel", "Stick", "Throttle", "Windscreen", "SOCKET_Seat", "SOCKET_Prop",
                 "SOCKET_Stick", "SOCKET_Throttle", "PROBE_Bow", "PROBE_Stern", "PROBE_FloatL", "PROBE_FloatR",
                 "UCX_Hull", "UCX_Wing", "UCX_FloatL", "UCX_FloatR"],
}
report["missing"] = [n for n in report["required"] if n not in MADE]
with open(os.path.splitext(OUT)[0] + ".json", "w") as fh:
    json.dump(report, fh, indent=1)

bpy.ops.object.select_all(action="SELECT")
bpy.ops.export_scene.fbx(
    filepath=OUT, use_selection=True, apply_unit_scale=True, apply_scale_options="FBX_SCALE_ALL",
    axis_forward="X", axis_up="Z", object_types={"EMPTY", "MESH"}, mesh_smooth_type="OFF",
    use_mesh_modifiers=True, add_leaf_bones=False, bake_anim=False, path_mode="AUTO")
print("S21_BUILD_DONE objects=%d span=%.3f length=%.3f missing=%s -> %s"
      % (len(MADE), report["span_m"], report["length_m"], report["missing"], OUT))
