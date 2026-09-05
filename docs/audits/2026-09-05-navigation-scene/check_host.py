"""Source-frame consequences only; no native/world acceptance."""
import argparse
import copy
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts/game"))
import navigation_scene_profile as S


def main(project):
    p = S.C.load(ROOT / "scripts/game/navigation_profiles/island_nav_runtime_v1.json")
    r = S.C.load(project / "artifacts/navigation/island-nav-900x30-runtime-v1/runtime-profile.json")
    b = S.C.load(project / "artifacts/aircraft/s21-runtime-boarding-source-v1/runtime-profile.json")
    plan = S.build(p, r, b)
    assert len(plan["static_actors"]) == 101 and len(plan["gangway_actor"]["components"]) == 6
    assert abs(plan["shore_route"]["polyline_length_m"] - 43.68309518948454) < 1e-8
    cross = next(x for x in plan["gangway_actor"]["components"] if x["mesh"] == "SM_NAV_Dock_Crossarm")
    assert abs(cross["stow_world_bounds_cm"][1][2] - 630) < .001
    assert cross["native_component"] == "CrossarmRender" and cross["attach_parent"] == "MovingRoot"
    checks = ["source107 partition and exact43.683m route", "Crossarm STOW rises to6.3m world Z",
              "B native CrossarmRender attaches to MovingRoot"]
    for label, which, mutate in [
        ("reject doubled hinge", 0, lambda x: x["assets"]["SM_NAV_Dock_Crossarm"].__setitem__("placement_unreal_cm", [0, 0, 0])),
        ("reject static/moving substitution", 0, lambda x: x["assets"]["SM_NAV_Dock_Crossarm"].__setitem__("moving_with_gangway", False)),
        ("reject another berth bundle", 2, lambda x: x["berth"]["navigation_profile"].__setitem__("sha256", "0" * 64)),
        ("reject downward stow", 1, lambda x: x["gangway"].__setitem__("stow_local_rotation_column_vector_unreal", [[0, 0, 1], [0, 1, 0], [-1, 0, 0]]))]:
        values = copy.deepcopy([p, r, b])
        mutate(values[which])
        try:
            S.build(*values)
        except ValueError:
            checks.append(label)
        else:
            raise AssertionError(label)
    result = {"status": "PASS_HOST_SOURCE_CONSEQUENCES_ONLY", "checks": checks, "acceptance_eligible": False,
              "source_sha256": {str(path.relative_to(ROOT)): S.C.sha(path) for path in (Path(__file__), Path(S.__file__))}}
    Path(__file__).with_name("host-consequences.json").write_bytes(S.C.encoded(result))
    print(S.C.encoded({"status": result["status"], "checks": len(checks)}).decode())


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--project", type=Path, required=True)
    main(parser.parse_args().project)
