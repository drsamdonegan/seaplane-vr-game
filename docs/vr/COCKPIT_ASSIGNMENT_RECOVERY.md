# Retained production cockpit candidate recovery

Actual assignment2 saved map `eb46bbab852fc292587628ba05d1e815b0790acbb77cdfdca7876da8d6cda263`
then crashed in `LoadLevel` with a direct `FPyReferenceCollector` reference to its Package.
PID 34840 ended without a final builder receipt. The wrapper remains RUNNING and the
invocation remains `FAIL_CRASH_DURING_RELOAD_AFTER_MAP_SAVE`. The exact prior map is
retained; it is not restored or overwritten by recovery.

`assign_production_cockpit.py` now returns only path strings from its dirty-package
helper, then releases actor/component locals before level reload. A local list of
Package wrappers was directly live at the failing call; retaining it was sufficient
to prevent old-world collection. The source fix is not a claim that a later native
reload has passed. Host weak-reference control proves that this helper itself leaves
no package object alive after return.

Register `scripts/game/recover_production_cockpit.py:main` as a fixed read-only MCP
operation with only `SEAPLANE_COCKPIT_RECOVERY_RUN_ID`. It writes a new
`gates/mcp/<run_id>/builder.json` and accepts no map, asset, arbitrary path or script
arguments. The exact crash archive manifest is
`docs/audits/2026-09-05-cockpit-close-visual/assignment-crash-2/manifest.json`, SHA
`37facb49e0d8853d254272a827d2c9de94cd10aac9e3db71029b22b699bdce0b`.
All eight archived payloads are rehashed, including both map versions, raw wrapper,
failed source and fatal log. Existing missing builder proof must remain missing.

The editor must freshly open the exact saved candidate in a PID other than 34840.
The recovery operation performs no save, import, setter, component creation, actor
replacement or level reload. It rechecks the full existing production scene contract
(266 editable plus seven supplemental actors, 107 navigation components, defaults,
water, orientation, mooring, gangway and seven anchors), current 13 cockpit packages,
five assigned references and native presenter settings. All 28 instance visual
components are independently compared with the protected Blueprint templates:
only the five intended mesh/material substitutions are admitted. Parent/local pose,
collision responses/profile, simulation/weld, visibility and overrides stay exact.

A pass means `RETAINED_CANDIDATE_NATIVE_CONTRACTS_VERIFIED`, schema
`production-cockpit-crash-recovery-v1`, mode `RECOVERY_AUDIT`, acceptance ineligible.
It is not a successful APPLY receipt and cannot pass `check_assignment`. The crashed
invocation's unpersisted full before/after snapshot remains unavailable; this new
audit reconstructs the intended state from the prior full scene contract, native
protected templates and exact source/package bindings. Current content is hashed
before/after to prove this audit is read only. The original failure is never rewritten.

`verify_preserved` checks each decoded actor/component field using the existing
source-reviewed Color allocation-address normalization. Its diagnostic SHA hashes
raw representations and may change between editor processes; retain both diagnostic
hashes, omit only that hash from cross-process summary equality, and keep all actual
native actor/component, navigation, anchor and default-value checks mandatory.

Rendered head/hand clearance, moving controls, live client/PSVR2 and visual quality
remain unverified. No further assignment mutation is needed merely to audit the
saved candidate. Build/source changes that invalidate current prerequisite hashes
must be handled explicitly before execution, rather than relabeling stale evidence.
