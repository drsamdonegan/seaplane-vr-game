"""Pure contract for the one reviewed navigation scene replacement; no Unreal calls."""
from collections import Counter
from copy import deepcopy
import hashlib
import json
import math
from pathlib import Path
import re

SOURCE = "/Game/SeaplaneVR/Maps/L_Island"
DEST = "/Game/SeaplaneVR/Maps/L_IslandJourney_V1"
SOURCE_WORLD = SOURCE + ".L_Island"
DEST_WORLD = DEST + ".L_IslandJourney_V1"
ARCHIVE = "docs/audits/2026-09-05-navigation-scene/engine"
MANIFEST_SHA = "32e95cfb763dd0d14035edf4a7e4a991b89dcebead65cac13caf6a14f67443f4"
OBSERVATION_FILE = "gates/mcp/navigation-scene-audit-1/builder.json"
OBSERVATION_SHA = "c58dd0212593b2bc8ef1a8ea615df48bf02835790ec821ec53319aa895428a86"
SOURCE_SHA = "7ad26db25263392381d7155b7e6d8d90f6ba68ef08ad397d18ad37dfb8ad343f"
HERO = SOURCE_WORLD + ":PersistentLevel.StaticMeshActor_2345"
START = SOURCE_WORLD + ":PersistentLevel.PlayerStart_0"
SETTINGS = SOURCE_WORLD + ":PersistentLevel.WorldSettings"
TIMBER = "/Game/Generated/Island/Materials/M_Island_Timber.M_Island_Timber"
TIMBER_SHA = "732268b4e9d61ce0f5e5dd99b2b7993a76294774f59cc9e18e1c0085538ae89d"
FIXTURE_AUDIT_RUN = "p1j-corrected-fixture-fresh-audit-1"
FIXTURE_AUDIT_SHA = "f64d9c3d88047ab9fdf7d937600bde8b79f78ab93fc41254edc0bbec8d3e7389"
FIXTURE_BINDINGS_SHA = "395d20b2e48a527d9e7d42b8389c9512481d7b85b72eca32fd7e0f99fc45fe6e"
OLD_ROLES = {"gen:sector": 22, "gen:prop": 26, "gen:colq": 44, "gen:colv": 3, "gen:veg": 41}
IDENTITY = [0., 0., 0., 0., 0., 0., 1., 1., 1., 1.]


def require(ok, message):
    if not ok:
        raise ValueError(message)


