"""Phase 11: bake material swatches + export the material parameter set for Unreal.

Blender's procedural node graphs do not survive FBX, so the transfer package carries
(a) baked reference swatches of every surface family and (b) the exact numeric
parameters needed to rebuild the material in Unreal.

blender -b blender/Island_Master.blend --python scripts/14_textures.py -- [--size 1024]
"""
import bpy, os, sys, json, math, argparse
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import blender_common as BC
from params import P

ROOT = BC.ROOT
argv = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--size", type=int, default=1024)
ap.add_argument("--patch", type=float, default=16.0)
A = ap.parse_args(argv)

OUT = os.path.join(ROOT, "textures/baked")
UOUT = os.path.join(ROOT, "exports/textures")
for d in (OUT, UOUT): os.makedirs(d, exist_ok=True)

PASSES = [("BaseColor", 'DIFFUSE'), ("Roughness", 'ROUGHNESS'), ("Normal", 'NORMAL')]
SURFACES = [("Limestone", "MAT_Limestone_Layered", (0.0, 12.0, 14.0)),
            ("SandSeabed", "MAT_Sand_Seabed", (14.0, 40.0, 3.0))]


def bake_swatch(label, matname, centre):
    mat = bpy.data.materials.get(matname)
    if mat is None:
        print("missing material", matname); return []
    bpy.ops.mesh.primitive_plane_add(size=A.patch, location=centre)
    pl = bpy.context.active_object
    pl.name = f"NOEXPORT_Bake_{label}"
    pl.rotation_euler = (math.radians(90), 0, 0)     # face the camera, sample a vertical slice
    pl.data.materials.clear(); pl.data.materials.append(mat)
    if not pl.data.uv_layers: pl.data.uv_layers.new()
    made = []
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.samples = 32
    sc.cycles.bake_type = 'DIFFUSE'
    for name, btype in PASSES:
        img = bpy.data.images.new(f"T_{label}_{name}", A.size, A.size,
                                  alpha=False, float_buffer=False,
                                  is_data=(name != "BaseColor"))
        nt = mat.node_tree
        tex = nt.nodes.new("ShaderNodeTexImage")
        tex.image = img
        nt.nodes.active = tex
        try:
            sc.cycles.bake_type = btype
            if btype == 'DIFFUSE':
                sc.render.bake.use_pass_direct = False
                sc.render.bake.use_pass_indirect = False
                sc.render.bake.use_pass_color = True
            bpy.ops.object.select_all(action='DESELECT')
            pl.select_set(True); bpy.context.view_layer.objects.active = pl
            bpy.ops.object.bake(type=btype, use_clear=True, margin=8)
            p = os.path.join(OUT, f"T_{label}_{name}.png")
            img.filepath_raw = p; img.file_format = 'PNG'; img.save()
            up = os.path.join(UOUT, f"T_{label}_{name}.png")
            img.filepath_raw = up; img.save()
            made.append(os.path.relpath(p, ROOT))
            print(f"  baked {label}/{name}", flush=True)
        except Exception as e:
            print(f"  bake FAILED {label}/{name}: {str(e)[:140]}", flush=True)
        finally:
            nt.nodes.remove(tex)
    bpy.data.objects.remove(pl, do_unlink=True)
    return made


