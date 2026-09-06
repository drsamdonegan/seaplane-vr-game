"""Check retained native MCP design values against the versioned engineering JSON.

Read-only host evidence: does not query Unreal or certify a running aircraft.
"""
from pathlib import Path
import argparse
import copy
import hashlib
import json
import math

ROOT = Path(__file__).resolve().parents[4]
DESIGN = ROOT / "docs/vr/powerplant-v1.json"


def verify(design, observed):
    tuning = observed["PowerplantDesign"]
    assert tuning["version"] == design["version"] == 1, "Design version differs"
    values = {name[0].upper() + name[1:]: value for name, value in tuning.items() if name != "version"}
    values.update(RatedRpm=observed["PropRpmMax"], DiameterM=observed["PropDiameterM"],
                  PropellerStationM=[observed["PropellerStationM"][axis] for axis in "xyz"])
    assert set(values) == set(design["parameters"]), "Missing or extra design fields"
    for name, spec in design["parameters"].items():
        expected, actual = spec["value"], values[name]
        wanted = expected if isinstance(expected, list) else [expected]
        found = actual if isinstance(actual, list) else [actual]
        assert len(found) == len(wanted), name
        assert all(isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v) for v in found), name
        tolerance = 1e-5 if name == "DiameterM" else 1e-10
        assert all(abs(a-b) <= tolerance for a, b in zip(found, wanted)), name + " differs"
        assert spec["unit"] and spec["basis"] and spec["confidence"] in {"Estimated", "Measured"}, name
        if isinstance(spec["range"], list):
            assert len(found) == 1 and spec["range"][0] <= actual <= spec["range"][1], name + " outside review bounds"
    return len(values)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--mcp-data", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    assert not args.output.exists(), "Retain previous verification"
    design = json.loads(DESIGN.read_text(encoding="utf-8"))
    raw = json.loads(args.mcp_data.read_text(encoding="utf-8-sig"))
    native = json.loads(raw["returnValue"])
    count = verify(design, native)
    negative = []
    for key in native["PowerplantDesign"]:
        bad = copy.deepcopy(native)
        bad["PowerplantDesign"][key] += 1
        try:
            verify(design, bad)
        except AssertionError:
            negative.append(key)
        else:
            raise AssertionError("Changed native field was accepted: " + key)
    for key in ("PropRpmMax", "PropDiameterM"):
        bad = copy.deepcopy(native); bad[key] += 1
        try:
            verify(design, bad)
        except AssertionError:
            negative.append(key)
        else:
            raise AssertionError(key)
    for axis in "xyz":
        bad = copy.deepcopy(native); bad["PropellerStationM"][axis] += .01
        try:
            verify(design, bad)
        except AssertionError:
            negative.append("PropellerStationM."+axis)
        else:
            raise AssertionError(axis)
    paths = [DESIGN, args.mcp_data, Path(__file__)]
    result = {"result": "PASS", "scope": "retained native MCP values, not live physics acceptance",
              "parameters": count, "negative_controls_rejected": negative,
              "input_sha256": {str(p.resolve()): hashlib.sha256(p.read_bytes()).hexdigest() for p in paths},
              "native_values": native}
    args.output.write_text(json.dumps(result, indent=2)+"\n", encoding="utf-8", newline="")
    print(f"POWERPLANT_BINDING PASS {count} parameters, {len(negative)} rejected changes")


if __name__ == "__main__":
    main()
