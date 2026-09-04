"""Turn shots.json into one mkseq.py spec per shot (a held pose with its own focal length).

Usage: python make_shot_specs.py            -> writes scripts/game/specs/LS_Shot_<name>.json
Then, in the editor, for each spec:  SEAPLANE_SPEC=<spec> run_ue.ps1 -Script tools/unreal_art/mkseq.py
capture_shots.ps1 does both when the editor is free.
"""
import json
import os

here = os.path.dirname(os.path.abspath(__file__))
shots = json.load(open(os.path.join(here, "shots.json")))
out_dir = os.path.join(here, "specs")
os.makedirs(out_dir, exist_ok=True)
hold = int(shots.get("hold_frames", 15))
fps = int(shots.get("fps", 30))
written = []
for name, s in shots["shots"].items():
    seq = "LS_Shot_" + name.replace("-", "_")
    spec = {
        "name": seq,
        "fps": fps,
        "interp": "constant",
        "hold": hold,
        "focal": float(s["focal_mm"]),
        "poses": [{"pos": s["pos_m"], "look": s["look_m"]}],
        "_shot": name,
        "_ref": s.get("ref"),
    }
    p = os.path.join(out_dir, seq + ".json")
    with open(p, "w") as fh:
        json.dump(spec, fh, indent=1)
    written.append(p)
print("\n".join(written))