def material_spec():
    """Everything Unreal needs to rebuild the surfaces without the Blender graph."""
    return {
        "convention": {
            "vertex_colors": {"R": "geological / alternate rock bed blend",
                              "G": "moss & plant hold",
                              "B": "wetness / waterline influence",
                              "A": "sand & sediment accumulation"},
            "projection": "TRIPLANAR / world-aligned. The marching-cubes meshes carry a "
                          "Smart-UV lightmap channel only; do NOT drive the surface "
                          "material from UV0.",
            "units": "metres (Blender). Multiply by 100 for Unreal centimetres."},
        "limestone": {
            "base_lit_linear": [0.455, 0.402, 0.298],
            "base_bed_linear": [0.250, 0.222, 0.170],
            "base_warm_linear": [0.520, 0.452, 0.322],
            "base_alt_linear": [0.300, 0.280, 0.228],
            "bed_period_m": round(P["strata_period"]*P["height_scale"], 3),
            "bed_thickness_jitter": 0.34,
            "bed_dip": list(P["strata_tilt"]),
            "bed_warp_amplitude_m": round(P["strata_warp_amp"]*P["height_scale"], 3),
            "bed_warp_frequency": P["strata_warp_freq"],
            "fracture_amplitude_m": round(P["fracture_amp"]*P["plan_scale"], 3),
            "fracture_frequency": P["fracture_freq"],
            "roughness_dry": 0.80, "roughness_wet": 0.26,
            "wet_albedo_multiplier": [0.50, 0.52, 0.55],
            "moss_color_linear": [0.030, 0.112, 0.022],
            "macro_variation_frequency": 0.045,
            "micro_detail_frequency": 26.0,
            "fracture_voronoi_scale": 3.2},
        "sand": {"dry_linear": [0.615, 0.545, 0.392],
                 "damp_linear": [0.300, 0.268, 0.205],
                 "deep_seabed_linear": [0.0035, 0.0946, 0.1619],
                 "roughness_dry": 0.86, "roughness_wet": 0.44,
                 "ripple_frequency": 9.0},
        "foliage": {"canopy_light_linear": [0.095, 0.275, 0.048],
                    "canopy_mid_linear": [0.058, 0.196, 0.034],
                    "canopy_dark_linear": [0.030, 0.112, 0.022],
                    "palm_leaf_linear": [0.086, 0.252, 0.046],
                    "bark_linear": [0.052, 0.040, 0.030],
                    "translucency_weight": 0.22,
                    "note": "two-sided, subsurface/translucency on; a plain opaque leaf "
                            "renders the canopy as a dark lump"},
        "water": {"note": "reconstruct with the Unreal water system or a custom material; "
                          "the Blender surface is preview only",
                  "shallow_linear": [0.0338, 0.2286, 0.2870],
                  "lagoon_linear": [0.0032, 0.0813, 0.1523],
                  "shelf_linear": [0.0076, 0.1453, 0.2862],
                  "deep_linear": [0.0012, 0.0723, 0.2271],
                  "foam_linear": [0.90, 0.94, 0.96],
                  "depth_ramp_m": [0.0, 2.6, 6.7, 11.2, 16.0],
                  "surf_band_depth_m": 5.5,
                  "specular_share": 0.42,
                  "sea_level_z_m": 0.0},
        "lighting": {"sun_elevation_deg": 54.0, "sun_azimuth_deg": -34.0,
                     "sun_color": [1.0, 0.955, 0.885],
                     "sky_horizon_linear": [0.4376, 0.5814, 0.7215],
                     "sky_zenith_linear": [0.0203, 0.1483, 0.4235],
                     "note": "the painted references are HIGH KEY - p10 luminance 0.51. "
                             "Use a strong sky/ambient term, not a hard sun-only key."},
    }


if __name__ == "__main__":
    made = []
    for label, matname, centre in SURFACES:
        made += bake_swatch(label, matname, centre)
    spec = material_spec()
    spec["baked_swatches"] = made
    spec["swatch_note"] = (f"{A.patch} m square samples of the procedural surface. "
                           "Reference only - they are NOT tiling. Rebuild the runtime "
                           "material in Unreal from the parameters above.")
    for p in (os.path.join(ROOT, "textures/unreal/material_spec.json"),
              os.path.join(ROOT, "exports/textures/material_spec.json")):
        os.makedirs(os.path.dirname(p), exist_ok=True)
        json.dump(spec, open(p, "w"), indent=2)
    print("TEXTURES_DONE", len(made), "maps", flush=True)
