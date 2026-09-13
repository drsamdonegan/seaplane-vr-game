"""Host receipt/cook boundary controls; never launches an engine or a game."""
from copy import deepcopy
import importlib.util
import json
import math
from pathlib import Path
import re
import shutil
import tempfile

import journey_package_check as C

checks = []


def pass_case(name, fn):
    fn()
    checks.append(name)


def refuse(name, fn):
    try:
        fn()
    except (ValueError, KeyError):
        checks.append(name)
        return
    raise AssertionError("Accepted invalid evidence: " + name)


spec = importlib.util.spec_from_file_location("_test_profile", C.ROOT / "scripts/game/journey_input_profile.py")
P = importlib.util.module_from_spec(spec)
spec.loader.exec_module(P)
asset = lambda name: "/Game/SeaplaneVR/Input/Journey/" + name + "." + name
types = {"BOOLEAN": 0, "AXIS1D": 1, "AXIS2D": 2}
signatures = [str(i) + "|IA_" + action + "|" + key + "|" + ",".join(mods)
              for i, (semantic, _) in enumerate(P.CONTEXTS) for action, key, mods in P.MAPPINGS[semantic]]
native_source = (C.ROOT / "unreal/SeaplaneVR/Source/SeaplaneVR/Private/Journey/SeaplaneJourneyBootObserver.cpp").read_text(encoding="utf-8")
native_checks = set(re.findall(r'(?:Check|Checks->SetBoolField)\(TEXT\("([^"]+)"\)', native_source))
assert native_checks == C.NATIVE_CHECKS and len(native_checks) == 19
checks.append("consumer matches all nineteen native check identities")
mapping_source = (C.ROOT / "unreal/SeaplaneVR/Source/SeaplaneVR/Private/Journey/SeaplaneJourneyBootMappings.h").read_text(encoding="utf-8")
assert sorted(re.findall(r'TEXT\("([0-9]+\|[^"]+)"\)', mapping_source)) == sorted(signatures)
checks.append("compiled mapping header matches current canonical63")
pass_case("current production default and nine-map cook config", lambda: C.config_contract(C.ROOT))

