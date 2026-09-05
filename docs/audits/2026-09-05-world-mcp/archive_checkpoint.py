"""Preserve only P1.B receipt/JSON/log evidence; never run an engine or copy assets.

The manifest/three PNGs were frozen before P1.C began. This collector verifies those
archived bytes rather than substituting a later live render. Existing archive files
must match; no move/delete/overwrite is performed.
"""
from __future__ import annotations

import hashlib
import json
import re
from datetime import datetime, timezone
from pathlib import Path

ARCHIVE = Path(__file__).resolve().parent
ROOT = ARCHIVE.parents[2]


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def main() -> None:
    manifest_path = ARCHIVE / "renders/game/_manifest.json"
    capture = json.loads(manifest_path.read_bytes())
    expected_map = "71cff45f5fc07c2ee2bcab250a79f7a0492b0c7ee82831d6260289ef93d39d6d"
    capture_inputs = {entry["label"]: entry for entry in capture["content_identity"]["inputs"]}
    assert capture_inputs["island_map"]["sha256"].lower() == expected_map
    files: dict[str, dict] = {}

    def record(relative: str, data: bytes, source_status: str) -> None:
        files[relative] = {"archive_path": relative, "source_path": str(ROOT / relative),
                           "bytes": len(data), "sha256": digest(data), "source_status": source_status}

    def copy_source(source: Path) -> None:
        relative = source.relative_to(ROOT).as_posix()
        assert source.suffix.lower() in {".json", ".log", ".txt", ".md"} or source.name == "SHA256SUMS", relative
        before = source.read_bytes()
        target = ARCHIVE / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        if target.exists():
            assert target.read_bytes() == before, f"Refuse overwriting historical checkpoint: {target}"
        else:
            with target.open("xb") as stream:
                stream.write(before)
        assert target.read_bytes() == before, f"Copy mismatch: {relative}"
        assert source.read_bytes() == before, f"Source changed during copy: {relative}"
        record(relative, before, "source/read/copy/read hashes matched at archival")

    def record_frozen(relative: str, expected: str | None = None) -> None:
        data = (ARCHIVE / relative).read_bytes()
        if expected:
            assert digest(data) == expected.lower(), f"Capture manifest hash mismatch: {relative}"
        live = ROOT / relative
        status = "matches live source at collector time" if live.exists() and digest(live.read_bytes()) == digest(data) else "historical; live source has changed or is absent"
        record(relative, data, status)

    record_frozen("renders/game/_manifest.json")
    assert set(capture["shots"]) == {"ue01-cove-from-water", "ue02-island-from-sea", "ue03-aerial-into-cove"}
    for shot, evidence in capture["shots"].items():
        record_frozen(f"renders/game/{shot}.png", evidence["png_sha256"])
        for key in ("stdout_log", "stderr_log"):
            copy_source(Path(evidence[key]))

    folders = sorted(path for path in (ROOT / "gates/mcp").iterdir() if path.is_dir()
                     and re.fullmatch(r"p1b-r[123]-.+|p1b-render-collision-repair|p1b-shared-lighting", path.name))
    receipts = []
    binding_checks = []
    for folder in folders:
        for path in sorted(folder.iterdir()):
            if path.name in {"receipt.json", "builder.json"}:
                copy_source(path)
        receipt_path = ARCHIVE / folder.relative_to(ROOT) / "receipt.json"
        receipt = json.loads(receipt_path.read_bytes())
        receipts.append({key: receipt.get(key) for key in
                         ("run_id", "operation", "status", "acceptance_eligible", "pid", "started_utc", "completed_utc", "error")})
        if receipt.get("builder_result_path") and receipt.get("builder_result_sha256"):
            builder = ARCHIVE / Path(receipt["builder_result_path"]).relative_to(ROOT)
            matched = digest(builder.read_bytes()) == receipt["builder_result_sha256"].lower()
            binding_checks.append({"run_id": folder.name, "builder_sha256_matches_receipt": matched})
            assert matched, folder.name
    for path in sorted((ROOT / "gates").glob("p1b-*-response.json")):
        copy_source(path)
    copy_source(ROOT / "gates/lighting.mcp-publication.json")
    publication = json.loads((ARCHIVE / "gates/lighting.mcp-publication.json").read_bytes())
    published = ROOT / publication["canonical"]
    if published.exists() and digest(published.read_bytes()) == publication["sha256"].lower():
        copy_source(published)
    else:
        binding_checks.append({"canonical_lighting": "live file replaced; retained MCP builder and publication establish historical bytes"})
    lighting_path = ARCHIVE / "gates/mcp/p1b-shared-lighting/builder.json"
    assert digest(lighting_path.read_bytes()) == publication["sha256"].lower()
    assert digest((ARCHIVE / publication["receipt"]).read_bytes()) == publication["receipt_sha256"].lower()
    bundle = ROOT / "artifacts/island/island-6a94452fb58f8072"
    for name in ("manifest.json", "SHA256SUMS"):
        copy_source(bundle / name)

    repair = json.loads((ARCHIVE / "gates/mcp/p1b-render-collision-repair/builder.json").read_bytes())
    lighting = json.loads(lighting_path.read_bytes())
    assert lighting["map"]["sha256"] == expected_map
    observed = repair["verification"]["observed"]
    summary = {
        "schema_version": 1,
        "status": "HISTORICAL_CHECKPOINT",
        "archived_utc": datetime.now(timezone.utc).isoformat(),
        "map_sha256_before_p1c": expected_map,
        "capture_completed_at": capture["completed_at"],
        "capture_status_meaning": "PASS means capture pipeline completion; images are a visual regression",
        "bundle_id": "island-6a94452fb58f8072",
        "operational_observations": {"repair_changed_actor_count": len(repair["changed"]),
                                     "generated_actor_count": observed["generated_actor_count"],
                                     "foliage_instance_count": observed["foliage_instance_count"],
                                     "hism_batch_count": observed["hism_batch_count"],
                                     "counts_by_tag": observed["counts_by_tag"],
                                     "save_and_reopen": repair["save"],
                                     "repeat_build_acceptance": repair["build_repeat_acceptance"]},
        "lighting_sky_selection_diagnostic": lighting["sky_dome"],
        "acceptance": {"WORLD.build": "UNVERIFIED", "repeat_build": "UNVERIFIED", "sector_LODs": "UNVERIFIED",
                       "navigation": "UNVERIFIED", "G-VISUAL": "FAIL / visual regression", "G-JOURNEY": "UNVERIFIED"},
        "limitations": ["Historical bytes, not a current map proof after P1.C/source edits",
                        "No FBX, uasset, umap, executable or full material source copied",
                        "No new engine/MCP/test execution by this archive task",
                        "Collision profile counts are not walking/boarding/navigation proof",
                        "Lighting receipt PASS does not establish correct sky geometry or visual quality"],
        "receipts": receipts, "binding_checks": binding_checks,
        "file_count": len(files), "total_bytes": sum(row["bytes"] for row in files.values()),
        "files": [files[key] for key in sorted(files)],
    }
    output = ARCHIVE / "archive-manifest.json"
    if output.exists():
        raise RuntimeError("Archive index already exists; verify it without regenerating the historical checkpoint")
    output.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    # Verify every archived payload against the final manifest, including the already-frozen PNGs.
    for row in summary["files"]:
        data = (ARCHIVE / row["archive_path"]).read_bytes()
        assert len(data) == row["bytes"] and digest(data) == row["sha256"], row["archive_path"]
    print(json.dumps({"file_count": summary["file_count"], "total_bytes": summary["total_bytes"],
                      "all_payload_hashes_verified": True, "manifest_sha256": digest(output.read_bytes()),
                      "map_sha256_before_p1c": expected_map}))


if __name__ == "__main__":
    main()
