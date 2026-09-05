# P1.B world import resolution diagnosis

Status: read-only diagnosis and untested implementation recommendation. No importer, engine
asset, map, configuration or runtime code was changed for this report. No Unreal or Blender
process was launched and no MCP operation was called. The only authored file is this report
in the isolated asset worktree.

The active product is Unreal-only with optional Blender asset authoring. The user requires
Blender MCP and Unreal MCP for asset/scene changes. The main checkout's existing owner retains
engine ownership; this report does not claim P1.B or authorize overlapping engine work.

## Scope and evidence locations

Observations were rechecked at `2026-09-04T22:58:46Z` (2026-09-05 local date).

- `G`: `C:/Users/User/Desktop/seaplane-vr-game` — main checkout and persisted evidence.
- `W`: `C:/Users/User/Desktop/seaplane-vr-assets-mcp` — isolated report destination.
- `S`: `C:/Users/User/Desktop/Seaplanes` — canonical product/runbook/state documents.
- `E`: `C:/Program Files/Epic Games/UE_5.8/Engine` — installed engine source.

`W` was at `059d7ffa50e44cdbf3dbe6b671eaa67e1ea313ad` when inspected. The importer is present
in `G`, not in this sparse worktree. The import diagnosis therefore refers to the exact main
checkout source identities below. Its last source commit is
`db0b8702f7c049f17c79c38a1b6b291a487d6e8b` (Park P0.B2 with deterministic world rebuild harness).

| Identity relative to the root above | Bytes | SHA-256 |
|---|---:|---|
| `G/scripts/game/build_island_level.py` | 54483 | `c80c593034f065e65efbd7bcfadb41ef5c5cccb431ccdd7eae548f10bac11773` |
| `G/scripts/game/rebuild_world.ps1` | 8732 | `9da041d5e8fa14a14e916c1755dd8bfca8ac29c0c0e4e02a269e388217f72b30` |
| `G/scripts/game/level_diff.py` | 4131 | `aac29b03470c36b7d1c2a8618817ecd65b5303aa5ed9d33ce19b6deedfd8b649` |
| `G/gates/world_build.json` | 23207 | `f44af157679e356152b312d400e6a424dde2ea4251a504fffa7ff37dfceebc32` |
| `G/gates/world_build_preflight.json` | 307973 | `f3e10377ffd20c3bef5a8454896688233119b41e79f01da15d96d4bf6ce6c9df` |
| `G/gates/world_build_cleanup.json` | 150056 | `bc68ee6f9193234bfa318b4e0ae9f8ee6b4e61a473ae577d2c306babeaa77399` |
| `G/scripts/game/logs/world-run1-build-20260904-203052403.stdout.log` | 447304 | `5d0d32121276fab831b73e7c9de5d5a22be024a893a03f10c8ee851103034faa` |
| `G/artifacts/island/island-6a94452fb58f8072/manifest.json` | 58086 | `9d1cf418f373f8f6630a8f61fb94535032c0489ddbb1e346736d147b74125559` |
| `G/gates/.level-audit/57a2f7d6-58ce-46a5-bc8d-2ef87dca79ef/raw.json` | 331745 | `ef52f324c9c278a20261b19e2dbd3816ddc44aa82f6d87e56658434fef672389` |
| `E/Source/Editor/UnrealEd/Private/AssetImportTask.cpp` | 715 | `9b921eea6f141b550d5e5f004be6d582d4e7414e9c695f24db6a170b547e162f` |
| `E/Source/Editor/UnrealEd/Public/AssetImportTask.h` | 3464 | `dce34633e25e367ce4cd64f2f41131095378f11471cb5d16c0e563c634135463` |

These are identities of retained evidence, not a new build result. Mutable `gates/*.json`
files may later be replaced; compare hashes before treating them as this observation.

## Measured failure

`world_build.json` has `phase=build`, `result=FAIL`, `ok=false`. Its exception records exactly
**49 ambiguous prop names and zero missing names**. For example, `SM_BeachTent` matches both:

