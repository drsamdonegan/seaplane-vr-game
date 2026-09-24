"""Fixed Journey Development package provenance and read-only shore-boot consumer.

Historical P0 package/boot reports are not inputs. No engine is launched by this file.
"""
from pathlib import Path
import argparse
import hashlib
import importlib.util
import json
import math
import re
from datetime import datetime, timezone

ROOT = Path(__file__).absolute().parents[2]
MAP = "/Game/SeaplaneVR/Maps/L_IslandJourney_V1"
MODE = "/Script/SeaplaneVR.SeaplaneJourneyGameMode"
BUILD_SCHEMA = "journey-development-package-v2"
INPUT_SCHEMA = "journey-package-inputs-v1"
RUN_SCHEMA = "journey-package-launch-v1"
NATIVE_SCHEMA = "journey-packaged-shore-boot-v1"
MAPS = {"L_Boot", "L_VRTemplateBaseline", "L_VRDiagnostics", "L_IslandTraversal",
        "L_FlightTest", "L_WaterTest", "L_IntegratedTest", "L_Island", "L_IslandJourney_V1"}
SAFE_ID = re.compile(r"[A-Za-z0-9_-]{1,80}\Z")
TELEPORT_PACKAGES = (
    "SeaplaneVR/Content/SeaplaneVR/Locomotion/M_TeleportPreview.uasset",
    "Engine/Content/BasicShapes/Cylinder.uasset",
    "Engine/Content/BasicShapes/Sphere.uasset",
)
NATIVE_CHECKS = {
    "no_map_or_diagnostic_override", "development_cooked_standalone_process", "explicit_rendered_flat_mode",
    "standalone_game_world", "actual_production_map_and_mode", "world_to_meters_100",
    "one_possessed_explorer_independent_aircraft_rig", "aircraft_setup_and_mooring",
    "real_focused_1280x720_viewport", "native_supported_nonpenetrating_capsule",
    "suspended_startup_full_fade", "native_desktop_prompt", "exact_20_actions_6_contexts_63_mappings",
    "only_global100_ui200_active", "active_flat_water_zero", "engine_off_neutral_router",
    "completed_faultfree_neutral_physics", "authored_production_shore_start",
    "observed_completed_physics_advance",
}


def require(value, message):
    if not value:
        raise ValueError(message)


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, "Duplicate JSON key: " + key)
        result[key] = value
    return result


def read(path):
    return json.loads(Path(path).read_text(encoding="utf-8-sig"), object_pairs_hook=unique_object,
                      parse_constant=lambda x: (_ for _ in ()).throw(ValueError("Nonfinite JSON: " + x)))


def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def write_new(path, value):
    with Path(path).open("xb") as stream:
        stream.write(encoded(value))


def row(path):
    path = Path(path).absolute()
    before = path.stat()
    require(path.is_file(), "Not a file: " + str(path))
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(4 * 1024 * 1024), b""):
            digest.update(block)
    after = path.stat()
    require((before.st_size, before.st_mtime_ns) == (after.st_size, after.st_mtime_ns),
            "File changed during snapshot: " + str(path))
    return {"path": str(path), "bytes": after.st_size, "sha256": digest.hexdigest()}


def current(record):
    require(row(record["path"]) == record, "Artifact changed: " + str(record.get("path")))


def rows(paths):
    ordered = sorted({Path(p).absolute() for p in paths}, key=lambda p: str(p).casefold())
    require(len({str(p).casefold() for p in ordered}) == len(ordered), "Case-shadowed file inventory")
    return [row(p) for p in ordered]


def tree(path):
    path = Path(path)
    require(path.is_dir(), "Required directory missing: " + str(path))
    return [p for p in path.rglob("*") if p.is_file()]