def encoded(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def digest(value):
    return hashlib.sha256(encoded(value)).hexdigest()


def sha(path):
    with Path(path).open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8-sig"))


def safe_id(value):
    require(isinstance(value, str) and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,79}", value), "Explicit safe run ID required")
    return value


def package_file(root, package):
    require(package.startswith("/Game/") and "." not in package and ".." not in package, "Expected canonical /Game package")
    extension = ".umap" if package in (SOURCE, DEST, "/Game/SeaplaneVR/Maps/L_JourneyClientFixture") else ".uasset"
    return Path(root) / "unreal/SeaplaneVR/Content" / (package[6:] + extension)


def remap(value):
    """Only the exact source World prefix changes; asset and external paths do not."""
    if isinstance(value, str):
        return DEST_WORLD + value[len(SOURCE_WORLD):] if value == SOURCE_WORLD or value.startswith(SOURCE_WORLD + ":") else value
    if isinstance(value, list):
        return [remap(v) for v in value]
    if isinstance(value, dict):
        return {remap(k): remap(v) for k, v in value.items()}
    return value


def stable_color_repr(value):
    """Historical Python Color repr embeds an allocation address, not saved state.

    Strip only that address from the two observed color struct forms. Preserve
    the type and complete field payload byte-for-byte; arbitrary strings stay exact.
    """
    if isinstance(value, str):
        match = re.fullmatch(r"<Struct '(Color|LinearColor)' \((?:0x[0-9A-Fa-f]+|native)\) (\{[^<>]+\})>", value)
        if match:
            return "<Struct '" + match.group(1) + "' " + match.group(2) + ">"
    return value


def equal(actual, expected, label="state"):
    if isinstance(expected, dict):
        require(isinstance(actual, dict) and actual.keys() == expected.keys(), label + ": field inventory differs")
        for key in expected:
            equal(actual[key], expected[key], label + "." + key)
    elif isinstance(expected, list):
        require(isinstance(actual, list) and len(actual) == len(expected), label + ": list inventory differs")
        for i, (a, e) in enumerate(zip(actual, expected)):
            equal(a, e, label + "[" + str(i) + "]")
    elif isinstance(expected, (int, float)) and not isinstance(expected, bool):
        require(isinstance(actual, (int, float)) and not isinstance(actual, bool) and math.isfinite(actual)
                and abs(actual - expected) <= 1e-6, label + ": numeric value differs")
    else:
        require(type(actual) is type(expected) and stable_color_repr(actual) == stable_color_repr(expected),
                label + ": value differs (actual=" + repr(actual)[:300] + ", expected=" + repr(expected)[:300] + ")")


def selection(observation):
    actors, editable = observation["actors"], set(observation["editor_actor_paths"])
    require(len(actors) == 307 and len(editable) == 300 and editable <= actors.keys(), "Expected archived300+7 inventory")
    retired = observation["retirement_proposal"]["actor_paths"]
    require(len(retired) == len(set(retired)) == 136 and set(retired) <= editable, "Exact136 proposal required")
    actual, counts = [], Counter()
    for path, actor in actors.items():
        roles = [tag for tag in actor["tags"] if tag.startswith("gen:")]
        require(len(roles) <= 1, "Ambiguous generated actor identity")
        if roles and roles[0] in OLD_ROLES:
            actual.append(path)
            counts[roles[0]] += 1
    require(set(actual) == set(retired) and dict(counts) == OLD_ROLES, "Retirement proposal differs from measured actor roles")
    hero = actors[HERO]
    require(hero["class"] == "/Script/Engine.StaticMeshActor" and hero["label"] == "Hero_Seaplane"
            and hero["tags"] == [] and HERO in editable and HERO not in retired, "Explicit old aircraft selection differs")
    require([p for p, a in actors.items() if a["label"] == "Hero_Seaplane"] == [HERO], "Ambiguous old display aircraft")
    require([p for p, a in actors.items() if a["class"] == "/Script/Engine.PlayerStart"] == [START], "Exactly the existing PlayerStart required")
    result = sorted([*retired, HERO])
    require(len(result) == 137 and len(set(actors) - set(result)) == 170, "Replacement/protected arithmetic differs")
    return result


def archive(root):
    folder = Path(root) / ARCHIVE
    manifest, evidence = folder / "manifest.json", folder / OBSERVATION_FILE
    require(sha(manifest) == MANIFEST_SHA and sha(evidence) == OBSERVATION_SHA, "Fixed source scene archive changed")
    payloads = load(manifest)["payloads"]
    bindings = {str(manifest): MANIFEST_SHA}
    for row in payloads:
        path = (folder / row["archive"]).resolve()
        require(path.is_relative_to(folder.resolve()) and path.stat().st_size == row["bytes"] and sha(path) == row["sha256"], "Scene archive payload differs")
        bindings[str(path)] = row["sha256"]
    report = load(evidence)
    require(report["ok"] is True and report["result"] == "PASS"
            and report["status"] == "OBSERVABLE_NAVIGATION_SCENE_AUDIT_COMPLETE" and report["acceptance_eligible"] is False,
            "Wrong source scene observation")
    require(report["before"] == report["after"] and report["before"]["world"] == SOURCE_WORLD
            and report["before"]["dirty_packages"] == [], "Source scene was not a clean read-only snapshot")
    selection(report["observation"])
    for package, row in report["current_referenced_package_sha256"].items():
        path = package_file(root, package)
        require(sha(path) == row["sha256"], "Protected source package changed: " + package)
        bindings[str(path)] = row["sha256"]
    require(sha(package_file(root, SOURCE)) == SOURCE_SHA, "Protected source map changed")
    timber = package_file(root, TIMBER.split(".")[0])
    require(sha(timber) == TIMBER_SHA, "Reviewed placeholder timber material changed")
    bindings[str(timber)] = TIMBER_SHA
    return report, bindings


def multiply(a, b):
    ax, ay, az, aw = a
    bx, by, bz, bw = b
    return [aw*bx+ax*bw+ay*bz-az*by, aw*by-ax*bz+ay*bw+az*bx,
            aw*bz+ax*by-ay*bx+az*bw, aw*bw-ax*bx-ay*by-az*bz]


def compose(parent, local):
    q = parent[3:7]
    p = [local[i] * parent[7+i] for i in range(3)] + [0]
    r = multiply(multiply(q, p), [-q[0], -q[1], -q[2], q[3]])
    return [parent[i]+r[i] for i in range(3)] + multiply(q, local[3:7]) + [parent[7+i]*local[7+i] for i in range(3)]


def expected_observation(observation, assembled=False, start_pose=None, authored_sha=None):
    """Exact protected fields, with only the reviewed Start pose/WorldSettings tag edits."""
    out = remap({key: deepcopy(observation[key]) for key in ("actors", "components")})
    if not assembled:
        return out
    for path in selection(observation):
        actor = out["actors"].pop(remap(path))
        for component in actor["components"]:
            del out["components"][component]
    require(len(start_pose) == 10 and len(authored_sha) == 64, "Explicit source Start pose/authored identity required")
    start = out["actors"][remap(START)]
    start["world_transform"] = list(start_pose)
    for path in start["components"]:
        row = out["components"][path]
        if row["attach_parent"] is None:
            row["relative_transform"] = list(start_pose)
            row["world_transform"] = list(start_pose)
    pending = {p for p in start["components"] if out["components"][p]["attach_parent"] is not None}
    while pending:
        ready = [p for p in pending if out["components"][p]["attach_parent"] not in pending]
        require(ready, "PlayerStart component hierarchy contains a cycle")
        for p in ready:
            row = out["components"][p]
            row["world_transform"] = compose(out["components"][row["attach_parent"]]["world_transform"], row["relative_transform"])
            pending.remove(p)
    settings = out["actors"][remap(SETTINGS)]
    require(not any(t.startswith("navscene-authored:") for t in settings["tags"]), "Source already has candidate identity")
    settings["tags"] = sorted([*settings["tags"], "navscene-authored:" + authored_sha])
    return out


def previous(root, run_id, required_stage, current_map_sha, authored_sha):
    path = Path(root) / "gates/mcp" / safe_id(run_id) / "builder.json"
    value = load(path)
    require(value.get("schema") == "navigation-scene-recipe-v1" and value.get("ok") is True
            and value.get("result") == "PASS" and value.get("stage") in required_stage
            and value.get("run_id") == run_id and value.get("destination") == DEST
            and value.get("acceptance_eligible") is False and value.get("authored_sha256") == authored_sha
            and value.get("map_sha256") == current_map_sha, "Exact completed predecessor/current candidate required")
    return value, {str(path): sha(path)}