- `/Game/Generated/Island/Props/Lagoon_Props_SM_BeachTent.Lagoon_Props_SM_BeachTent`
- `/Game/Generated/Island/Props/SM_BeachTent.SM_BeachTent`

The 49 names comprise all 26 render props plus 23 prop collision meshes (22 `COLQ` meshes and
`COLV_LagoonPier`). The failure is reproducible from the saved candidate list without opening
Unreal. No generated actor graph passed assembly in that run.

The cause is visible in `build_island_level.py:610`: `resolve_expected_meshes()` obtains every
static mesh recursively under the destination using `static_mesh_assets(root)`, strips the
known source prefix, then has an additional arbitrary suffix fallback. It never receives the
current import result. Old prefixed and current exact meshes consequently become equal
candidates even though they have different provenance.

Disk inventory rechecked during this report:

| Destination under `/Game/Generated/Island` | Exact/current-shaped names | Legacy prefixed names | Other/nested | Total UAsset files |
|---|---:|---:|---:|---:|
| `Sectors` | 46 | 0 | 0 | 46 |
| `Props` | 49 | 49 | 0 | 98 |
| `Foliage` | 41 | 41 | 17 | 99 |

The foliage destination contains 41 corresponding prefixed/exact pairs. It is therefore a
source-based inference, not an executed result, that fixing only props would expose the same
ambiguity at the next foliage resolver call. The 17 nested other foliage assets are outside
that pair set and must not be swept into a relocation operation.

The frozen bundle expects 22 render sectors, 24 sector collision meshes, 26 props, 23 prop
collision meshes and 41 foliage prototypes. Thus the expected task-owned mesh totals are
**46 / 49 / 41**. Its placement records total **20,271 foliage instances**. The current level
audit records 8,086 instances; a complete bundle rebuild would change that denominator and
must be measured again for visibility and performance.

## Earlier repairs that must be preserved

`S/docs/goals/GAME-STATE.md`, P0.B2 and the 2026-09-04 20:32 journal entry, already record the
three-cycle park. The retained preflight and cleanup evidence corroborate these repairs:

1. Persistent retirement requires the `NoCollision` profile as well as disabled collision;
   setting only the enabled flag was reverted on reopening.
2. The reflected Python property is `AssetImportTask.async_`, not `async`.
3. Cleanup and build run in separate editor processes because same-process HISM removal and
   replacement previously lost batches.
4. The strict ambiguity rejection was intentional. Selecting the first match or preferring
   an unprefixed name from the destination would weaken provenance instead of fixing it.

The preflight recorded 162 actors and 153 narrowly identified legacy retirement candidates.
The original A3 map was restored after the parked build. The old build/cleanup reports do not
describe the currently accepted map; subsequent lighting and collision work must be retained
when selecting a new backup and rollback baseline.

## Recommended minimal implementation — not implemented or engine-tested

Modify `import_fbx()` at line 566 and the three resolver calls in `build()` at lines 1059–1063:

1. Immediately after importing the task, obtain `list(task.get_objects())` from that task.
   The installed header marks `GetObjects()` as Blueprint-callable, and the installed C++
   implementation at line 14 waits for its own `AsyncResults` before returning imported
   objects. Actual Python invocation remains to be verified by the owning engine session.
2. Deduplicate returned objects by full UObject path, select static meshes, and require each
   mesh's package parent to equal that import's destination. Reject unexpected nested or
   out-of-root results. Record non-mesh result classes separately.
3. Pass these returned mesh references into the resolver. Keep references separate from JSON
   facts; serialize paths, classes, counts, source hash and the resolved mapping as evidence.
4. Resolve only exact names or names with the explicitly known `source_stem + '_'` prefix.
   Remove the recursive destination scan and arbitrary `endswith('_' + expected)` fallback.
5. Require exactly one result for each unique expected name, no unexpected normalized static
   mesh name, and no mapping of multiple expected names to the same UObject path. Empty or
   incomplete current task results fail even if apparently suitable files exist on disk.
6. Apply this to sectors, props and foliage together. Expected result counts are 46/49/41.
7. Persist each import's task facts before later resolution or assembly can fail. The current
   outer exception discards the three completed import diagnostics.