def source_inventory(root, engine):
    project = root / "unreal/SeaplaneVR"
    paths = [project / "SeaplaneVR.uproject"]
    for name in ("Source", "Config", "Content", "BuildScripts"):
        paths.extend(p for p in tree(project / name) if "__pycache__" not in p.parts and p.suffix != ".pyc")
    for path in tree(project / "Plugins"):
        rel = path.relative_to(project / "Plugins")
        if (path.suffix == ".uplugin" or {"Source", "Config", "Content"} & set(rel.parts)) and "__pycache__" not in path.parts and path.suffix != ".pyc":
            paths.append(path)
    # Fixed host producers/consumer and runtime selection/input contract. Runtime
    # C++ and every project Content package are already included above.
    for name in ("journey_package_check.py", "build_journey_package.ps1",
                 "run_journey_package_boot.ps1", "journey_client_evidence.ps1",
                 "runtime_target.ps1", "journey_input_profile.py", "env.json"):
        paths.append(root / "scripts/game" / name)
    for name in ("Build/Build.version", "Build/BatchFiles/Build.bat", "Build/BatchFiles/RunUAT.bat"):
        paths.append(engine / "Engine" / name)
    return rows(paths)


def config_contract(root):
    project = root / "unreal/SeaplaneVR"
    engine = (project / "Config/DefaultEngine.ini").read_text(encoding="utf-8-sig")
    game = (project / "Config/DefaultGame.ini").read_text(encoding="utf-8-sig")
    for key, value in (("GameDefaultMap", MAP), ("LocalMapOptions", "?game=" + MODE),
                       ("GlobalDefaultGameMode", "/Script/SeaplaneVR.SeaplaneVRGameModeBase")):
        require(re.findall(r"^" + key + r"=(.*)$", engine, re.M) == [value], "Wrong/duplicate " + key)
    configured = re.findall(r'^\+MapsToCook=\(FilePath="([^"]+)"\)\s*$', game, re.M)
    require(len(configured) == 9 and set(configured) == {"/Game/SeaplaneVR/Maps/" + n for n in MAPS},
            "Development cook requires exact current nine-map catalogue")
    require(re.findall(r"^bStartInVR=(.*)$", game, re.M) == ["True"], "StartInVR policy differs")
    require(game.count('+DirectoriesToAlwaysCook=(Path="/Game/SeaplaneVR/Locomotion")') == 1,
            "Runtime-loaded teleport preview directory must be cooked exactly once")


def engine_contract(engine):
    value = read(engine / "Engine/Build/Build.version")
    require((value["MajorVersion"], value["MinorVersion"], value["PatchVersion"]) == (5, 8, 2)
            and value["Changelist"] == 56702186, "Wrong reviewed engine version/changelist")


def prepare_build(root, engine, archive, directory):
    config_contract(root)
    engine_contract(engine)
    require(not archive.exists(), "Package archive must be a new path")
    write_new(directory / "build-inputs.json", {
        "schema": INPUT_SCHEMA, "scope": "pre_package_complete_sources", "root": str(root),
        "engine": str(engine), "archive": str(archive), "created_utc": datetime.now(timezone.utc).isoformat(),
        "sources": source_inventory(root, engine),
    })


def source_unchanged(snapshot):
    require(snapshot["schema"] == INPUT_SCHEMA, "Wrong input snapshot schema")
    require(Path(snapshot["root"]).absolute() == ROOT, "Source snapshot belongs to another checkout")
    actual = source_inventory(Path(snapshot["root"]), Path(snapshot["engine"]))
    require(actual == snapshot["sources"], "Complete source/config/content/tool inventory changed")


def input_package_names(root):
    spec = importlib.util.spec_from_file_location("_package_journey_inputs", root / "scripts/game/journey_input_profile.py")
    profile = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(profile)
    require(len(profile.ACTIONS) == 20 and len(profile.CONTEXTS) == 6
            and sum(map(len, profile.MAPPINGS.values())) == 63, "Current input catalogue changed")
    return ["SeaplaneVR/Input/Journey/" + n + ".uasset" for n in
            (["IA_" + n for n, _ in profile.ACTIONS] + [n for _, n in profile.CONTEXTS] + ["DA_JourneyInput"])]


