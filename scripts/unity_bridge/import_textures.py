"""
Import the authored textures from exports/textures into Unreal.

Run headless:
    UnrealEditor-Cmd.exe <uproject> -run=pythonscript -script=import_textures.py -unattended -nosplash

WHAT THIS IS FOR
    `gen_textures.py` writes PNGs with PIL and numpy; this script is the seam that carries
    them into /Game/Generated/UnityIsland/Textures with the settings that make them mean what
    they were authored to mean. It is the same division as import_unity_island.py: Unity (or
    here, a generator script) owns the data, Unreal owns the look, and the seam measures what
    actually landed instead of trusting the importer.

WHY THE SETTINGS ARE THE PAYLOAD
    Four properties decide whether a texture is data or decoration, and all four fail
    silently -- the asset still opens, still shows a picture, and still renders something:
      srgb                  an sRGB decode on a detail MULTIPLIER is a 2.3x error at the
                            midpoint (stored 0.5 decodes to 0.214). T_Limestone_Karst_D is a
                            multiplier; T_Sand_Grain_D is an albedo and wants the decode.
      compression_settings  TC_NORMALMAP is BC5 two-channel with Z reconstructed. A normal map
                            imported as TC_DEFAULT keeps a compressed blue channel and reads
                            as slightly wrong lighting forever.
      address_x / address_y every generated texture here TILES. The island importer clamps its
                            lookup tables on purpose; clamping a tiling detail map instead
                            smears the last texel row across the whole cliff.
      mip_gen_settings      mips ON for all of these (they are decoration, not lookup tables),
                            and a box-filtered mip chain preserves the karst multiplier's mean
                            of 1.0, so the rock does not change brightness with distance.

    So every one of them is set explicitly, read BACK off the asset, and recorded per texture
    in import_textures_result.json. A setting that did not take is then visible as a diff in
    the result file rather than as an art problem three days later.

WHAT IT IMPORTS
    Every .png in exports/textures. The five generated ones are named in TEXTURE_RULES with
    their intent spelled out; anything else in the folder (the older T_Limestone_*/T_SandSeabed_*
    set) falls back to suffix heuristics, and the result file records WHICH rule matched so a
    mis-classified file is visible.
"""
import unreal, os, json, traceback

HERE = os.path.dirname(os.path.abspath(__file__))
EXPORT = r"C:\Users\User\Desktop\seaplane-vr-game\exports\textures"
MANIFEST = os.path.join(EXPORT, "generated_textures.json")
RESULT = os.path.join(HERE, "import_textures_result.json")

PKG = "/Game/Generated/UnityIsland"
PKG_TEX = PKG + "/Textures"

log = unreal.log
res = {"steps": [], "errors": [], "textures": {}}


def step(name, **kw):
    kw["step"] = name
    res["steps"].append(kw)
    log("[tex] %s %s" % (name, json.dumps(kw, default=str)))


def enum(cls_name, member, fallback=None):
    """Enum members drift between engine versions, and a missing one raises AttributeError in
    the middle of a batch import. Resolve by name, record the miss, carry on."""
    cls = getattr(unreal, cls_name, None)
    val = getattr(cls, member, None) if cls else None
    if val is None:
        res["errors"].append("enum %s.%s not found in this engine" % (cls_name, member))
        return getattr(cls, fallback, None) if (cls and fallback) else None
    return val


# ----------------------------------------------------------------------------------------
# Intent, per texture. This table is the contract with gen_textures.py; the comments quote
# the reason each one is data or decoration.
# ----------------------------------------------------------------------------------------

TEXTURE_RULES = {
    # Albedo MULTIPLIER for the limestone, mean 1.0, stored as value/2.0 (see the manifest's
    # karst_encode_scale). Data: linear, single channel, tiling over 8 m.
    "T_Limestone_Karst_D": {
        "srgb": False, "compression": "TC_GRAYSCALE", "tiling": True,
        "role": "detail_multiplier",
        "note": "multiply the sample by karst_encode_scale (2.0) to recover the multiplier",
    },
    # Tangent-space normal for the same 8 m tile, authored green-DOWN (DirectX), which is what
    # Unreal expects -- so flip_green_channel must stay FALSE.
    "T_Limestone_Karst_N": {
        "srgb": False, "compression": "TC_NORMALMAP", "tiling": True, "role": "normal",
    },
    "T_Water_Ripple_N": {
        "srgb": False, "compression": "TC_NORMALMAP", "tiling": True, "role": "normal",
    },
    # Equirect sky mask: R = cloud coverage, G = top-to-base shading. Wraps in AZIMUTH only,
    # so X wraps and Y CLAMPS -- wrapping Y would fold the zenith onto the horizon.
    "T_Cloud_Mask": {
        "srgb": False, "compression": "TC_MASKS", "tiling": "x_only", "role": "mask",
    },
    # The one genuine albedo in the set: it stores the sRGB bytes sampled off the reference
    # (#EFE1CC base), so it wants the sRGB decode.
    "T_Sand_Grain_D": {
        "srgb": True, "compression": "TC_DEFAULT", "tiling": True, "role": "albedo",
    },
}

