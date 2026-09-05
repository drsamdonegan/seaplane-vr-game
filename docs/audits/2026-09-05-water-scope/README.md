# Current water scope preparation — 2026-09-05

`scripts/game/audit_water_scope.py` is a fixed read-only recipe for the already
loaded `/Game/SeaplaneVR/Maps/L_Island`. Root's `audit_water_scope(run_id)` MCP
operation supplies `SEAPLANE_WATER_SCOPE_RUN_ID` and
`SEAPLANE_WATER_SCOPE_EVIDENCE` (the fresh raw `builder.json`). No caller supplies
a map, material set, code or file path. No new native function or build is needed.

The successful collection contract is `ok=true`, `result=PASS`,
`status=OBSERVABLE_WATER_SCOPE_AUDIT_COMPLETE`, `acceptance_eligible=false`.
**Collection success is not diagnostic scope success.** `native_scope_pass` is
always null and `registration_verified` is false. The next actual
`SeaplaneNullModeSubsystem` run remains authoritative before it changes anything.

The recipe uses `EditorActorSubsystem.get_all_level_actors()` and supplements its
editor filtering with the existing `GameplayStatics.get_all_actors_of_class`
query. It deduplicates exact UObject paths, reads all primitive material slots
(including inherited mesh materials), and retains hidden/non-main-pass records.
It measures the literal visible, hidden-in-game, owner-hidden and main-pass flags;
unreadable fields are null with errors. UE5.8's `IsRegistered` is neither reflected
as a function nor property, so no Python inference is substituted for that term.
The complete material-consumer index also exposes consumers outside the current
configured material set. Enumeration errors remain explicit in the receipt.

The saved map, config, current referenced scope audit, runtime predicate source,
recipe and configured water material package bytes are hashed before and after.
The loaded project/map must match, packages must be clean, and a repeated full
observation plus selection/dirty state must remain identical. There are no world,
asset, material, visibility, physics or config writes.

## Source-supported diagnosis before execution

G's `gates/water-current-component-{48,50,51}.json` shows the legacy lagoon,
deep-plane and surf-band meshes with visible=false, hidden-in-game=true and
main-pass=false. They cannot satisfy the native predicate regardless of their
registration state. The current component 147 record instead shows an active
BasicShapes Plane with `MI_DeepOcean`; its actor record has owner-hidden=false.

`build_island_level.py:spawn_sea` creates two new planes: `GEN_Sea` with
`MI_Water_Island` at Z=0 and `GEN_DeepOcean` with `MI_DeepOcean` at Z=-4500cm.
It creates no foam replacement. Thus `GEN_Sea` is the source-supported prediction
for the second consumer in the native diagnostic's observed 2/3 count. Its actual
component identity is to be established by this fresh recipe, not guessed from
the actor number. The old `level_audit.json` names components 48/50/51 as rendered;
that inventory predates the current world state and cannot establish current scope.

The native code first checks exact component/instance counts, then requires every
configured material path to have a rendered consumer. Therefore changing 3 to 2
alone would still fail while `MI_Foam_Island` has no active consumer. A scope
refresh is justified only after the fresh all-component inventory confirms the
water/deep pair, preserves the foam exclusion and rules out mixed-material
components. Root can then bind that evidence and select the two exact active
material paths; the next native capture must independently confirm both component
count and material coverage and read back the effect. This preparation does not
make that config change or weaken native checks. `flat_water` remains a separate
one-material scope requiring its own observed match.

## Host validation

`python docs/audits/2026-09-05-water-scope/check_host.py` checks eight focused
classification consequences, including hidden foam, missing material coverage,
unknown visibility, mixed slots, multi-slot component counting and unknown
material reads. These checks do not invoke Unreal or claim editor execution.

No source watermark can prove a loaded material's runtime appearance. This audit
only prepares scope diagnosis; water rendering quality, waves and material parity
remain separate work.