def cook_response_contract(text, cooked_root, cooked_rows, root):
    known = {str(Path(r["path"]).absolute()).casefold(): r for r in cooked_rows}
    included = set()
    for line in text.splitlines():
        match = re.match(r'^"([^"]+)"\s+"([^"]+)"', line)
        if not match:
            continue
        path = Path(match.group(1)).absolute()
        if path.suffix.lower() not in (".uasset", ".umap"):
            continue
        require(str(path).casefold() in known, "IoStore response package is outside exact cooked inventory: " + str(path))
        require(str(path).casefold() not in included, "Duplicate IoStore package source")
        included.add(str(path).casefold())
    expected = [cooked_root / "SeaplaneVR/Content/SeaplaneVR/Maps" / (n + ".umap") for n in MAPS]
    expected += [cooked_root / "SeaplaneVR/Content" / n for n in input_package_names(root)]
    expected += [cooked_root / n for n in TELEPORT_PACKAGES]
    require(all(str(p.absolute()).casefold() in included for p in expected),
            "Cook response is missing a current Journey map, input package or teleport preview dependency")
    return {"package_count": len(included), "required_map_count": 9, "journey_input_packages": 27,
            "teleport_preview_packages": len(TELEPORT_PACKAGES)}


def package_inventory(archive):
    # The game may create Saved config/cache files on boot. These are runtime
    # outputs, never part of the cooked executable/container provenance. UE5.8
    # also writes the exact Engine Saved Manifest.ini observed in boot1. Other
    # Engine/Saved files remain inventoried; this is not a blanket exclusion.
    result = rows(p for p in tree(archive)
                  if p.relative_to(archive).parts[:2] != ("SeaplaneVR", "Saved")
                  and p.relative_to(archive).as_posix() != "Engine/Saved/Config/Windows/Manifest.ini")
    paths = {Path(r["path"]).relative_to(archive).as_posix() for r in result}
    require({"SeaplaneVR.exe", "SeaplaneVR/Binaries/Win64/SeaplaneVR.exe",
             "Manifest_UFSFiles_Win64.txt", "Manifest_NonUFSFiles_Win64.txt"} <= paths,
            "Archive executable/manifest missing")
    require({"SeaplaneVR/Content/Paks/SeaplaneVR-Windows" + suffix
             for suffix in (".pak", ".utoc", ".ucas")} <= paths, "Game containers incomplete")
    for name in paths:
        if Path(name).suffix.lower() == ".utoc":
            require(Path(name).with_suffix(".ucas").as_posix() in paths,
                    "IoStore data missing for " + name)
    entries = (archive / "Manifest_NonUFSFiles_Win64.txt").read_text(encoding="utf-8-sig").splitlines()
    require(entries, "Empty NonUFS archive manifest")
    for entry in entries:
        name = entry.split("\t", 1)[0].replace("\\", "/")
        require(name in paths, "Manifested archive file missing: " + name)
    require(all(r["bytes"] > 0 for r in result if Path(r["path"]).suffix.lower()
                in (".pak", ".utoc", ".ucas", ".dll", ".exe")), "Empty runtime payload")
    return result


def relative_inventory(root, inventory):
    result = {}
    for record in inventory:
        name = Path(record["path"]).relative_to(root).as_posix()
        require(name not in result, "Duplicate inventory path")
        result[name] = {k: record[k] for k in ("bytes", "sha256")}
    return result


def check_archive_copy(archive, inventory, staged):
    require(relative_inventory(archive, inventory) == staged,
            "Archive differs from complete staged files (missing, extra or changed bytes)")


def platform_archive(archive_root):
    # BuildCookRun -archive writes a platform folder on the reviewed UE5.8
    # installation. Old manually arranged LocalBuilds are not this contract.
    require(archive_root.is_dir() and {p.name for p in archive_root.iterdir()} == {"Windows"},
            "Expected exactly one fresh Windows platform archive")
    return archive_root / "Windows"