# Fallback for anything else that turns up in the folder.
SUFFIX_RULES = (
    ("_N", {"srgb": False, "compression": "TC_NORMALMAP", "tiling": True, "role": "normal"}),
    ("Normal", {"srgb": False, "compression": "TC_NORMALMAP", "tiling": True, "role": "normal"}),
    ("Roughness", {"srgb": False, "compression": "TC_GRAYSCALE", "tiling": True, "role": "data"}),
    ("Mask", {"srgb": False, "compression": "TC_MASKS", "tiling": True, "role": "mask"}),
    ("BaseColor", {"srgb": True, "compression": "TC_DEFAULT", "tiling": True, "role": "albedo"}),
    ("_D", {"srgb": True, "compression": "TC_DEFAULT", "tiling": True, "role": "albedo"}),
)


def rule_for(asset_name):
    if asset_name in TEXTURE_RULES:
        r = dict(TEXTURE_RULES[asset_name])
        r["rule"] = "table"
        return r
    for suffix, r in SUFFIX_RULES:
        if asset_name.endswith(suffix) or suffix in asset_name:
            r = dict(r)
            r["rule"] = "suffix:" + suffix
            return r
    # Unknown: treat as data. An unknown file wrongly decoded as sRGB is a silent brightness
    # error; wrongly treated as linear is at worst a flat-looking picture someone will notice.
    return {"srgb": False, "compression": "TC_DEFAULT", "tiling": True, "role": "unknown",
            "rule": "default"}


# ----------------------------------------------------------------------------------------

def ensure_dirs():
    for p in (PKG, PKG_TEX):
        if not unreal.EditorAssetLibrary.does_directory_exist(p):
            unreal.EditorAssetLibrary.make_directory(p)


def read_manifest():
    if not os.path.isfile(MANIFEST):
        res["errors"].append("no generator manifest at " + MANIFEST +
                             " -- run gen_textures.py first; sizes cannot be cross-checked")
        return {}
    with open(MANIFEST) as fh:
        m = json.load(fh)
    step("manifest_read", seed=m.get("seed"), textures=sorted(m.get("textures", {}).keys()),
         karst_encode_scale=m.get("karst_encode_scale"),
         green_channel=m.get("green_channel"))
    return m


