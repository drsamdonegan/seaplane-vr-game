"""Pure host guards for the derivative recipe; no mocked engine acceptance."""
import argparse
from copy import deepcopy
import json
from pathlib import Path
import cockpit_close_profile as contract


def run(root):
    profile = contract.validate(root)
    checks = []
    fixtures = {}
    for name, row in profile["parts"].items():
        facts = {"path": contract.DEST + "/" + name + "." + name,
                 "lods": 1, "triangles": row["triangles"], "uv_channels": 0, "nanite": False,
                 "bounds_cm": deepcopy(row["unreal_bounds_cm"]), "simple_count": 0, "complexity": "CTF_UseDefault",
                 "slots": [{"slot_name": role, "material": contract.DEST + "/" + role + "." + role} for role in row["material_slots"]],
                 "sections": [{"index": i, "slot_name": role, "collision": False} for i,role in enumerate(row["used_material_slots"])]}
        assert contract.verify_summary(row, facts)
        checks.append(name + " valid summary")
        fixtures[name] = facts
    seat = deepcopy(fixtures["Seat"])
    seat["slots"] = [s for s in seat["slots"] if s["slot_name"] != "M_Cockpit_Markings"]
    assert contract.verify_summary(profile["parts"]["Seat"], seat)
    checks.append("unused Seat Markings may be pruned without losing used section identity")
    key = "Panel"
    row = profile["parts"][key]
    mutants = {
        "baseline package reuse": lambda f: f.update(path="/Game/SeaplaneVR/Aircraft/S21_L1/Panel_L1.Panel_L1"),
        "100x geometry scale": lambda f: f.update(bounds_cm=[[x*100 for x in v] for v in f["bounds_cm"]]),
        "root translation baked into local vertices": lambda f: f.update(bounds_cm=[[x+d for x,d in zip(v,row["unreal_root_origin_cm"])] for v in f["bounds_cm"]]),
        "missing triangles": lambda f: f.update(triangles=f["triangles"]-1),
        "unexpected LOD": lambda f: f.update(lods=2),
        "unexpected UV": lambda f: f.update(uv_channels=2),
        "Nanite enabled": lambda f: f.update(nanite=True),
        "simple collider created": lambda f: f.update(simple_count=1),
        "complex-as-simple visual": lambda f: f.update(complexity="CTF_USE_COMPLEX_AS_SIMPLE"),
        "nonfinite bounds": lambda f: f["bounds_cm"][0].__setitem__(0,float("nan")),
        "missing coordinate": lambda f: f["bounds_cm"][0].pop(),
        "same-count duplicate section role": lambda f: f["sections"][1].update(slot_name=f["sections"][0]["slot_name"]),
        "missing used section": lambda f: f["sections"].pop(),
        "duplicate section index": lambda f: f["sections"][1].update(index=0),
        "section collision on": lambda f: f["sections"][0].update(collision=True),
        "baseline material reference": lambda f: f["slots"][0].update(material="/Game/SeaplaneVR/Aircraft/S21_L1/M_S21_Paint.M_S21_Paint"),
        "unknown role": lambda f: f["slots"][0].update(slot_name="M_Cockpit_Unknown"),
        "duplicate slot name": lambda f: f["slots"].append(deepcopy(f["slots"][0])),
    }
    for label, mutate in mutants.items():
        facts = deepcopy(fixtures[key]); mutate(facts)
        try:
            contract.verify_summary(row, facts)
        except RuntimeError:
            checks.append(label + " rejected")
        else:
            raise AssertionError("negative accepted: " + label)
    # A second copy at another checkout must have the same stable authored identity.
    assert profile["parts"]["Throttle"]["unreal_hull_origin_cm"][1] == -45
    assert "source_hashes" not in profile and "runtime_dll" not in json.dumps(profile)
    checks.append("already-left throttle retained; execution hashes excluded from authored identity")
    return {"status": "PASS", "scope": "pure source/summary guard controls; Unreal APIs, materials and imports unexecuted",
            "checks": checks, "count": len(checks), "source_pins": len(profile["source_pins"]),
            "authored_sha256": contract.identity(profile)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--source-root", type=Path, default=contract.ROOT)
    args = parser.parse_args()
    print(json.dumps(run(args.source_root), indent=2))