def clean_log(text):
    require(not re.search(r"(?im)Fatal error:|Assertion failed:|Ensure condition failed|Unhandled Exception|"
                          r"Access violation|Log[^\r\n]*:\s*(?:Error|Fatal):|"
                          r"SafeCopyFile Exception|Failed to copy |not enough space on the disk|"
                          r"(?:Failed to (?:load|find)|Missing) (?:asset|package)|"
                          r"JOURNEY_BOOT_REFUSED|JOURNEY_INPUT_NOT_READY|"
                          r"GPU Crashed|DXGI_ERROR_DEVICE_(?:REMOVED|HUNG|RESET)", text),
            "Native error, missing dependency or refused Journey boot")


def finish_build(root, directory):
    snapshot_path = directory / "build-inputs.json"
    snapshot = read(snapshot_path)
    source_unchanged(snapshot)
    process = read(directory / "build-process.json")
    require(process["schema"] == "journey-package-build-process-v1" and process["result"] == "PASS"
            and process["native_exit_code"] == 0 and type(process["native_exit_code"]) is int
            and process["redirects_drained"] is True and process["timed_out"] is False
            and not process["finalization_errors"], "Owned package build process did not complete cleanly")
    require(process["arguments"].count("-LooseCookEvidence") == 1,
            "Build must retain loose cooked bytes for provenance")
    log = (directory / "build.log").read_text(encoding="utf-8-sig", errors="replace")
    require(all(x in log for x in ("BUILD SUCCESSFUL", "AutomationTool exiting with ExitCode=0 (Success)",
                                  "PACKAGE_WIN64_DONE Development")), "Package build completion markers missing")
    clean_log(log + (directory / "build.stderr.log").read_text(encoding="utf-8-sig", errors="replace"))
    archive = platform_archive(Path(snapshot["archive"]))
    cooked_root = root / "unreal/SeaplaneVR/Saved/Cooked/Windows"
    cooked = rows(tree(cooked_root))
    response = Path(snapshot["engine"]) / "Engine/Programs/AutomationTool/Saved/ResponseFiles/PakListIoStore_SeaplaneVR-Windows.txt"
    started = datetime.fromisoformat(process["launch_utc"]).timestamp()
    require(response.stat().st_mtime >= started - 2, "IoStore response predates this owned build")
    response_bytes = response.read_bytes()
    response_copy = directory / "cook-response.txt"
    with response_copy.open("xb") as stream:
        stream.write(response_bytes)
    require(response.read_bytes() == response_bytes, "IoStore response changed during capture")
    cook = cook_response_contract(response_bytes.decode("utf-8-sig"), cooked_root, cooked, root)
    packages = package_inventory(archive)
    staged_root = root / "unreal/SeaplaneVR/Saved/StagedBuilds/Windows"
    staged = relative_inventory(staged_root, package_inventory(staged_root))
    check_archive_copy(archive, packages, staged)
    staged_copy = directory / "staged-files.json"
    write_new(staged_copy, staged)
    require(all(Path(r["path"]).stat().st_mtime >= started - 2 for r in packages
                if Path(r["path"]).suffix.lower() in (".pak", ".utoc", ".ucas")),
            "A package container predates this build")
    write_new(directory / "package.json", {
        "schema": BUILD_SCHEMA, "result": "PASS", "scope": "build_cook_archive_only",
        "whole_game_acceptance": False, "root": str(root), "archive": str(archive),
        "snapshot": row(snapshot_path), "build_process": row(directory / "build-process.json"),
        "logs": rows([directory / "build.log", directory / "build.stderr.log"]),
        "cook_response": row(response_copy), "cooked_root": str(cooked_root), "cooked": cooked,
        "cook_contract": cook, "package_files": packages, "staged_inventory": row(staged_copy),
    })


