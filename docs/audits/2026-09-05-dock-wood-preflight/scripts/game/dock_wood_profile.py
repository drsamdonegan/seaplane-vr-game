"""Pinned PBR inputs and component-local dock projection; no engine dependencies."""
from pathlib import Path
import ast
import hashlib
import json
import math
import struct
import zipfile

ROOT = Path(__file__).resolve().parents[2]
SOURCE = "artifacts/materials/polyhaven-wood-planks-grey-4k-v1"
MANIFEST_SHA = "1cafafbd08d820dda2c9436c854c7dfbcf5b11f837731df23b42fdbdc6f7729c"
NAV_PROFILE = "scripts/game/navigation_profiles/island_nav_runtime_v1.json"
NAV_PROFILE_SHA = "80609458f2186afdeadc361b0d5e57240cb8a3424464083d422b9ea7104bf42d"
NAV_BUNDLE = "artifacts/navigation/island-nav-900x30-runtime-v1"
NAV_RUNTIME_SHA = "7908d1c39fe4847d0f45cb2f6b6620462b8c3218b8ec26cfb498a1654c7d0c11"
DEST = "/Game/SeaplaneVR/Materials/DockWood_V1"
SCHEMA = "dock-wood-local-projection-v1"
MASTER = "M_DockWood_V1"
GANGWAY = "MI_DockWood_Gangway"
TEXTURES = {
    "BaseColor": {"name": "T_DockWood_BaseColor", "file": "wood_planks_grey_diff_4k.png", "srgb": True,
                  "compression": "TC_DEFAULT", "sampler": "SAMPLERTYPE_COLOR", "group": "TEXTUREGROUP_WORLD"},
    "Normal": {"name": "T_DockWood_Normal", "file": "wood_planks_grey_nor_dx_4k.png", "srgb": False,
               "compression": "TC_NORMALMAP", "sampler": "SAMPLERTYPE_NORMAL", "group": "TEXTUREGROUP_WORLD_NORMAL_MAP"},
    "ARM": {"name": "T_DockWood_ARM", "file": "wood_planks_grey_arm_4k.png", "srgb": False,
            "compression": "TC_MASKS", "sampler": "SAMPLERTYPE_MASKS", "group": "TEXTUREGROUP_WORLD_SPECULAR"}}
MOVING = {"SM_NAV_Dock_Crossarm", "SM_NAV_Dock_BoardingStep_Proposed"}
FIXED_DECK = {"SM_NAV_Dock_BeachRamp", "SM_NAV_Dock_HingeApron", "SM_NAV_Dock_Neck"}
SUPPORTS = {"SM_NAV_Support_%d_%s" % (i, side) for i in range(4) for side in ("L", "R")}

# Shared exact basis used by both Custom nodes. V follows the visible plank grain.
# Signed U makes cross(U,V) point toward the selected outward projection normal.
BASIS_HLSL = """float3 N = normalize(LocalNormal);
float3 A = abs(N);
float3 U, V;
if (A.z >= A.x && A.z >= A.y) {
    float S = N.z < 0.0 ? -1.0 : 1.0;
    if (DeckGrainAlongX > 0.5) { U = float3(0,-S,0); V = float3(1,0,0); }
    else { U = float3(S,0,0); V = float3(0,1,0); }
} else if (A.x >= A.y) {
    U = float3(0,N.x < 0.0 ? -1.0 : 1.0,0); V = float3(0,0,1);
} else {
    U = float3(N.y < 0.0 ? 1.0 : -1.0,0,0); V = float3(0,0,1);
}
"""
UV_HLSL = BASIS_HLSL + "return float2(dot(LocalPositionCm,U),dot(LocalPositionCm,V))/150.0;\n"
NORMAL_HLSL = BASIS_HLSL + """// The native Normal sampler already decoded BC5/DX; do not decode or flip again.
// Project the chosen U onto the actual face (including the sloped beach ramp).
float3 T = normalize(U - N * dot(U,N));
float3 B = normalize(cross(N,T));
return normalize(T * DecodedNormal.x + B * DecodedNormal.y + N * DecodedNormal.z);
"""


def require(ok, message):
    if not ok:
        raise ValueError(message)


def sha(path):
    with Path(path).open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8-sig"))


def png_header(path):
    with Path(path).open("rb") as stream:
        data = stream.read(33)
    require(len(data) == 33 and data[:8] == b"\x89PNG\r\n\x1a\n" and data[8:16] == b"\x00\x00\x00\rIHDR", "not PNG/IHDR")
    width, height, depth, color, compression, filtering, interlace = struct.unpack(">IIBBBBB", data[16:29])
    require(compression == filtering == 0 and interlace in (0, 1), "unsupported PNG header")
    return {"width": width, "height": height, "png_bit_depth": depth, "png_color_type": color}


def npy(archive, name):
    """Only the frozen small float32/int32 dock arrays; no NumPy dependency in editor."""
    data = archive.read(name + ".npy")
    require(data[:8] == b"\x93NUMPY\x01\x00", "unexpected NPY encoding")
    length = struct.unpack("<H", data[8:10])[0]
    header = ast.literal_eval(data[10:10+length].decode("ascii"))
    require(header["descr"] in ("<f4", "<i4") and header["fortran_order"] is False, "unexpected NPY dtype/layout")
    shape = header["shape"]
    require(len(shape) in (1, 2) and math.prod(shape) <= 1000, "unexpected dock array capacity")
    raw = data[10+length:]
    require(len(raw) == 4 * math.prod(shape), "NPY payload differs")
    values = [x[0] for x in struct.iter_unpack("<f" if header["descr"] == "<f4" else "<i", raw)]
    require(all(math.isfinite(x) for x in values), "nonfinite dock array")
    return values if len(shape) == 1 else [values[i:i+shape[1]] for i in range(0, len(values), shape[1])]