gate_root = C.ROOT / "gates"
fixture = Path(tempfile.mkdtemp(prefix="journey-package-host-controls-", dir=gate_root))
try:
    archive_root = fixture / "archive"
    archive_root.mkdir()
    refuse("empty archive root", lambda: C.platform_archive(archive_root))
    (archive_root / "Windows").mkdir()
    pass_case("native Windows archive nesting", lambda: C.require(
        C.platform_archive(archive_root) == archive_root / "Windows", "Wrong platform archive"))
    (archive_root / "foreign.exe").write_bytes(b"fixture")
    refuse("mixed archive root", lambda: C.platform_archive(archive_root))
    platform = archive_root / "Windows"
    for name in ("SeaplaneVR.exe", "SeaplaneVR/Binaries/Win64/SeaplaneVR.exe",
                 "Manifest_UFSFiles_Win64.txt", "SeaplaneVR/Content/Paks/SeaplaneVR-Windows.pak",
                 "SeaplaneVR/Content/Paks/SeaplaneVR-Windows.utoc", "SeaplaneVR/Content/Paks/SeaplaneVR-Windows.ucas"):
        path = platform / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(b"package fixture")
    manifest = platform / "Manifest_NonUFSFiles_Win64.txt"
    manifest.write_text("SeaplaneVR.exe\t2026-09-10\n", encoding="utf-8")
    baseline = C.package_inventory(platform)
    # A valid global container must not hide a missing game container.
    for suffix in (".utoc", ".ucas"):
        (platform / ("SeaplaneVR/Content/Paks/global"+suffix)).write_bytes(b"global fixture")
    game_data = platform / "SeaplaneVR/Content/Paks/SeaplaneVR-Windows.ucas"
    game_data.unlink()
    refuse("game UCAS missing despite global UCAS", lambda: C.package_inventory(platform))
    game_data.write_bytes(b"package fixture")
    manifest.write_text("missing.dll\t2026-09-10\n", encoding="utf-8")
    refuse("missing manifested runtime DLL", lambda: C.package_inventory(platform))
    manifest.write_text("SeaplaneVR.exe\t2026-09-10\n", encoding="utf-8")
    baseline = C.package_inventory(platform)
    staged = C.relative_inventory(platform, baseline)
    pass_case("complete staged archive copy", lambda: C.check_archive_copy(platform, baseline, staged))
    changed = deepcopy(staged); changed["SeaplaneVR.exe"]["sha256"] = "0"*64
    refuse("same-length copy corruption", lambda: C.check_archive_copy(platform, baseline, changed))
    changed = deepcopy(staged); changed["missing.dll"] = dict(bytes=1,sha256="0"*64)
    refuse("missing staged file", lambda: C.check_archive_copy(platform, baseline, changed))
    for marker in ["SafeCopyFile Exception", "Failed to copy game.ucas", "There is not enough space on the disk."]:
        refuse("archive failure " + marker, lambda: C.clean_log(marker))
    runtime_manifest = platform / "Engine/Saved/Config/Windows/Manifest.ini"
    runtime_manifest.parent.mkdir(parents=True)
    runtime_manifest.write_bytes(b"generated config cache")
    pass_case("known generated engine config manifest", lambda: C.require(
        C.package_inventory(platform) == baseline, "Generated manifest altered immutable archive"))
    (runtime_manifest.parent / "foreign.dll").write_bytes(b"foreign")
    pass_case("other Engine Saved bytes remain visible", lambda: C.require(
        len(C.package_inventory(platform)) == len(baseline)+1, "Overbroad runtime exclusion"))
    from PIL import Image
    output = fixture / "runtime"
    output.mkdir()
    Image.new("RGB", (1280, 720)).save(output / "shore-startup.png")
    observed = dict(explorers=1, aircraft=1, pawns=1, flight_models=1, cameras=1,
        motion_controllers=4, player_starts=1, action_count=20, context_count=6, mapping_count=63,
        map=C.MAP, game_mode=C.MODE, input_config=asset("DA_JourneyInput"), input_validation_reason="",
        actions=[{"path": asset("IA_"+n), "value_type": types[t]} for n, t in P.ACTIONS],
        contexts=[asset(n) for _, n in P.CONTEXTS], mappings=signatures,
        active_contexts=[{"path": asset("IMC_VR_Global"), "priority": 100}, {"path": asset("IMC_UI"), "priority": 200}],
        capsule_overlap=False, floor_component="native-floor-fixture", movement_mode=0, journey_state=6,
        fade_amount=1, prompt_text="Native prompt fixture", physics_faults=0, sea_level_cm=0,
        water_provider="native-flat-fixture", water_provider_class="/Script/SeaplaneVR.FlatWaterProvider",
        shore_start_location_cm=[3581.6251525878906, -19000., 214.28243942558765],
        shore_start_rotation_xyzw=[0., 0., math.sqrt(.5), math.sqrt(.5)],
        shore_start_forward=[0., 1., 0.], shore_start_right=[-1., 0., 0.], shore_start_up=[0., 0., 1.],
        floor_impact_normal=[0., 0., 1.], walkable_floor_z=.7,
        physics_observed_generation="1", physics_observed_epoch="1", physics_first_sequence="10",
        physics_last_sequence="12", physics_sequence_delta="2", physics_distinct_samples=3,
        viewport_has_focus=True, viewport_foreground=True, viewport_width=1280, viewport_height=720,
        movement_tick_enabled=False,
        physics_first_completed_seconds=1., physics_last_completed_seconds=1.03, physics_completed_delta_seconds=.03)
    snapshot = {"run_id": "host-control", "output_directory": str(output)}
    launch = {"pid": 1234}
    native = dict(schema=C.NATIVE_SCHEMA, result="PASS", run_id="host-control", input_sha256="a"*64,
        pid=1234, expected_map=C.MAP, expected_game_mode=C.MODE, cooked_data=True,
        build_configuration="Development", output_directory=str(output), wall_elapsed_seconds=2,
        observations=observed, checks={k: True for k in C.NATIVE_CHECKS},
        capture={"path": str(output / "shore-startup.png"), "callbacks": 1, "width": 1280, "height": 720,
                 "saved": True, "requested_frame": "10", "callback_frame": "11"})
    for key in ("acceptance_eligible", "boarding_proven", "xr_controls_proven", "walking_proven",
                "prompt_pixel_legibility_proven", "visual_quality_proven"):
        native[key] = False
    validate = lambda value: C.validate_native(value, launch, snapshot, "a"*64)
    pass_case("complete scoped startup receipt accepted", lambda: validate(native))
    for name, mutate in [
        ("historical seated schema", lambda n: n.update(schema="P0_J1")),
        ("foreign process", lambda n: n.update(pid=1235)),
        ("different frozen input hash", lambda n: n.update(input_sha256="b"*64)),
        ("missing native predicate", lambda n: n["checks"].pop("authored_production_shore_start")),
        ("numeric truth cannot replace bool", lambda n: n["checks"].update(native_desktop_prompt=1)),
        ("unearned headset acceptance", lambda n: n.update(xr_controls_proven=True)),
        ("same-count wrong input mapping", lambda n: n["observations"]["mappings"].__setitem__(0, "0|wrong|F|")),
        ("extra active context", lambda n: n["observations"]["active_contexts"].append({"path": asset("IMC_OnFoot"), "priority": 10})),
        ("capsule penetration", lambda n: n["observations"].update(capsule_overlap=True)),
        ("wrong startup state", lambda n: n["observations"].update(journey_state=1)),
        ("native restart reenabled movement", lambda n: n["observations"].update(movement_mode=1)),
        ("native restart reenabled tick", lambda n: n["observations"].update(movement_tick_enabled=True)),
        ("background viewport", lambda n: n["observations"].update(viewport_foreground=False)),
        ("wrong source yaw basis", lambda n: n["observations"].update(shore_start_forward=[1., 0., 0.])),
        ("unwalkable native floor", lambda n: n["observations"].update(floor_impact_normal=[1., 0., 0.])),
        ("single stale physics sample", lambda n: n["observations"].update(physics_distinct_samples=1)),
        ("inconsistent physics progression", lambda n: n["observations"].update(physics_sequence_delta="9")),
        ("nonfinite native timing", lambda n: n.update(wall_elapsed_seconds=float("nan"))),
        ("duplicate screenshot callback", lambda n: n["capture"].update(callbacks=2)),
        ("callback before request", lambda n: n["capture"].update(callback_frame="9")),
        ("foreign screenshot path", lambda n: n["capture"].update(path=str(fixture / "other.png"))),
    ]:
        changed = deepcopy(native)
        mutate(changed)
        refuse(name, lambda: validate(changed))
    cooked = fixture / "cooked"
    paths = [cooked / "SeaplaneVR/Content/SeaplaneVR/Maps" / (n+".umap") for n in C.MAPS]
    paths += [cooked / "SeaplaneVR/Content" / n for n in C.input_package_names(C.ROOT)]
    input_count = len(paths)
    paths += [cooked / n for n in C.TELEPORT_PACKAGES]
    for path in paths:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(b"host fixture")
    cooked_rows = C.rows(paths)
    response = "\n".join('"'+str(p)+'" "../../../fixture"' for p in paths)
    cook = lambda text: C.cook_response_contract(text, cooked, cooked_rows, C.ROOT)
    pass_case("nine maps,27 input and3 teleport preview packages included", lambda: cook(response))
    refuse("required cooked input missing", lambda: cook("\n".join(response.splitlines()[:input_count-1]+response.splitlines()[input_count:])))
    refuse("required teleport preview missing", lambda: cook("\n".join(response.splitlines()[:-1])))
    refuse("duplicate cook source", lambda: cook(response+"\n"+response.splitlines()[0]))
    refuse("foreign cooked source", lambda: cook(response+'\n"C:/foreign.uasset" "../../../foreign"'))
    duplicate = fixture / "duplicate.json"
    duplicate.write_text('{"result":"FAIL","result":"PASS"}', encoding="utf-8")
    refuse("duplicate JSON cannot hide failure", lambda: C.read(duplicate))
    bound = C.row(paths[0])
    paths[0].write_bytes(b"changed fixture")
    refuse("changed bound content bytes", lambda: C.current(bound))
    pass_case("exact quoted no-map CLI round trip", lambda: C.require(
        C.native_arguments('"-flat" "-SeaplaneJourneyBootOutput=C:/path with spaces/runtime"') ==
        ["-flat", "-SeaplaneJourneyBootOutput=C:/path with spaces/runtime"], "CLI tokenization"))
finally:
    assert fixture.resolve().parent == gate_root.resolve() and fixture.name.startswith("journey-package-host-controls-")
    shutil.rmtree(fixture)

print(json.dumps({"status": "JOURNEY_PACKAGE_HOST_CONTROLS_PASS", "count": len(checks),
                  "engines_started": 0, "checks": checks}))