def check_package(package_path):
    package = read(package_path)
    require(package["schema"] == BUILD_SCHEMA and package["result"] == "PASS"
            and package["scope"] == "build_cook_archive_only" and package["whole_game_acceptance"] is False,
            "Not a current Journey package receipt")
    for record in [package["snapshot"], package["build_process"], package["cook_response"], package["staged_inventory"], *package["logs"]]:
        current(record)
    clean_log("\n".join(Path(r["path"]).read_text(encoding="utf-8-sig", errors="replace") for r in package["logs"]))
    snapshot = read(package["snapshot"]["path"])
    source_unchanged(snapshot)
    require(Path(package["archive"]) == platform_archive(Path(snapshot["archive"])),
            "Package path differs from the owned platform archive")
    process = read(package["build_process"]["path"])
    require(process["schema"] == "journey-package-build-process-v1" and process["result"] == "PASS"
            and type(process["native_exit_code"]) is int and process["native_exit_code"] == 0
            and process["redirects_drained"] is True and process["timed_out"] is False
            and not process["finalization_errors"], "Package process evidence is not a clean completed build")
    require(process["arguments"].count("-LooseCookEvidence") == 1,
            "Package did not retain loose cooked bytes")
    require(rows(tree(Path(package["cooked_root"]))) == package["cooked"], "Cooked inventory changed")
    require(cook_response_contract(Path(package["cook_response"]["path"]).read_text(encoding="utf-8-sig"),
            Path(package["cooked_root"]), package["cooked"], ROOT) == package["cook_contract"],
            "Required cooked map/input inventory differs")
    require(package_inventory(Path(package["archive"])) == package["package_files"], "Archive inventory changed")
    check_archive_copy(Path(package["archive"]), package["package_files"], read(package["staged_inventory"]["path"]))
    return package


def prepare_run(package_path, directory, run_id):
    require(SAFE_ID.fullmatch(run_id), "Unsafe run ID")
    package = check_package(package_path)
    require(not (directory / "runtime").exists(), "Native output directory already exists")
    write_new(directory / "run-inputs.json", {
        "schema": INPUT_SCHEMA, "scope": "current_package_shore_boot", "run_id": run_id,
        "package": row(package_path), "build_snapshot": package["snapshot"],
        "runtime_executable": row(Path(package["archive"]) / "SeaplaneVR/Binaries/Win64/SeaplaneVR.exe"),
        "output_directory": str(directory / "runtime"),
    })


def expected_arguments(snapshot, input_hash, directory):
    return ["-SeaplaneJourneyBootObserver", "-SeaplaneJourneyBootRunId=" + snapshot["run_id"],
            "-SeaplaneJourneyBootOutput=" + snapshot["output_directory"],
            "-SeaplaneJourneyBootInputHash=" + input_hash, "-flat", "-NoHMD",
            "-windowed", "-ResX=1280", "-ResY=720", "-ForceRes", "-nosound", "-nop4", "-nosplash",
            "-stdout", "-FullStdOutLogOutput", "-FORCELOGFLUSH", "-abslog=" + str(directory / "runtime.log")]


def native_arguments(text):
    # Launch arguments are quoted as whole strings and forbid embedded quotes,
    # CR/LF or a trailing backslash. This fixed subset needs no shell expansion.
    tokens = re.findall(r'"[^"]*"|\S+', text)
    require(all(t.count('"') in (0, 2) and ('"' not in t or (t.startswith('"') and t.endswith('"')))
                for t in tokens), "Native CLI is outside the launcher's quoted-argument subset")
    return [t[1:-1] if t.startswith('"') else t for t in tokens]