def uv_facts(path):
    with zipfile.ZipFile(path) as archive:
        vertices, faces, loops, uv = [npy(archive, key) for key in ("verts", "faces", "loop_vertices", "uv0")]
    require(len(vertices) == 8 and len(faces) == 12 and len(loops) == len(uv) == 36, "expected the actual closed dock boxes")
    require(loops == [i for f in faces for i in f] and all(0 <= i < 8 for i in loops), "dock loop topology differs")
    # Blender wrote float32 UVs; reproduce float32 rounding before comparison.
    f32 = lambda x: struct.unpack("<f", struct.pack("<f", x))[0]
    error = max(abs(uv[i][axis] - f32(vertices[index][axis] * .01)) for i,index in enumerate(loops) for axis in (0, 1))
    zero = sum(abs((uv[i+1][0]-uv[i][0])*(uv[i+2][1]-uv[i][1]) - (uv[i+1][1]-uv[i][1])*(uv[i+2][0]-uv[i][0])) < 1e-12 for i in range(0,36,3))
    require(error <= 1.2e-7 and zero == 8, "frozen planar UV limitation changed; review mapping")
    return {"triangles": 12, "degenerate_uv0_triangles": zero, "uv0_formula_max_error": error,
            "uv0_metres_per_unit": 100, "mapping_choice": "component-local dominant axis; UV0 not sampled"}


def validate(root=ROOT):
    root = Path(root).resolve()
    pins = {}
    def pin(relative, expected):
        path = (root / relative).resolve()
        require(path.is_relative_to(root) and path.is_file() and sha(path) == expected, "source missing/changed: " + relative)
        pins[relative] = expected
        return path
    manifest = load(pin(SOURCE + "/manifest.json", MANIFEST_SHA))
    require(manifest["source_asset"] == "Wood Planks Grey" and manifest["license"] == "CC0-1.0"
            and manifest["reported_physical_height_m"] == 1.5 and manifest["acceptance_eligible"] is False,
            "source identity/physical scale differs")
    files = {r["file"]: r for r in manifest["files"]}
    require(set(files) == {r["file"] for r in TEXTURES.values()} and len(manifest["files"]) == 3, "exact three PNGs required")
    for row in files.values():
        path = pin(SOURCE + "/" + row["file"], row["sha256"])
        require(path.stat().st_size == row["bytes"] and png_header(path) == {k:row[k] for k in ("width", "height", "png_bit_depth", "png_color_type")}, "PNG header/bytes differ")
        require((row["width"], row["height"], row["png_bit_depth"], row["png_color_type"]) == (4096,4096,16,2), "only original square4k16bitRGB accepted")
    nav = load(pin(NAV_PROFILE, NAV_PROFILE_SHA))
    runtime = load(pin(NAV_BUNDLE + "/runtime-profile.json", NAV_RUNTIME_SHA))
    require(runtime["candidate_revision"] == "uv2-normalfix2" and nav["bundle_profile_sha256"] == NAV_RUNTIME_SHA, "navigation source revision differs")
    docks = {name:row for name,row in nav["assets"].items() if row["role"] == "render" and row["material_slots"] == ["MAT_Dock_Wood"]}
    require(set(docks) == MOVING | FIXED_DECK | SUPPORTS, "exact13dock render identities required")
    mapping = {}
    for name,row in docks.items():
        require(row["moving_with_gangway"] == (name in MOVING) and len(row["lods"]) == 1, "dock motion/LOD identity differs")
        lod = row["lods"][0]
        facts = uv_facts(pin(NAV_BUNDLE + "/" + lod["arrays"], nav["source_pins"][lod["arrays"]]))
        mapping[name] = {**facts, "material": GANGWAY if name in MOVING else MASTER,
            "deck_grain_axis_local": "Y" if name in MOVING else "X", "side_grain_axis_local": "Z",
            "placement_unreal_cm": row["placement_unreal_cm"], "moving": name in MOVING,
            "bounds_unreal_cm": lod["bounds_unreal_cm"], "assignment_performed": False}
    return {"schema": SCHEMA, "destination": DEST, "source_pins": pins,
        "tile_cm": [150,150], "textures": TEXTURES, "mapping": mapping,
        "master_deck_grain_along_x": 1, "gangway_deck_grain_along_x": 0,
        "uv_hlsl": UV_HLSL, "normal_hlsl": NORMAL_HLSL,
        "normal_output": "local remap then normalized Local-to-World; tangent_space_normal=False",
        "projection": "camera-relative no-offset position transformed to component local; unit-scale rigid components only",
        "acceptance_eligible": False}


def identity(profile):
    return hashlib.sha256(json.dumps(profile, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()).hexdigest()


def projection_basis(normal, grain_x):
    """Host numerical counterpart for bounded basis/motion controls."""
    size = math.sqrt(sum(v*v for v in normal))
    require(math.isfinite(size) and size > 0, "invalid normal")
    n = tuple(v/size for v in normal)
    a = tuple(abs(v) for v in n)
    if a[2] >= a[0] and a[2] >= a[1]:
        s = -1 if n[2] < 0 else 1
        u,v = ((0,-s,0),(1,0,0)) if grain_x > .5 else ((s,0,0),(0,1,0))
    elif a[0] >= a[1]:
        u,v = (0,-1 if n[0] < 0 else 1,0),(0,0,1)
    else:
        u,v = (1 if n[1] < 0 else -1,0,0),(0,0,1)
    return n,u,v
