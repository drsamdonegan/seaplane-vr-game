"""Read frozen source arrays only; no Blender/Unreal imports or source mutations."""
from pathlib import Path
import collections
import hashlib
import json
import sys
import numpy as np


def inspect(root):
    root = Path(root).resolve()
    source = root / "docs/audits/2026-09-05-cockpit-close-visual"
    exports = json.loads((source / "cycle-3/exports.json").read_text())
    pins, result = {}, {}
    for relative in ("author_cockpit.py", "source-versions/cycle-3-author_cockpit.py",
                     "visual.json", "cycle-3/exports.json", "cycle-3/preview-pilot.png"):
        path = source / relative
        pins[path.relative_to(root).as_posix()] = hashlib.sha256(path.read_bytes()).hexdigest()
    for relative in ("gates/aircraft-surfaces-after-seat.png", "gates/aircraft-surfaces-after-seat-camera.json",
                     "scripts/game/import_cockpit_close.py"):
        path = root / relative
        pins[relative] = hashlib.sha256(path.read_bytes()).hexdigest()
    a = np.pi / 6
    basis = np.array([[0, -1, 0], [np.sin(a), 0, np.cos(a)], [-np.cos(a), 0, np.sin(a)]])
    for name in ("Panel", "CockpitWell"):
        row = next(r for r in exports["exports"] if r["part"] == name)
        path = source / "cycle-3" / row["expected_arrays"]
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        assert digest == row["expected_arrays_sha256"]
        pins[path.relative_to(root).as_posix()] = digest
        with np.load(path, allow_pickle=False) as data:
            v, t, m = data["vertices_cm"], data["triangles"], data["material_indices"]
            normals = data["corner_normals"].reshape(-1, 3, 3)
        crosses = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]])
        lengths = np.linalg.norm(crosses, axis=1)
        assert np.isfinite(v).all() and np.isfinite(normals).all() and np.all(lengths > 0)
        face_normals = crosses / lengths[:, None]
        keys = [tuple(sorted(tuple(np.round(x, 6)) for x in tri)) for tri in v[t]]
        duplicates = collections.Counter(keys)
        marking = row["material_slots"].index("M_Cockpit_Markings")
        indices = np.flatnonzero(m == marking)
        result[name] = {
            "triangles": len(t), "marking_triangles": len(indices),
            "coincident_triangle_duplicates_at_1e_minus6_cm": sum(n - 1 for n in duplicates.values() if n > 1),
            "opposed_corner_normals_dot_below_minus_0_01": int(np.count_nonzero(np.sum(face_normals[:, None] * normals, axis=2) < -.01)),
            "minimum_triangle_area_cm2": float(lengths.min() / 2),
        }
        if name == "Panel":
            q = v @ basis.T
            flat = indices[np.ptp(q[t[indices]][:, :, 2], axis=1) < 1e-5]
            depth = np.mean(q[t[flat]][:, :, 2], axis=1)
            result[name]["flat_marking_depth_cm_and_triangles"] = {
                str(k): int(n) for k, n in sorted(collections.Counter(np.round(depth, 5)).items())}
            # The four text planes exclude the top/bottom faces of solid tick bars.
            text = flat[np.min(abs(depth[:, None] - np.array([1.32, 1.33, 2.70, 2.71])[None, :]), axis=1) < 1e-5]
            toward_eye = face_normals[text] @ basis[2]
            result[name]["text_triangles"] = len(text)
            result[name]["text_front_facing_triangles"] = int(np.count_nonzero(toward_eye > .99))
            result[name]["text_back_facing_triangles"] = int(np.count_nonzero(toward_eye < -.99))
    return {"schema": "cockpit-marking-source-diagnostic-v1", "source_hashes": pins, "measurements": result,
            "acceptance_eligible": False,
            "limits": "Frozen source arrays only. Duplicate test checks identical triangles, not arbitrary intersections. Native corner correspondence, current renderer settings and image causality remain unverified."}


if __name__ == "__main__":
    print(json.dumps(inspect(sys.argv[1]), indent=2))