def validate_input_observation(observed, root):
    spec = importlib.util.spec_from_file_location("_package_expected_inputs", root / "scripts/game/journey_input_profile.py")
    profile = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(profile)
    prefix = "/Game/SeaplaneVR/Input/Journey/"
    asset = lambda n: prefix + n + "." + n
    types = {"BOOLEAN": 0, "AXIS1D": 1, "AXIS2D": 2}
    require(observed["input_config"] == asset("DA_JourneyInput") and observed["input_validation_reason"] == "",
            "Runtime input config identity/validation differs")
    require(observed["actions"] == [{"path": asset("IA_" + name), "value_type": types[kind]}
                                    for name, kind in profile.ACTIONS], "Runtime action paths/types differ")
    require(observed["contexts"] == [asset(name) for _, name in profile.CONTEXTS], "Runtime context identities differ")
    signatures = [str(i) + "|IA_" + action + "|" + key + "|" + ",".join(mods)
                  for i, (semantic, _) in enumerate(profile.CONTEXTS)
                  for action, key, mods in profile.MAPPINGS[semantic]]
    require(sorted(observed["mappings"]) == sorted(signatures) and len(signatures) == 63,
            "Runtime mapping signatures differ; count alone cannot pass")
    require(sorted(observed["active_contexts"], key=lambda v: v["path"]) == sorted([
        {"path": asset("IMC_VR_Global"), "priority": 100}, {"path": asset("IMC_UI"), "priority": 200}
    ], key=lambda v: v["path"]), "Active runtime mapping contexts differ")


def validate_shore_physics_observation(observed):
    def number(value):
        require(type(value) in (int, float) and math.isfinite(value), "Nonfinite/non-numeric observed value")
        return value
    def vector(key, expected, tolerance):
        actual = observed[key]
        require(type(actual) is list and len(actual) == len(expected)
                and all(abs(number(a) - b) <= tolerance for a, b in zip(actual, expected)),
                "Observed shore vector differs: " + key)
    vector("shore_start_location_cm", [3581.6251525878906, -19000., 214.28243942558765], .02)
    vector("shore_start_forward", [0., 1., 0.], 1e-6)
    vector("shore_start_right", [-1., 0., 0.], 1e-6)
    vector("shore_start_up", [0., 0., 1.], 1e-6)
    rotation = observed["shore_start_rotation_xyzw"]
    expected = [0., 0., math.sqrt(.5), math.sqrt(.5)]
    require(type(rotation) is list and len(rotation) == 4
            and any(all(abs(number(a) - sign*b) <= 1e-6 for a, b in zip(rotation, expected)) for sign in (1, -1)),
            "Observed shore quaternion differs")
    normal = observed["floor_impact_normal"]
    threshold = number(observed["walkable_floor_z"])
    require(type(normal) is list and len(normal) == 3 and 0 < threshold <= 1
            and abs(sum(number(v)**2 for v in normal) - 1) <= 1e-4 and normal[2] >= threshold,
            "Observed floor normal is not walkable")
    values = {}
    for key in ("physics_observed_generation", "physics_observed_epoch", "physics_first_sequence",
                "physics_last_sequence", "physics_sequence_delta"):
        value = observed[key]
        require(type(value) is str and re.fullmatch(r"[0-9]+", value) and int(value) > 0,
                "Missing/nonpositive physics identifier: " + key)
        values[key] = int(value)
    first = number(observed["physics_first_completed_seconds"])
    last = number(observed["physics_last_completed_seconds"])
    delta = number(observed["physics_completed_delta_seconds"])
    samples = number(observed["physics_distinct_samples"])
    require(samples >= 3 and samples == int(samples) and first >= 0 and last > first and delta > 0
            and abs((last-first)-delta) <= 1e-8
            and values["physics_last_sequence"]-values["physics_first_sequence"] == values["physics_sequence_delta"],
            "Completed physics did not observably advance")


