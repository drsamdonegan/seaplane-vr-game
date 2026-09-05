"""Pure-host consequences and mutation controls; never claims an Unreal import."""
from pathlib import Path
import json
import struct
import sys
import tempfile
import numpy as np

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts/game"))
import navigation_import_profile as C
import verify_navigation_import as V


def main():
    data = {"verts": np.array([[0, 0, 0], [2, 0, 0], [0, 1, 0], [2, 1, .25]], "f4"),
        "faces": np.array([[0, 1, 2], [1, 3, 2]], "i4"),
        "masks": np.array([[.1, .2, .3, .4], [.9, .8, .7, .6], [.2, .5, .8, .3], [.7, .4, .1, .9]], "f4")}
    data["loop_vertices"] = data["faces"].reshape(-1)
    data["uv0"] = np.array([[0, .2], [1, .3], [.2, 1], [1.2, -.2], [.5, .7], [0, 1.1]], "f4")
    data["uv1"] = data["uv0"] * .2 + .3
    stream = np.zeros((2, 3, 14), "f4")
    stream[:, :, :3] = data["verts"][data["faces"]] * [100, -100, 100]
    stream[:, :, 5] = 1
    normals = np.tile([0, 0, 1], (6, 1))
    for i in range(2):
        uv = data["uv" + str(i)].copy().reshape(2, 3, 2)
        uv[:, :, 1] = 1 - uv[:, :, 1]
        stream[:, :, 6 + i * 2:8 + i * 2] = uv
    quantized = np.floor(data["masks"].astype(float)[data["faces"]] * 255) / 255
    stream[:, :, -4:] = quantized
    # UE retains serialized winding when it reflects Y into left-handed space.
    # Cyclic corner rotation and triangle reorder preserve that winding.
    render = stream[:, [1, 2, 0], :][::-1].copy()
    source = render.copy()
    rgb = source[:, :, -4:-1].astype(float)
    source[:, :, -4:-1] = np.where(rgb <= .04045, rgb / 12.92, ((rgb + .055) / 1.055) ** 2.4)
    passed = []

    def positive(name, callback):
        callback()
        passed.append(name)

    def negative(name, callback):
        try:
            callback()
        except (ValueError, KeyError, IndexError):
            passed.append(name)
        else:
            raise AssertionError("negative accepted: " + name)

    positive("reordered triangle/corner correspondence", lambda: V.compare(data, render, 2, "render", 2, normals))
    positive("decoded MeshDescription RGB with linear alpha", lambda: V.compare(data, source, 2, "source", 2, normals))
    for name, mutation in {
        "100x unit error": lambda x: x.__setitem__((slice(None), slice(None), slice(0, 3)), x[:, :, :3] * 100),
        "second Y reflection": lambda x: x.__setitem__((slice(None), slice(None), 1), -x[:, :, 1]),
        "reversed winding": lambda x: x.__setitem__(slice(None), x[:, [0, 2, 1]].copy()),
        "wrong UV": lambda x: x.__setitem__((0, 0, 6), x[0, 0, 6] + .01),
        "missing UV flip": lambda x: x.__setitem__((slice(None), slice(None), 7), 1 - x[:, :, 7]),
        "GPU gamma error": lambda x: x.__setitem__((slice(None), slice(None), slice(-4, -1)), source[:, :, -4:-1]),
        "sediment alpha corruption": lambda x: x.__setitem__((slice(None), slice(None), -1), 1),
        "normal direction corruption": lambda x: x.__setitem__((slice(None), slice(None), 5), -1),
        "non-corresponding triangle": lambda x: x.__setitem__((0, 0, slice(0, 3)), x[1, 0, :3]),
    }.items():
        altered = render.copy()
        mutation(altered)
        negative(name, lambda a=altered: V.compare(data, a, 2, "render", 2, normals))
    negative("missing triangle", lambda: V.compare(data, render[:1], 2, "render", 2, normals))
    duplicate = {key: value.copy() for key, value in data.items()}
    duplicate["faces"] = np.array([[0, 1, 2], [0, 2, 1]], "i4")
    duplicate["loop_vertices"] = duplicate["faces"].reshape(-1)
    duplicate_stream = np.stack([stream[0], stream[0, [0, 2, 1]]])
    duplicate_normals = np.repeat([[0, 0, 1], [0, 0, -1]], 3, axis=0)
    duplicate_stream[1, :, 5] = -1
    for i in range(2):
        uv = data["uv" + str(i)][:3]
        uv = np.stack([uv, uv[[0, 2, 1]] + .125])
        duplicate["uv" + str(i)] = uv.reshape(-1, 2)
        uv = uv.copy()
        uv[:, :, 1] = 1 - uv[:, :, 1]
        duplicate_stream[:, :, 6 + i * 2:8 + i * 2] = uv
    duplicate_render = duplicate_stream[::-1, [1, 2, 0]].copy()
    duplicate_source = duplicate_render.copy()
    rgb = duplicate_source[:, :, -4:-1].astype(float)
    duplicate_source[:, :, -4:-1] = np.where(rgb <= .04045, rgb / 12.92, ((rgb + .055) / 1.055) ** 2.4)
    positive("opposite-winding pair render bijection", lambda: V.compare(duplicate, duplicate_render, 2, "render", 2, duplicate_normals))
    positive("opposite-winding pair source bijection", lambda: V.compare(duplicate, duplicate_source, 2, "source", 2, duplicate_normals))
    for name, mutation in {
        "duplicate pair reversed single face": lambda x: x.__setitem__(0, x[0, [0, 2, 1]].copy()),
        "duplicate pair cloned face loses opposite side": lambda x: x.__setitem__(0, x[1].copy()),
        "duplicate pair UV corruption": lambda x: x.__setitem__((0, 0, 6), x[0, 0, 6] + .01),
        "duplicate pair normal corruption": lambda x: x.__setitem__((0, 0, 5), 0),
        "duplicate pair sediment alpha corruption": lambda x: x.__setitem__((0, 0, -1), 1),
    }.items():
        altered = duplicate_render.copy()
        mutation(altered)
        negative(name, lambda a=altered: V.compare(duplicate, a, 2, "render", 2, duplicate_normals))
    negative("duplicate pair requires actual normals", lambda: V.compare(duplicate, duplicate_render, 2, "render", 2))
    same_winding = {key: value.copy() for key, value in duplicate.items()}
    same_winding["faces"][1] = same_winding["faces"][0]
    same_winding["loop_vertices"] = same_winding["faces"].reshape(-1)
    negative("same-winding source pair remains unreviewed", lambda: V.compare(same_winding, duplicate_render, 2, "render", 2, duplicate_normals))
    triple = {key: value.copy() for key, value in duplicate.items()}
    triple["faces"] = np.vstack([triple["faces"], triple["faces"][0]])
    triple["loop_vertices"] = triple["faces"].reshape(-1)
    for key in ("uv0", "uv1"): triple[key] = np.vstack([triple[key], triple[key][:3]])
    negative("triple source overlap remains unreviewed", lambda: V.compare(triple,
        np.concatenate([duplicate_render, duplicate_render[:1]]), 2, "render", 2,
        np.vstack([duplicate_normals, duplicate_normals[:3]])))
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        for bad in ("../outside", "C:/outside", "/outside", "a\\b"):
            negative("path rejected " + bad, lambda b=bad: C.relative_file(root, b))
        packet = b"NAVRDB01" + struct.pack("<4I", 2, 2, 2, 2) + source.tobytes() + render.tobytes()
        file = root / "valid.bin"
        file.write_bytes(packet)
        positive("binary stream dimensions", lambda: V.read_binary(file))
        for suffix, payload in (("truncated", packet[:-4]), ("trailing", packet + b"x"), ("wrongmagic", b"BROKEN00" + packet[8:])):
            file.write_bytes(payload)
            negative("native binary " + suffix, lambda: V.read_binary(file))
    result = {"status": "PASS_HOST_CONTROLS_ONLY", "checks": len(passed), "passed": passed,
              "unreal_import_executed": False, "acceptance_eligible": False,
              "source_sha256": {str(p.relative_to(ROOT)): C.sha(p) for p in [Path(__file__),
                  ROOT / "scripts/game/navigation_import_profile.py", ROOT / "scripts/game/verify_navigation_import.py"]}}
    (Path(__file__).parent / "host-controls.json").write_bytes(C.encoded(result))
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
