"""Focused host checks only; the native runtime remains the full predicate authority."""
import importlib.util
import json
from pathlib import Path

root = Path(__file__).resolve().parents[3]
spec = importlib.util.spec_from_file_location("water_scope", root / "scripts/game/audit_water_scope.py")
audit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(audit)


def row(name, materials, **changes):
    result = dict(component=name, material_paths=materials, visible=True, hidden_in_game=False,
                  owner_hidden=False, render_in_main_pass=True, registered=None)
    result.update(changes)
    return result


mode = {"material_paths": ["water", "deep", "foam"], "expected_components": 3}
rows = [row("lagoon", ["water"]), row("ocean", ["deep"]), row("legacy", ["foam"], visible=False)]
result = audit.scope_summary(rows, mode)
checks = []
assert result["observable_candidate_components"] == ["lagoon", "ocean"] and result["known_excluded_components"] == ["legacy"]
checks.append("hidden legacy foam excluded despite exact material match")
assert result["paths_without_observable_candidate"] == ["foam"]
checks.append("absent material coverage remains separate from candidate count")
assert result["native_scope_pass"] is None and result["registration_verified"] is False
checks.append("observable pair never asserts native predicate or scope PASS")
unknown = audit.scope_summary([row("unknown", ["water"], visible=None)], mode)
assert unknown["observable_candidate_count"] == 0 and unknown["unknown_observable_components"] == ["unknown"]
checks.append("unreadable predicate cannot become eligible")
hidden = row("hidden", ["water"], visible=None, owner_hidden=True)
assert audit.observable_eligibility(hidden)[0] is False
checks.append("known owner-hidden exclusion is conclusive despite another unknown flag")
mixed = audit.scope_summary([row("mixed", ["water", "wood"])], mode)
assert mixed["water_hide_mixed_material_components"] == ["mixed"]
checks.append("hiding a mixed material component requires refusal")
multi = audit.scope_summary([row("multi", ["water", "deep"])], mode)
assert multi["observable_candidate_count"] == 1 and multi["candidate_material_paths"] == ["deep", "water"]
checks.append("multiple matching slots count one component")
unread = audit.scope_summary([row("unread", ["water", None])], mode)
assert unread["unknown_observable_components"] == ["unread"] and unread["observable_candidate_count"] == 0
checks.append("unread material slot cannot satisfy complete observed scope")
print(json.dumps({"status": "PASS_HOST_CLASSIFICATION_ONLY", "checks": checks,
                  "engine_executed": False, "acceptance_eligible": False}, indent=2))