def validate_native(native, launch, snapshot, input_hash):
    """Exact native observation checks are agreed with the observer producer."""
    require(native.get("schema") == NATIVE_SCHEMA and native.get("result") == "PASS", "Wrong/nonpassing native schema")
    require(native.get("run_id") == snapshot["run_id"] and native.get("input_sha256") == input_hash
            and native.get("pid") == launch["pid"], "Native run/hash/PID mismatch")
    observed = native["observations"]
    require(native.get("expected_map") == MAP and native.get("expected_game_mode") == MODE
            and observed.get("map") == MAP and observed.get("game_mode") == MODE
            and native.get("cooked_data") is True and native.get("build_configuration") == "Development",
            "Native process did not observe the cooked production Journey world")
    require(Path(native["output_directory"]).absolute() == Path(snapshot["output_directory"]).absolute(),
            "Native output directory differs")
    require(set(native["checks"]) == NATIVE_CHECKS and all(v is True for v in native["checks"].values()),
            "Native named predicate inventory missing, changed or red")
    for key in ("acceptance_eligible", "boarding_proven", "xr_controls_proven", "walking_proven",
                "prompt_pixel_legibility_proven", "visual_quality_proven"):
        require(native.get(key) is False, "Unexpected broader native acceptance: " + key)
    elapsed = native["wall_elapsed_seconds"]
    require(type(elapsed) in (int, float) and math.isfinite(elapsed) and 1 <= elapsed <= 30,
            "Native observation duration outside bounded contract")
    expected_counts = {"explorers": 1, "aircraft": 1, "pawns": 1, "flight_models": 1, "cameras": 1,
                       "motion_controllers": 4, "player_starts": 1,
                       "action_count": 20, "context_count": 6, "mapping_count": 63}
    require(all(type(observed.get(k)) in (int, float) and observed[k] == v for k, v in expected_counts.items()),
            "Native scene/input counts disagree")
    require(observed["capsule_overlap"] is False and observed["floor_component"]
            and observed["movement_mode"] == 0 and observed["journey_state"] == 6 and .99 <= observed["fade_amount"] <= 1
            and observed["prompt_text"] and observed["physics_faults"] == 0 and observed["sea_level_cm"] == 0,
            "Observed startup/floor/physics values disagree")
    require(observed["viewport_has_focus"] is True and observed["viewport_foreground"] is True
            and observed["viewport_width"] == 1280 and observed["viewport_height"] == 720
            and observed["movement_tick_enabled"] is False,
            "Observed viewport focus/dimensions or suspended movement tick disagree")
    require(observed["water_provider"] and observed["water_provider_class"] == "/Script/SeaplaneVR.FlatWaterProvider",
            "Observed water provider class absent/wrong")
    validate_shore_physics_observation(observed)
    validate_input_observation(observed, ROOT)
    capture = native["capture"]
    require(capture["callbacks"] == 1 and capture["width"] == 1280 and capture["height"] == 720
            and capture["saved"] is True
            and int(capture["callback_frame"]) >= int(capture["requested_frame"]) > 0,
            "Owned native viewport callback missing/invalid")
    require(Path(capture["path"]).absolute() == Path(snapshot["output_directory"]) / "shore-startup.png",
            "Screenshot path is not the owned output")
    # Frame is intentionally the real initial fade/HUD, not a fabricated scenic
    # camera. Only decoding/dimensions are checked; there is no color-quality gate.
    from PIL import Image
    with Image.open(capture["path"]) as image:
        require(image.format == "PNG" and image.size == (1280, 720), "PNG dimensions/format disagree")
        image.load()