Suggested interface, without prescribing a larger refactor:

```python
facts, returned_meshes = import_fbx(relative, destination)
resolved = resolve_expected_meshes(
    returned_meshes, destination, source_stem, expected_names)
```

Keep `imported_object_paths` as corroborating diagnostics. If a compatibility fallback is
needed after a measured API failure, it may load only paths explicitly returned by this same
current task, with the same class/root/count checks; it must never enumerate the destination.
Do not silently mask a `get_objects()` exception.

Preserve blocking `async_=False`, world-space `bake_meshes=True`, the metres-to-centimetres
contract and the existing bounds check. The aircraft's separately measured unit defect does
not justify changing world import units before the world bounds measurement runs.

## Separate reversible legacy quarantine — recommendation only

The retained full-renderer audit above loaded `L_Island` with UE
`5.8.2-56702186+++UE5+Release-5.8`, nonce `57a2f7d6-58ce-46a5-bc8d-2ef87dca79ef`. It records
**41 HISM components using old `Foliage_Sources_*` meshes**, among 49 HISM components overall.
These old assets remain referenced. Earlier preflight also shows legacy prop and collision
references. They are not safe to move or delete simply because newer files exist.

1. Preserve the existing narrow actor retirement and prove it in a fresh editor lifetime:
   hidden, main/depth rendering disabled where applicable, shadows disabled, NoCollision.
   Keep the old asset references valid during replacement-world construction.
2. After the replacement graph and two-build comparison pass, prepare an explicit manifest
   of the 49 old prop and 41 old foliage pair paths, pre-operation hashes, referencers and
   proposed destinations outside production import roots. Re-enumerate referencers in the
   owning editor; the saved audit is insufficient for permission to move current assets.
3. Relocate only reviewed manifest entries through Unreal asset rename APIs. Preserve asset
   names, dependencies and redirectors. Do not bulk-delete assets, remove redirectors, or
   change the 17 nested other foliage assets. Do not perform filesystem UAsset moves.
4. Stop relocation if any referencer falls outside the reviewed retired actor/package set.
   Explicitly save affected packages and verify reopening, reference integrity and retired
   flags. Record a reverse mapping and the original package backup identities.
5. Keep deletion deferred. P1.B's runbook explicitly requires hide-first retirement across
   passes; resolving current import provenance does not require deleting old content.

Use serial Unreal MCP operations for the eventual scene/asset work. Preserve the required
separate cleanup/build editor lifetimes when adapting the existing commandlet wrapper to the
user's MCP workflow. Do not overlap with the current main-checkout engine owner.

## Focused validation to run after implementation

No tests listed here have been executed for the proposed change.

- Resolver regression cases: current exact set with stale aliases elsewhere; current
  prefixed set; duplicate normalized current results; missing current result despite a stale
  destination copy; empty result; unexpected name; out-of-root result; duplicate reporting of
  the same UObject path. A stale disk asset must never fill a missing current result.
- In the owning Unreal session, verify `get_objects()` reflection and actual task output,
  recording 46/49/41 task-owned unique meshes, source hashes and resolved full paths.
- Run cleanup → build → fresh cleanup → fresh build and the existing semantic comparison.
  Expected generated actor tags are sector 22, prop 26, COLQ 44, COLV 3, vegetation 41, sea 2:
  **138 generated actors** and **20,271 manifest foliage instances**.
- Require sector bounds, current collision-role policy, stable transforms/materials/HISM
  contents and zero visible/colliding retired actors after reopening. Capture and inspect
  the rebuilt world before considering its visual effect accepted.
- Harden `rebuild_world.ps1` to reject nonzero child exit codes: it currently reports
  `ExitCode` but does not require zero before accepting phase JSON. Fresh evidence and log
  checks remain required in addition to process success.

Passing these checks closes the import provenance and deterministic assembly blocker only.
P1.B still needs LODs, navigation, boarding/departure clearance and visual review. New geometry
or LOD exports require a new valid bundle identity and updated bindings; do not alter the
frozen `island-6a94452fb58f8072` artifacts or relabel them as new output.
