"""Exact preserved cycle1 evidence; no editor calls or acceptance promotion."""
from pathlib import Path
import importlib.util
import json

_spec = importlib.util.spec_from_file_location("_recovery_contract", Path(__file__).with_name("foliage_rollout_profile.py"))
c = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(c)
FAILED_RUN = "foliage-rollout-import-1"
FAILED_RECEIPT = "gates/foliage-rollout/" + FAILED_RUN + "/receipt.json"
FAILED_SHA = "cccecbbeafe5236960a1c296e9fa9bc038193f62d0f9983234258e4534dda27b"
ARCHIVE = "docs/audits/2026-09-05-foliage-native-rollout/partial-import-1"
ARCHIVE_SHA = "74ff0f6627fd8e253be8486308ee8208bb213375bcd6d2a25b8af845f8b46e67"
HOST = "gates/foliage-rollout/" + FAILED_RUN + "/partial-host-verification.json"
SAVED_COUNT = 16


def prefix(record):
    c.require(record.get("schema") == "foliage-rollout-v1" and record.get("run_id") == FAILED_RUN
        and record.get("mode") == "IMPORT" and record.get("status") == "FAIL" and record.get("ok") is False
        and record.get("editor_pid") == 10408 and record.get("error") == "native bound/units/axes differ"
        and record.get("acceptance_eligible") is False, "wrong preserved failed operation")
    c.require(set(record["rows"]) == set(c.NAMES[:SAVED_COUNT+1]), "wrong partial row inventory")
    result = {}
    for index, name in enumerate(c.NAMES[:SAVED_COUNT]):
        row = record["rows"][name]
        c.require(row["prototype"] == name and row["status"] == "NATIVE_COLLECTED_HOST_PENDING"
            and row["mode"] == ("AUDIT" if index == 0 else "IMPORT")
            and row["native_run_id"] == FAILED_RUN+f"-{index:02d}", "incomplete/substituted saved prefix")
        result[name] = row["package_sha256"]
    failed = record["rows"][c.NAMES[SAVED_COUNT]]
    c.require(failed["status"] == "INCOMPLETE" and failed.get("mutation_started") is True
        and set(failed["readbacks"]) == {"original", "clone_before"}
        and "package_sha256" not in failed, "failed derivative was silently promoted")
    return result


def evidence(root, host_required=False):
    c.require(c.sha(root / FAILED_RECEIPT) == FAILED_SHA, "preserved failed receipt changed")
    c.require(c.sha(root / ARCHIVE / "manifest.json") == ARCHIVE_SHA, "partial archive manifest changed")
    record = json.loads((root / FAILED_RECEIPT).read_text())
    saved = prefix(record)
    manifest = json.loads((root / ARCHIVE / "manifest.json").read_text())
    c.require(manifest["status"] == "FAIL_PARTIAL_PRESERVED" and manifest["existing_content_unchanged"] is True
        and not manifest["existing_content_mismatches"] and manifest["saved_derivatives"] == {
            c.package(root,name).relative_to(root).as_posix(): digest for name,digest in saved.items()}, "wrong archive inventory")
    bindings = {FAILED_RECEIPT: FAILED_SHA, ARCHIVE+"/manifest.json": ARCHIVE_SHA}
    for relative, row in manifest["payloads"].items():
        path = c.inside(root / ARCHIVE, relative)
        c.require(path.stat().st_size == row["bytes"] and c.sha(path) == row["sha256"], "archived payload changed")
        bindings[ARCHIVE+"/"+relative] = row["sha256"]
    # Changed cycle2 scripts are checked against their archived cycle1 identities.
    # Every other producer, including the compiled native collector, must still match.
    for relative, digest in record["source_hashes"].items():
        archived = manifest["payloads"].get(relative)
        c.require((archived["sha256"] if archived else c.sha(c.bound_source(root, relative))) == digest,
                  "historical producer identity unavailable/changed: "+relative)
    c.unchanged(root, record["input_hashes"])
    c.unchanged(root, record["protected_hashes"])
    for name, digest in saved.items():
        c.require(c.sha(c.package(root,name)) == digest, "saved prefix derivative changed")
    host = None
    if host_required:
        host = json.loads((root / HOST).read_text())
        c.require(host.get("schema") == "foliage-partial-host-v1" and host.get("status") == "HOST_SAVED_PREFIX_CORRESPONDENCE_PASS"
            and host.get("receipt_sha256") == FAILED_SHA and host.get("archive_manifest_sha256") == ARCHIVE_SHA
            and host.get("verifier_sha256") == c.sha(root / "scripts/game/verify_foliage_rollout.py")
            and host.get("recovery_sha256") == c.sha(Path(__file__)) and host.get("prototype_count") == SAVED_COUNT
            and host.get("acceptance_eligible") is False
            and {row["prototype"]: row["package_sha256"] for row in host["rows"]} == saved,
            "bound successful partial host proof required")
        bindings[HOST] = c.sha(root / HOST)
    return {"receipt": record, "saved": saved, "bindings": bindings, "host": host}