def finish_run(directory):
    snapshot_path = directory / "run-inputs.json"
    snapshot = read(snapshot_path)
    require(snapshot["schema"] == INPUT_SCHEMA and snapshot["scope"] == "current_package_shore_boot", "Wrong run inputs")
    current(snapshot["package"])
    package = check_package(Path(snapshot["package"]["path"]))
    require(snapshot["build_snapshot"] == package["snapshot"]
            and snapshot["runtime_executable"] == row(Path(package["archive"]) / "SeaplaneVR/Binaries/Win64/SeaplaneVR.exe")
            and Path(snapshot["output_directory"]).absolute() == directory / "runtime",
            "Run snapshot does not bind the package's inner executable and owned directory")
    launch = read(directory / "launch.json")
    require(launch["schema"] == RUN_SCHEMA and launch["native_exit_code"] == 0
            and type(launch["native_exit_code"]) is int and launch["redirects_drained"] is True
            and launch["timed_out"] is False and not launch["finalization_errors"], "Owned native process failed")
    require(launch["input_sha256"] == row(snapshot_path)["sha256"], "Launch snapshot hash changed")
    require(launch["result"] == "PASS" and launch["run_id"] == snapshot["run_id"]
            and launch["executable"] == snapshot["runtime_executable"]["path"]
            and launch["arguments"] == expected_arguments(snapshot, launch["input_sha256"], directory),
            "Launch executable or exact no-map command differs")
    native_path = directory / "runtime/result.json"
    native = read(native_path)
    validate_native(native, launch, snapshot, row(snapshot_path)["sha256"])
    require(native_arguments(native["command_line"]) == launch["arguments"], "Native CLI differs from owned invocation")
    logs = [directory / "runtime.log", directory / "stdout.log", directory / "stderr.log"]
    for path in logs:
        clean_log(path.read_text(encoding="utf-8-sig", errors="replace"))
    log = logs[0].read_text(encoding="utf-8-sig", errors="replace")
    markers = re.findall(r"JOURNEY_BOOT_OBSERVER_COMPLETE run_id=(\S+) result=(PASS|FAIL) input_sha256=(\S+) evidence=([^\r\n]+?) receipt_written=(\d+)", log)
    require(len(markers) == 1 and markers[0][:3] == (snapshot["run_id"], "PASS", launch["input_sha256"])
            and Path(markers[0][3]).absolute() == native_path.parent.absolute() and markers[0][4] == "1",
            "Native completion marker is missing, duplicated or unbound")
    start = datetime.fromisoformat(launch["launch_utc"]).timestamp()
    end = datetime.fromisoformat(launch["completed_utc"]).timestamp()
    require(0 < end - start <= 100 and type(launch["pid"]) is int and launch["pid"] > 0,
            "Invalid owned process PID/duration")
    for path in [native_path, directory / "runtime/shore-startup.png", *logs]:
        require(start - 1 <= path.stat().st_mtime <= end + 1, "Native output outside owned run interval")
    write_new(directory / "verification.json", {
        "schema": "journey-package-shore-verification-v1", "result": "PASS",
        "scope": "cooked_shore_startup_readiness_only", "whole_game_acceptance": False,
        "boarding_acceptance": False, "psvr2_acceptance": False, "pixel_quality_acceptance": False,
        "inputs": row(snapshot_path), "launch": row(directory / "launch.json"), "native": row(native_path),
        "screenshot": row(directory / "runtime/shore-startup.png"), "logs": rows(logs),
    })


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operation", choices=("prepare-build", "finish-build", "prepare-run", "finish-run"))
    parser.add_argument("--directory", type=Path, required=True)
    parser.add_argument("--engine", type=Path)
    parser.add_argument("--archive", type=Path)
    parser.add_argument("--package", type=Path)
    parser.add_argument("--run-id")
    args = parser.parse_args()
    directory = args.directory.absolute()
    require(directory.is_dir(), "Host must create the unique run parent first")
    try:
        if args.operation == "prepare-build":
            prepare_build(ROOT, args.engine.absolute(), args.archive.absolute(), directory)
        elif args.operation == "finish-build":
            finish_build(ROOT, directory)
        elif args.operation == "prepare-run":
            prepare_run(args.package.absolute(), directory, args.run_id)
        else:
            finish_run(directory)
    except Exception as error:
        failure = directory / (args.operation + "-failure.json")
        if not failure.exists():
            write_new(failure, {"schema": "journey-package-host-failure-v1", "operation": args.operation,
                               "result": "FAIL", "whole_game_acceptance": False,
                               "error": type(error).__name__ + ": " + str(error)})
        raise
    print("JOURNEY_PACKAGE_HOST " + args.operation + " completed")


if __name__ == "__main__":
    main()
