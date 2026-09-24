# Breadth-first build plan — the active working method

> **SUPERSEDED 2026-09-04 by `docs/goals/GAME-PLAN.md` §3**, which keeps this file's method —
> level sweeps, the prime directive, the three-cycle cap, null tests, best-known-good — and
> extends it across eleven tracks of a playable VR game instead of eleven assets in a still.
> The asset inventory and pipeline mechanics below remain accurate for the retired
> `scripts/unity_bridge/` stills path.

**This file is the standing instruction for how work on the look proceeds. It survives context
compaction because it lives here, not in any conversation. A fresh agent starts by reading
`CLAUDE.md`, then this file, then `breadth-first-state.md`, and continues from the state table.
Nothing in a chat transcript overrides these three files.**

---

## Why this exists

The previous working method was depth-first: pick the worst-looking thing and iterate on it until
it matched the reference. Measured result: ~15 consecutive render cycles moved the frame score by
~2 points, all spent re-tuning one shot's contrast, while the seaplane sat with a single flat red
material, the jetty rendered as untextured grey boxes, and the cove pool had no interior detail at
all. Agents get stuck polishing one asset's ninth decimal while whole assets are missing their
first.

The replacement is **level sweeps**: get every asset *present* first, then raise **every** asset
to ~50% of reference quality, then every asset to ~60%, and so on. The frame can only score as
well as its weakest large asset, so a sweep buys more than a polish at every point below ~80%.

## The prime directive

> **Never raise one asset above the current sweep target while another asset sits below it.**

If you find yourself on a third consecutive render cycle tuning the same asset, you are doing the
old thing. Park it, log it, move on. The sweep will come back around.

---

## The loop (execute exactly this)

1. **Read `breadth-first-state.md`.** It names the current sweep target and per-asset status.
2. **Pick the lowest-status asset** (leftmost unchecked box; ties broken by table order).
3. **Work it for at most 3 render cycles.** One config change per cycle. Measure after each:
   - `python tools\shot_stats.py --dir ..\seaplane-vr-game\renders\unity_bridge` (absolute gates)
   - `python tools\compare_to_ideal.py` (similarity to reference; the global gauge)
   - **Open both PNGs and look.** The picture is the deliverable; the instruments are aids.
4. **Update the state file** — tick the box or park with a one-line reason — and append a dated
   line to its log. Do this *every* asset, *every* time. This is the compaction lifeline.
5. **Next asset.** When every asset clears the sweep target (or is parked with a recorded
   reason), raise the sweep target one level in the state file and start the next sweep.
6. Deliver renders to the user at the end of each full sweep, not each cycle.

### Anti-stuck rules (each one is a paid-for lesson; see `docs/TRAPS.md`)

- **3-cycle cap** per asset per sweep. Unmet → park with reason → move on. Parking is success,
  not failure; it is what makes the sweep finish.
- **One change per render cycle.** Two changes per cycle cost this project whole days of
  mis-attributed causality.
- **Keep the best-known-good.** The state file records the current best configuration and its
  measured mean. If a change plus its retune leaves the mean >2 points below best, revert before
  moving on. Reverting is one config edit; chasing a regression is a lost afternoon.
- **Null tests before theories.** After the second failed fix for a visual defect, stop proposing
  causes and remove a whole subsystem for one render (flat water, sun-only light, etc.).
- **Verify by rendered consequence, not by readback.** Values that echo back correctly have
  repeatedly turned out to mean the wrong thing (sun bearing convention, viewport exposure,
  never-applied FOV). If a change's effect isn't visible in the pixels, treat it as not applied.
- **Never weaken a criterion to pass it.** Changing a criterion is a `DECISIONS.md` entry in its
  own commit, exactly as `CLAUDE.md` already requires.

---

## What the quality levels mean

The **global gauge** is `compare_to_ideal.py`'s per-frame score, but sweep targets are judged
**per asset** with the checklists below plus your eyes. Do not invent per-asset percentages;
an asset "clears L-50" when its L-50 checklist is true in the current renders.

- **L-P — Present (~30%).** Exists in both relevant frames, correct position and scale, no
  render-breaking defect (missing, black, magenta, inside-out, floating, intersecting).
- **L-50.** Right silhouette and right base palette at its actual viewing distance. No single
  visual tell that screams "generated" or "placeholder" (uniform colour where the reference is
  varied, one-frequency repetition, an obviously flat material). Loose region stats in band.
