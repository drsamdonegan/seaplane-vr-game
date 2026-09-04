"""Turn shots.json into one mkseq.py spec per shot (a held pose with its own focal length).

Usage: python make_shot_specs.py            -> writes scripts/game/specs/LS_Shot_<name>.json
Then, in the editor, for each spec:  SEAPLANE_SPEC=<spec> run_ue.ps1 -Script tools/unreal_art/mkseq.py
capture_shots.ps1 does both when the editor is free.
"""
import json
import os

here = os.path.dirname(os.path.abspath(__file__))
shots = json.load(open(os.path.join(here, "shots.json")))
tunables = json.load(open(os.path.join(here, "game_tunables.json")))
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
        "sensor_width": float(shots.get("sensor_width_mm", 23.76)),
        "focal": float(s["focal_mm"]),
        "aperture_fstop": float(tunables["exposure"]["aperture_fstop"]),
        "manual_ev100": float(tunables["exposure"]["ev100"]),
        "poses": [{"pos": s["pos_m"], "look": s["look_m"]}],
        "_shot": name,
        "_ref": s.get("ref"),
    }
    p = os.path.join(out_dir, seq + ".json")
    encoded = json.dumps(spec, indent=1)
    previous = None
    try:
        with open(p, encoding="utf-8") as fh:
            previous = fh.read()
    except FileNotFoundError:
        pass
    if previous != encoded:
        with open(p, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(encoded)
    written.append(p)
print("\n".join(written))