def import_one(fname, manifest):
    """One texture, one result row. Every property is set alone and read back alone, because
    a single renamed property must not be able to eat the other four."""
    asset_name = os.path.splitext(fname)[0]
    src = os.path.join(EXPORT, fname)
    intent = rule_for(asset_name)
    row = {"file": fname, "source": src, "asset": PKG_TEX + "/" + asset_name,
           "intent": intent, "applied": {}, "failed": [], "imported": False}

    task = unreal.AssetImportTask()
    task.set_editor_property("filename", src)
    task.set_editor_property("destination_path", PKG_TEX)
    task.set_editor_property("destination_name", asset_name)
    task.set_editor_property("automated", True)      # no modal dialogs in -unattended
    task.set_editor_property("replace_existing", True)
    task.set_editor_property("save", True)

    # A TextureFactory, when the build exposes one, keeps Interchange from choosing a
    # different asset class for a 16-bit PNG. Recorded either way -- the post-import property
    # pass below is what actually guarantees the settings, so this is belt, not braces.
    try:
        factory = unreal.TextureFactory()
        task.set_editor_property("factory", factory)
        row["factory"] = "unreal.TextureFactory"
    except Exception as e:
        row["factory"] = "none (%s)" % e

    try:
        unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    except Exception:
        row["failed"].append("import_asset_tasks raised: " + traceback.format_exc())
        res["errors"].append("import raised for " + fname)
        return asset_name, row

    tex = unreal.EditorAssetLibrary.load_asset(row["asset"])
    if tex is None:
        res["errors"].append("texture failed to import: " + fname)
        return asset_name, row
    row["imported"] = True

    comp = enum("TextureCompressionSettings", intent["compression"], "TC_DEFAULT")
    tiling = intent["tiling"]
    wrap = enum("TextureAddress", "TA_WRAP")
    clamp = enum("TextureAddress", "TA_CLAMP")
    wants = [
        ("srgb", intent["srgb"]),
        ("compression_settings", comp),
        # Decoration, not a lookup table: mips ON. A box-filtered chain also preserves the
        # karst multiplier's mean of 1.0, so the cliff keeps its brightness at range.
        ("mip_gen_settings", enum("TextureMipGenSettings", "TMGS_SIMPLE_AVERAGE")),
        ("filter", enum("TextureFilter", "TF_DEFAULT", "TF_BILINEAR")),
        ("address_x", wrap),
        ("address_y", clamp if tiling == "x_only" else wrap),
    ]
    if intent["role"] == "normal":
        # Authored green-DOWN to match Unreal's convention, so this must not flip again.
        wants.append(("flip_green_channel", False))

    for prop, value in wants:
        if value is None:
            row["failed"].append(prop + " (no enum value)")
            continue
        try:
            tex.set_editor_property(prop, value)
            row["applied"][prop] = str(value)
        except Exception as e:
            row["failed"].append("%s: %s" % (prop, e))

    try:
        unreal.EditorAssetLibrary.save_asset(row["asset"])
    except Exception as e:
        row["failed"].append("save: %s" % e)

    # ---- read back. This, not the setter, is the evidence.
    got = {}
    for prop in ("srgb", "compression_settings", "mip_gen_settings", "filter",
                 "address_x", "address_y"):
        try:
            got[prop] = str(tex.get_editor_property(prop))
        except Exception as e:
            got[prop] = "unreadable: %s" % e
    got["width"] = tex.blueprint_get_size_x()
    got["height"] = tex.blueprint_get_size_y()
    row["landed"] = got

    row["gate_srgb"] = (str(intent["srgb"]).lower() in got["srgb"].lower())
    row["gate_compression"] = (intent["compression"] in got["compression_settings"])
    row["gate_wrap_x"] = ("TA_WRAP" in got["address_x"])
    row["gate_wrap_y"] = ("TA_CLAMP" in got["address_y"] if tiling == "x_only"
                          else "TA_WRAP" in got["address_y"])

    # Cross-check the size against what the generator says it wrote. A mismatch means the
    # folder and the manifest are out of step -- i.e. someone edited a texture by hand, or
    # gen_textures.py was not re-run after a resolution change.
    mt = (manifest.get("textures") or {}).get(asset_name)
    if mt:
        row["gate_size_matches_manifest"] = (got["width"] == mt["width"]
                                             and got["height"] == mt["height"])
        row["manifest"] = {"width": mt["width"], "height": mt["height"],
                           "bit_depth": mt["bit_depth"], "tile_m": mt.get("tile_m"),
                           "mean": round(mt["mean"], 4), "sd": round(mt["sd"], 4),
                           "seam_x_ratio": round(mt["seam_x_ratio"], 3)}
    else:
        row["gate_size_matches_manifest"] = None

    step("texture_imported", texture=asset_name, role=intent["role"], rule=intent["rule"],
         size=[got["width"], got["height"]], srgb=got["srgb"],
         compression=got["compression_settings"], failed=len(row["failed"]))
    return asset_name, row


def main():
    ensure_dirs()
    manifest = read_manifest()
    res["manifest_seed"] = manifest.get("seed")
    res["karst_encode_scale"] = manifest.get("karst_encode_scale")

    if not os.path.isdir(EXPORT):
        res["errors"].append("no texture export folder at " + EXPORT)
        res["ok"] = False
        return

    pngs = sorted(f for f in os.listdir(EXPORT) if f.lower().endswith(".png"))
    step("found_sources", count=len(pngs), files=pngs)

    for fname in pngs:
        name, row = import_one(fname, manifest)
        res["textures"][name] = row

    # ---- gates. Report them; the caller decides (harness rule: never trust the exit code).
    expect = sorted(TEXTURE_RULES.keys())
    got = res["textures"]
    res["gate_all_generated_present"] = all(n in got and got[n]["imported"] for n in expect)
    res["gate_missing"] = [n for n in expect if not (n in got and got[n]["imported"])]
    res["gate_settings_landed"] = all(
        got[n].get("gate_srgb") and got[n].get("gate_compression")
        and got[n].get("gate_wrap_x") and got[n].get("gate_wrap_y")
        for n in expect if n in got)
    res["gate_sizes_match_manifest"] = all(
        got[n].get("gate_size_matches_manifest") is not False for n in expect if n in got)
    res["gate_no_property_failures"] = not any(r["failed"] for r in got.values())

    res["ok"] = bool(res["gate_all_generated_present"] and res["gate_settings_landed"]
                     and res["gate_sizes_match_manifest"] and res["gate_no_property_failures"]
                     and not res["errors"])


try:
    main()
except Exception:
    res["ok"] = False
    res["errors"].append(traceback.format_exc())

with open(RESULT, "w") as fh:
    json.dump(res, fh, indent=2, default=str)
log("[tex] wrote " + RESULT)
