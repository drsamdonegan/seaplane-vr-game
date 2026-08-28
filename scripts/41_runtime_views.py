"""Render six validation views from one base world with one material state.

Unlike ``BC.render_camera``, this script never switches Blender files, geometry,
foliage, object scale/visibility, or material parameters per camera. That is the
point of the runtime single-world proof.
"""

from __future__ import annotations

import argparse
import os
import sys
import time
from pathlib import Path

import bpy

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import blender_common as BC
from params import CAMERAS
from runtime_bundle import write_json


argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
parser = argparse.ArgumentParser()
parser.add_argument("--artifact-dir", type=Path, required=True)
parser.add_argument("--build-id", required=True)
parser.add_argument("--scale", type=float, default=0.22)
parser.add_argument("--samples", type=int, default=16)
args = parser.parse_args(argv)

artifact = args.artifact_dir.resolve()
views_dir = artifact / "contact_sheet" / "views"
views_dir.mkdir(parents=True, exist_ok=True)
camera_names = [f"CAM_REF_{index:02d}_{suffix}" for index, suffix in (
    (1, "EXTERIOR_WIDE"),
    (2, "ARCH_APPROACH"),
    (3, "INTERIOR_UPWARD"),
    (4, "LAGOON_TOPDOWN"),
    (5, "CAVE_PASSAGE"),
    (6, "ISLAND_AERIAL"),
)]

# The base-only bootstrap should already have removed alternate geometry. Assert
# instead of silently hiding a physical-world mismatch.
for forbidden in ("NOEXPORT_SM_Island_Macro_T3", "NOEXPORT_SM_Island_Seabed_T3"):
    if bpy.data.objects.get(forbidden) is not None:
        raise RuntimeError(f"camera-specific geometry present in runtime master: {forbidden}")

# Reference scale/hero objects are not runtime-world content. Camera-only T4
# foliage must not exist in a base-only build. Preview water is deliberately kept
# visible so all six frames show the same world/sea state.
scale_collection = bpy.data.collections.get("REF_SCALE_ONLY")
if scale_collection:
    for ob in scale_collection.objects:
        ob.hide_render = True
if bpy.data.objects.get("NOEXPORT_GN_Veg_T4Foreground") is not None:
    raise RuntimeError("T4 foreground forest present in runtime master")
camera_only_vegetation = [
    ob.name for ob in bpy.data.objects
    if ob.name.startswith(("NOEXPORT_GN_Veg_T3_", "NOEXPORT_T3_"))
]
if camera_only_vegetation:
    raise RuntimeError("camera-specific vegetation present: " + ", ".join(camera_only_vegetation))

BC.setup_render(samples=args.samples)
scene = bpy.context.scene
if scene.render.engine == "BLENDER_EEVEE_NEXT":
    scene.render.image_settings.file_format = "PNG"
times = {}
for camera_name in camera_names:
    camera = bpy.data.objects.get(camera_name)
    if camera is None:
        raise RuntimeError(f"missing validation camera: {camera_name}")
    start = time.time()
    scene.camera = camera
    width, height = camera.get("res_x", 960), camera.get("res_y", 540)
    scene.render.resolution_x = max(4, int(width * args.scale))
    scene.render.resolution_y = max(4, int(height * args.scale))
    scene.render.resolution_percentage = 100
    scene.render.filepath = str(views_dir / f"{camera_name}.png")
    bpy.ops.render.render(write_still=True)
    times[camera_name] = round(time.time() - start, 3)
    print("RUNTIME_VIEW_RENDERED", camera_name, times[camera_name], flush=True)

write_json(artifact / "contact_sheet" / "render_metadata.json", {
    "build_id": args.build_id,
    "world": "base_P_only",
    "camera_specific_geometry": False,
    "camera_specific_visibility": False,
    "camera_specific_materials": False,
    "view_independent_grade": True,
    "samples": args.samples,
    "scale": args.scale,
    "cameras": camera_names,
    "seconds": times,
})
print("RUNTIME_VIEWS_DONE", args.build_id, len(camera_names), flush=True)
