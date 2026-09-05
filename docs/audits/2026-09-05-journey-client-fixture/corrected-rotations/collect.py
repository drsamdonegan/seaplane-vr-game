"""Collect the three completed fixture repair receipts without changing G."""
from pathlib import Path
import hashlib
import json
import subprocess

G = Path(r"C:/Users/User/Desktop/seaplane-vr-game")
OUT = Path(__file__).resolve().parent
RUNS = ("journey-rotation-fixture-repair-1", "journey-rotation-fixture-fresh-audit-1",
        "p1j-corrected-fixture-fresh-audit-1")
MAP = "unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_JourneyClientFixture.umap"
DATA = "unreal/SeaplaneVR/Content/SeaplaneVR/Fixtures/Journey/DA_JourneyFixtureAircraft.uasset"
MAP_SHA = "12cde18511c6aef95a1130893244d4ebf2ff598fa5ab7572dda1d9ef3217faaf"


def sha(data): return hashlib.sha256(data).hexdigest()
def load(path): return json.loads(path.read_text(encoding="utf-8-sig"))


def main():
    expected, reports, retained, origins = {}, {}, {}, {}
    def bind(path, digest=None):
        relative = str(path).replace("\\", "/")
        file = Path(relative)
        if file.is_absolute(): relative = file.relative_to(G).as_posix()
        file = G / relative
        assert file.resolve().is_relative_to(G.resolve())
        data = file.read_bytes()
        if digest is not None and sha(data) != digest:
            # This one pin advanced after the completed fixture audit to select
            # that new audit for production. Recover only its reviewed Git state,
            # and only when the exact original byte hash can be reconstructed.
            assert relative == "scripts/game/navigation_scene_contract.py", relative
            blob = subprocess.check_output(["git","show","036e818:"+relative],cwd=G)
            variants = [blob, blob.replace(b"\r\n",b"\n").replace(b"\n",b"\r\n")]
            # apply_patch left mixed newlines in the working source. Undo only
            # the two literal pin edits shown by54265cd, preserving those bytes.
            variants.append(data.replace(b"p1j-corrected-fixture-fresh-audit-1",b"p1j-repaired-fixture-fresh-audit-1")
                .replace(b"f64d9c3d88047ab9fdf7d937600bde8b79f78ab93fc41254edc0bbec8d3e7389",
                         b"86e5332c0ac8489c6202f555646f30bfc8a46996721e107bc061de8b1cbb1ff8"))
            variants.append(b"".join(line.rstrip(b"\r\n")+b"\r\n" if line.startswith((b"FIXTURE_AUDIT_RUN =",b"FIXTURE_AUDIT_SHA ="))
                else line for line in variants[-1].splitlines(keepends=True)))
            data = next((v for v in variants if sha(v)==digest),None)
            assert data is not None, relative
            origins[relative] = "Reviewed54265cd two-pin change reversed while preserving original mixed newlines; exact receipt hash matched"
        value = sha(data)
        assert digest is None or value == digest, relative
        assert relative not in expected or expected[relative] == value, relative
        expected[relative] = value
        retained[relative] = data
    for run in RUNS:
        builder = load(G / "gates/mcp" / run / "builder.json")
        receipt = load(G / "gates/mcp" / run / "receipt.json")
        assert builder["ok"] is True and builder["result"] == "PASS" and builder["acceptance_eligible"] is False
        assert receipt["status"] == "PASS" and receipt["acceptance_eligible"] is False and receipt["after"]["actor_count"] == 6
        assert receipt["after"]["dirty_packages"] == [] and builder["map_sha256"] == MAP_SHA
        bind("gates/mcp/" + run + "/builder.json", receipt["builder_result_sha256"])
        bind("gates/mcp/" + run + "/receipt.json")
        for field in ("source_hashes", "input_hashes"):
            for path, digest in receipt[field].items(): bind(path, digest)
        inputs = builder.get("input_sha256", builder.get("derived_profile", {}).get("frozen_files", {}))
        for path, digest in inputs.items():
            normalized = path.replace("\\", "/")
            if normalized.startswith(G.as_posix() + "/unreal/SeaplaneVR/Source/"):
                bind(path, digest)
        reports[run] = {"pid":receipt["pid"], "mode":builder["mode"], "builder_sha256":receipt["builder_result_sha256"],
            "started_utc":receipt["started_utc"], "completed_utc":receipt["completed_utc"]}
    assert reports[RUNS[0]]["pid"] == 36416 and reports[RUNS[1]]["pid"] == reports[RUNS[2]]["pid"] == 3896
    bind(MAP, MAP_SHA)
    bind(DATA, "d4530e1e456abdb29bd7ca310c7543ba85f52968739b30ea4a92f4ce4a17e8a9")
    bind("gates/mcp/journey-spawn-probe-2/builder.json", "ba1ba8fa49c190b4dba1a1c3984a61658493d4dd9b6bdb9018cc8ddbde3bb9f6")
    rows = []
    for relative, digest in sorted(expected.items()):
        data = retained[relative]
        assert sha(data) == digest
        destination = OUT / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        assert not destination.exists() or destination.read_bytes() == data, relative
        if not destination.exists(): destination.write_bytes(data)
        assert destination.read_bytes() == data
        if relative not in origins: assert sha((G / relative).read_bytes()) == digest
        rows.append({"source":relative, "archive":relative, "bytes":len(data), "sha256":digest,
                     **({"retrieval":origins[relative]} if relative in origins else {})})
    manifest = {"status":"PASS_SAVED_ROTATION_AND_MEASURED_SPAWN_REPAIR_FRESH_REOPEN", "acceptance_eligible":False,
        "runs":reports, "retained_editor_actors":6, "spawned_or_retired_actors":0,
        "map_sha256":MAP_SHA, "authored_identity_sha256":"faa30b96e22ecca995825a7b2b602c64d8398479bec70bcce2a799c8f3c929d9",
        "scope":"Two world rotations, fixture Start208→210cm and authored identity tag; light and other actors/assets unchanged.",
        "prior_orientation_claims":"Old shared positional-constructor fixture world-rotation PASS is invalid; raw prior archives remain unchanged.",
        "limits":"Editor persistence only. Full dependency byte hashes remain in raw receipts; large asset/DLL closure is not duplicated. Client2 outcome is separate.",
        "payloads":rows}
    (OUT / "manifest.json").write_text(json.dumps(manifest,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({"payloads":len(rows),"bytes":sum(r["bytes"] for r in rows),"manifest_sha256":sha((OUT/"manifest.json").read_bytes())}))


if __name__ == "__main__": main()
