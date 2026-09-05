# Retained fixture capsule probe

The first real ClientBoarding run, PID24480, refused the player in the production
GameMode: `PlayerStart has no clear supported capsule`. Its combined short-circuit
condition does not reveal whether the overlap, floor sweep, initial penetration
or floor normal caused refusal. The automation correctly failed because no
explorer had been spawned. No acceptance requirement is changed here.

Source/native saved bounds predict near-zero floor penetration: capsule center
Z208cm minus88cm half-height gives bottom120cm. The actual imported Crossarm top
is120.00000476837158cm, a gap of−0.000004768371582cm. The nearest deck XY edge is
49.999694824cm away, greater than radius30cm. Those measurements suggest contact
precision/initial overlap, but do not prove which native client branch failed.

`scripts/game/probe_journey_spawn.py` is a fixed **read-only** MCP recipe. It
requires the current clean saved `L_JourneyClientFixture` already loaded, no PIE,
the repaired fresh AUDIT SHA86e5332c…b1ff8 and map SHAb5837cf3…f868d. It probes only
the authored pose and the same pose+2cm; it never moves an actor, saves a package,
changes a spawn default or relaxes a gate. The+2cm measurement matches the
clearance already used in the separate safe-exit calculation, but is not applied.

Register a fixed operation invoking `main(run_id)` / `__seaplane_mcp_builder__`,
with `SEAPLANE_JOURNEY_SPAWN_PROBE_RUN_ID` and
`SEAPLANE_JOURNEY_SPAWN_PROBE_EVIDENCE` set to the exact fresh
`gates/mcp/<run_id>/builder.json`. Bind this recipe, the fixed fixture AUDIT/map,
current runtime DLL, DefaultEngine.ini and GameMode/Explorer source. The recipe
also checks all saved fixture input asset hashes and records the actual
primitive component transforms, collision profiles/responses and BodyInstances
before/after. Expected success status is
`EDITOR_SPAWN_QUERY_OBSERVATIONS_COLLECTED`, with `ok=true`, `result=PASS` and
`acceptance_eligible=false`. PASS means the measurements were collected.

Installed UE source establishes these API details:

- `UEngineTypes::ConvertToTraceType` is not a UFUNCTION, and Pawn is an object
  channel that may not appear in TraceTypeMapping. The recipe therefore avoids
  assuming `EngineTypes.convert_to_trace_type(Pawn)` exists or maps correctly.
- `SystemLibrary.capsule_trace_single_by_profile` and its multi variant call
  `UWorld::SweepSingle/MultiByProfile`, which resolve the Pawn profile to
  `ECC_Pawn` plus profile response parameters. Preflight requires the actual
  default capsule's named Pawn profile, object channel,30/88cm dimensions, and
  Block response to every observed queryable object's channel. Only the fixed
  WorldStatic/WorldDynamic/PhysicsBody/Pawn set is allowed, so the extra response
  filter is equivalent to the original all-Block query for this inventory.
- `capsule_overlap_components` calls `OverlapMultiByObjectType` with the same
  capsule shape, identity orientation and `bTraceComplex=false`. Returned
  components are classified by their actual Pawn response. This is supporting
  overlap evidence, not a direct invocation of `OverlapBlockingTestByChannel`.
- `PyGenUtil.cpp::PackReturnValues` returns HitResult/array or None for these
  bool+out functions. `GameplayStatics.break_hit_result` provides18 fields,
  including initial overlap and impact normal. The raw native HitResult text
  is retained as well; the production15cm floor sweep and walkable-normal
  threshold are unchanged.

Current editor geometry queries can identify a concrete contact/miss/slope
problem without a C++ rebuild. They are not the failed client's frame-zero
physics scene and do not prove runtime registration or spawn success. If these
queries are unavailable or do not distinguish the cause, the next bounded
fallback is diagnostic logging around the original GameMode predicate, followed
by an actual client run; do not adjust the spawn or ignore collision blindly.

Host syntax and the bound source arithmetic checks passed without importing
Unreal. No engine query has been executed by the source-preparation agent.