- **L-60.** The asset's *primary secondary feature* reads: bedding shadow-lines on cliffs, clump
  and species variation in canopy, a broken (not uniform) surf collar, cloud masses with shape,
  distinct materials on each prop part.
- **L-70.** Variation and integration: aperiodic AND varied in expression (TRAPS D1), correct
  seat in the lighting, close palette match on the asset's own region crop, edge treatments
  (wet band at waterlines, canopy edge ramp, prop contact shadows).
- **L-80.** Fine detail: caustics, glitter path shape, ledge vegetation on the wall, plank
  texture, aircraft livery/rigging; tight measured bands on region crops.

---

## Asset inventory

Work them in this order within a sweep (structural → surface → effects → props):

| # | Asset | Where it shows | Notes / known gaps (2026-08-31) |
|---|-------|----------------|--------------------------------|
| 1 | Cliffs & landform | both frames | Bedding relief raised to 2.3 m at CodeVersion 68. Rim height 112 is settled BY MEASUREMENT (lowering it was built and scored worse — see DECISIONS). Wall still smooth at cove range; banding gate marginal. |
| 2 | Plateau & forest floor | aerial | Fine at distance. |
| 3 | Canopy & vegetation | both | 14k instances, olive-tuned. Still procedural prototypes. Ledge-plant CSV (161 clumps) exported but **never placed in UE**. |
| 4 | Open sea | aerial | Analytic Fresnel sky reflection (biggest win of the project). Glitter present under side-light. |
| 5 | Shelf & surf | aerial | Collar present, noise-broken, sized to the real 0.8–11 m shelf. |
| 6 | Cove pool | cove | Weakest asset. Interior variation currently comes from a shadow-aliasing artefact (kept deliberately — see TRAPS). No caustics. |
| 7 | Sky, clouds & haze | both | Gradient dome + cumulus + capped fog. Fog colour ≈ sky colour at distance (one constant, capped at 0.62 opacity). |
| 8 | Lighting & grade | both | Sun bearing convention is inverted vs config (see TRAPS — verify by lit face, never by readback). Side-light ~90° off camera axis is measured best. Per-shot CameraActor carries FOV + contrast/sat/gain; the viewport ignores auto-exposure entirely. |
| 9 | Seaplane | cove | Placed, scaled to 12 m, all 22 meshes — but ONE flat red material. Its 22 imported material instances exist in `/Game/Generated/Island/Hero` and are unused. |
| 10 | Jetty & tent | cove | Present (65 + 3 pieces, config-driven) but flat single-colour materials, engine-cube geometry. |
| 11 | Coast rocks | aerial | Render as bright white eggs; need limestone tone + roughness. |

Cameras/framing are infrastructure, not an asset: FOV 68 (aerial) / 88 (cove), aim at the
waterline, per-shot grades — all in `render_shots.py` with reasons inline. Do not re-litigate
them inside a sweep.

---

## How to run the pipeline (mechanics)

- Full rebuild + render: `powershell -File C:\Users\User\Desktop\seaplane-vr-game\scripts\unity_bridge\rebuild_and_render.ps1`
  (~10 min; order in that file is load-bearing).
- Render only (material/grade change, no level rebuild): launch `UnrealEditor.exe` with
  `-ExecCmds="py ...\render_shots.py"` — commandlet mode (`run_ue.ps1`) CANNOT render.
- Landform change: edit `IslandConfig.cs` defaults + bump `CodeVersion`, then
  `tools\harness.ps1 -Task export`, then `run_ue.ps1 -Script import_unity_island.py`, then full rebuild.
- Look tunables live in `scripts\unity_bridge\look_tunables.json` — **the file silently overrides
  the code defaults**; edit the JSON, never the defaults, and check `tunable_overrides` in
  `build_level_result.json`.
- After any `IslandConfig.cs` change: `tools\harness.ps1 -Task editmode` must stay 58/58.
- Every `*_result.json` records what actually applied. Read it before trusting a step.

## Compaction protocol

- The state file is updated after **every asset touched**, so no progress lives only in context.
- A fresh/compacted agent: read `CLAUDE.md` → `docs/TRAPS.md` (skim the rules in bold) → this
  file → `breadth-first-state.md` → continue at step 2 of the loop.
- New lessons go to `docs/TRAPS.md`; plan/criteria changes go to `DECISIONS.md`; neither is
  duplicated here.
