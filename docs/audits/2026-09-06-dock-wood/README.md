# Saved dock wood and production-world audit — 6 September 2026

The production pier and moving gangway now use saved wood materials on exactly 13 existing
render components. Native Unreal MCP applied the changes, saved the map, and verified the
complete scene in a separate editor process. The fresh screenshots show grain and plank seams.
**Reference-level visuals, the full playable journey and PSVR2 acceptance remain incomplete.**

![Fresh saved pier](raw/gates/p3-dock-views/fresh/pier.png)

## What changed and what was verified

The existing pinned Poly Haven 4K grey wood recipe supplies base colour, packed roughness/AO
and normal textures. The material projects in each component's local space at 150 cm per tile;
the gangway instance changes the top grain axis. The imported three textures, master material
and gangway instance were compiled, explicitly saved and reloaded in a fresh editor. All
32 native base-property fields match same-parent defaults; all 16 override flags are disabled.
Detached native struct controls detect altered flags and nested displacement values.

The scene operation assigns three fixed deck pieces, eight supports and two gangway pieces.
The full native world comparison allows only these 13 material arrays to change. Geometry,
transforms, collision, foliage and other scene state match the prior checkpoint. All 1,049
original Content packages other than the production map are byte-identical; five new material
packages bring the inventory to 1,055. No C++ changed and no C++ build/test run was needed.

| Check | Result / evidence |
|---|---|
| B: fresh production observation | PASS, editor 38580: 288 editable / 295 total native actors, zero `gen:perf`; 21 canopy groups / 18,367 instances; actual shore capsule has a blocking floor, no initial overlap or blockers. Registered state is unavailable in this observer and remains null. |
| Wood host source/basis and tool registration controls | 143 + 25 PASS; native shader and moving UV behaviour are separate checks. |
| Material preflight | Attempt 1 FAIL: owner-backed nested struct refreshed inherited values; attempt 2 PASS using detached copies. |
| Material import | Attempt 1 FAIL before save: factory `InitialParent` is not exposed. Exactly four new dirty assets were discarded by closing the owned editor; original 1,050 packages were preserved. Attempt 2 PASS using the existing verified parent setter. |
| Fresh material audit | PASS, editor 31980; all five saved package hashes, graph and properties match; no mutation. |
| Scene preflight | Attempt 1 FAIL before mutation: unavailable transform accessor. Attempt 2 PASS with installed `get_world_transform`. |
| Scene apply and fresh audit | APPLY 1 PASS in editor 39680; AUDIT 1 PASS in fresh editor 25540. Complete saved graph and map bytes agree. |
| Static image review | Nine matched native captures: before, immediate after and fresh reopen, each with pier, cockpit and deck-close views. All fresh views inspected. Detail improves; AAA visual gate remains FAIL. |

The first failed material preflight's exact intermediate source text was not separately
retained; its native failure output and source hash are retained. The preflight-2/import-1
source and the first failed scene source are archived alongside final source. No failure is
silently replaced or promoted to a pass. Attempts remain below each independent step's cap.

## Saved state and visible limitations

Production `/Game/SeaplaneVR/Maps/L_IslandJourney_V1` changed from `4549fc45…` to
`91038c1c25f7949ea5dab32387716957440834c92b68ed5bb50577de768f3625`.
Full asset hashes and byte lengths are in [manifest.json](manifest.json); the six changed/new
Content files are tracked at their original paths with Git LFS. The B observation precedes
the wood change; the D fresh full-world comparison verifies preservation outside those
material assignments. Camera and Game View were restored. Final editor 25540 closed cleanly
at `2026-09-06T03:10:52.3973445Z`; no engine process remained for the host-only gate check.

The wood is very pale, repeats visibly, and follows solid rectangular deck geometry without
separated or bevelled boards. The environment still has coarse repeated cliff bands, plain
sand, washed-out shallows, sparse canopy and a coarse aircraft exterior. Static cockpit
`DATA INOP` is expected without completed runtime data. Local projection is designed for
the moving gangway but has not yet passed a moving native/stereo review. Native material
statistics are 1,313 pixel / 354 vertex instructions, eight samplers and six pixel texture
samples; these are observations, not evidence of acceptable VR cost.

![Fresh deck detail](raw/gates/p3-dock-views/fresh/deck-close.png)

## Runtime evidence is historical after this content edit

The post-wood host-only command was
`scripts/game/run_gates.ps1 -SkipBuild -SkipCapture -SkipPerf`.
It launched no engine. All 129 rows were reviewed: **13 PASS / 44 FAIL / 72 SKIP**.
The earlier 30 automated tests still have passing native outcomes, but their exact Content
bindings now omit the five new assets and reference the old map. Current coverage therefore
fails. All five selected client campaigns are UNVERIFIED for incomplete current bindings;
the new controlled-flight and recovery successes remain valid evidence for their original
snapshots, not the new saved scene. There is no newly observed runtime regression in this
host-only result. Legacy capture/world/package adapter gaps remain explicit in the report.

The [current campaign audit](../2026-09-06-current-campaigns/README.md) recorded 48 PASS /
11 FAIL / 70 SKIP and 2/5 current campaigns **before** this Content change. Its rendered
isolated takeoff/circuit/landing result remains retained. Package `p2-recovery-1` predates
the wood assets/map; no new package or startup campaign ran. Old Pass2 gangway/startup
campaigns remain PARKED at 3/3. Do not rerun passing native campaigns merely to refresh art
bindings or restamp earlier receipts.

The archive retains 129 byte-exact payloads totalling 131,568,561 bytes, including all scoped
failed attempts, native world snapshots, source/registration controls, captures, process
receipts and the complete post-wood gate/coverage results. Native Content binaries are not
duplicated in it. This is a saved authoring checkpoint, not a pass exit or release.

Next in the live queue: E, diagnose the square sea boundary and grey/beige shallows with
matched views while preserving the successful per-pixel fog fix and shared water contract.
Lighting bake remains dependent on a settled material/foliage/assembly state.
