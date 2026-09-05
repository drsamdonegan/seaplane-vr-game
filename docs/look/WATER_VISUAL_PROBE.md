# Fixed production water/render diagnostic

Root can register `probe_production_water(run_id)` through the existing fixed Unreal
MCP builder. The only recipe is `scripts/game/probe_production_water.py`; call it with
`__name__="__seaplane_mcp_builder__"` using the same source-binding `_run` pattern.
The wrapper sets `SEAPLANE_WATER_VISUAL_RUN_ID` and
`SEAPLANE_WATER_VISUAL_EVIDENCE=ROOT/gates/mcp/<run_id>/builder.json`. The recipe rejects
an unsafe ID, an alternate output path or an existing receipt. There is no caller map,
material, property, parameter value, code or console-command input.

The correct project must already be open on the saved, clean
`/Game/SeaplaneVR/Maps/L_IslandJourney_V1`; PIE must be stopped. It does not load a level,
compile a shader, save an asset, alter a CVar, create a material, move an actor or write
config. The only filesystem write is its fresh diagnostic receipt. Runtime caches may
be populated by ordinary asset/MPC reads; persistent state remains unchanged.

Success is `schema=production-water-visual-probe-v1`,
`result=READ_ONLY_OBSERVATIONS_COLLECTED`, `ok=true`, `acceptance_eligible=false`,
`native_scope_pass=null`. `status=PARTIAL` means one or more diagnostic queries failed;
their field names/errors are retained. `COMPLETE_EXPOSED_FIELDS` only means the requested
exposed queries completed, not complete graph/renderer/physics proof. Registration,
actual viewport AA/resolution overrides, shader permutations, pixels, PSVR2 and water
parity are explicitly unverified. Do not turn a collection receipt into a LOOK/PERF PASS.

The collector reads all actor primitive/component eligibility through the existing
`audit_water_scope.collect` helper, including excluded legacy water and all material
consumers. It adds exact current sea transforms and instance override materials. Its
scope is compatible with added foliage actors; it does not impose the old 266+7 count.
It inspects current effective sea materials and the fixed sand/rock/deep/surface MICs,
their parent graphs, six visible root output inputs, ordered input nodes, relevant
node properties, global resolved parameters and texture sampler properties. A source
node used twice has ambiguous per-edge output information in the installed helper;
the receipt marks that ambiguity and does not fabricate an exact channel.

The five CVars are r.AntiAliasingMethod, r.ScreenPercentage,
r.DynamicRes.OperationMode, r.ForwardShading and r.MSAACount. Native string and typed
values must agree. An empty string is unknown, not zero: installed
`KismetSystemLibrary.cpp:593–642` otherwise silently defaults a missing numeric variable
to zero after logging. Values are read again at completion and must remain unchanged.
The already reported native ScreenPercentage=0 is a real CVar value and is retained
as zero; this collector does not mistake it for a missing value or infer zero-sized
rendering. Nor does MSAACount=4 prove four actual samples if the effective AA method
is different. FSceneView and render-target descriptors would require separate native
view-scoped observation; no such helper is added here.

API grounding: `MaterialEditingLibrary.h:296–345,417–453,502–510` exposes the parameter,
root-output and graph readers. Its implementation at 1262 adds input nodes in native
iterator order, including nulls; 1290 resolves only the first matching source edge.
`MaterialInstanceBasePropertyOverrides.h` exposes the selected override flags/values.
`Material.h` exposes all selected root settings, including OutputTranslucentVelocity.
No hidden PixelDepthOffset enum or unsupported Material.expressions access is attempted.
`KismetMaterialLibrary.h` explicitly exports ScriptName=MaterialLibrary; world MPC
values are queried only for names enumerated from the actual collection. The provider
read uses the existing unique world-owned WaterSurfaceSubsystem and its compiled
get_active_provider_object getter; it never creates or replaces a provider.

The receipt hashes the recipe/helper, configs, current map, water source and original
material/MPC files before observation. Discovered parent/texture/MPC packages are also
hashed and rechecked. Dirty/selection state, the complete primitive inventory and all
five CVar reads must remain identical. This is scoped preservation evidence, not a
scan of every unobserved Content package. The root MCP wrapper should additionally
bind its own source and current execution module paths/hashes as usual; those current
bindings are separate from the historical full-navigation geometry proof.

Host checks: `python scripts/game/probe_production_water_selftest.py` covers missing,
inconsistent/nonfinite CVars, unavailable/nonfinite properties, the exact CVar/map
inventory and absence of native mutation calls. They do not simulate an engine run.
The next visual experiment remains the preflight-dependent single derivative outlined
in `docs/audits/2026-09-05-water-visual-source/README.md`; this collector performs no
experiment or parameter change.
