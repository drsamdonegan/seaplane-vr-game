# Breadth-first state — the single source of truth across sessions

> **SUPERSEDED 2026-09-04.** The work order is now `docs/goals/GAME-STATE.md`, driven by
> `docs/goals/GAME-PLAN.md`. This file is kept as the record of the stills work; its parked items
> were carried into GAME-STATE's look backlog and will be re-measured on captures from the game
> renderer under one sun before any is worked. Do not work this queue directly.

**Update this file after every asset you touch. Read it before touching anything.**
Method and rules: `breadth-first-plan.md`. Do not restate them here.

## Current sweep target: **the look bible's build plan** (docs/look/LOOK-BIBLE.md)

L-80 was reached on the old per-asset checklists. The bible's ten rules + 91-item build
plan are now the gauge; `python tools\shot_stats.py` prints them as NAMED gates rather
than a score. Track progress by gates-failing, not by the similarity percentage.

## Best-known-good configuration (do not regress; revert if a change + retune lands >2 pts below)

- Measured: **mean 72.1%** — aerial 80.1% (tone 83.4 / colour 58.7 / contrast 98.3),
  cove 64.0% (tone 55.5 / colour 36.8 / contrast 99.9). Unity suite 58/58.
- `look_tunables.json`: sun @ bearing 200 / elev 66. **The bearing is the direction light comes
  FROM — there is no inversion** (the old note here claimed one; see TRAPS). Elevation must clear
  the cove rim, which subtends 61° from the pool centre, skylight 0.85, fill 2.6,
  fog 0.0055 @ 350 m start / max opacity 0.62, cove_fill 0 (light exists, switched off).
- `render_shots.py` per-shot grades: aerial FOV 68, contrast 1.836, sat 1.02, gain 1.0;
  cove FOV 88, contrast 0.740, sat 1.15, gain 1.0.
- Water: analytic Fresnel sky reflection (exp 3.1, base 0.055), deep (0.028, 0.062, 0.112),
  depth scale 30 m, surf band 12 m. Landform: CodeVersion 70, rimHeight 112.

## Asset status

Tick `[x]` when the level's checklist (see plan) is true in the current renders. Park with
`[P: reason]`. Order = work order.

| # | Asset | L-P | L-50 | L-60 | L-70 | L-80 | Next action at current target |
|---|-------|-----|------|------|------|------|-------------------------------|
| 1 | Cliffs & landform | [x] | [x] | [x] | [x] | [ ] | L-60 ticked on the aerial's clear strata. L-70: relief at cove range (wall reads smooth under dapple); banding gate marginal. |
| 2 | Plateau & forest floor | [x] | [x] | [x] | [x] | [ ] | — |
| 3 | Canopy & vegetation | [x] | [x] | [x] | [x] | [ ] | Per-crown hue+brightness via PerInstanceRandom (14k individually varied crowns, verified by crop — the mottled forest the reference shows). Ledge-dot look absorbed into the varied canopy. L-80: proto silhouette sculpt if ever needed. |
| 4 | Open sea | [x] | [x] | [x] | [x] | [ ] | — (Fresnel sky + glitter) |
| 5 | Shelf & surf | [x] | [x] | [x] | [x] | [ ] | — (collar broken by 2-octave noise) |
| 6 | Cove pool | [x] | [x] | [x] | [x] | [ ] | Ripple + authored caustic (0.5-7 m band) + physical canopy dapple layered. Shadows-off measured worse a THIRD time (both frames) — dapple is real tree shadow; only its aliasing is artefact. L-70: soften aliasing via shadow resolution. |
| 7 | Sky, clouds & haze | [x] | [x] | [x] | [x] | [ ] | — (shaped cumulus; L-70: cloud shadowing/softness) |
| 8 | Lighting & grade | [x] | [x] | [x] | [x] | [ ] | — (side-light modelling, per-shot grades) |
| 9 | Seaplane | [x] | [x] | [x] | [x] | [ ] | — (native materials verified by crop: red fuselage, cowling, floats, struts distinct. L-70: contact ripple/wake, livery check) |
| 10 | Jetty & tent | [x] | [x] | [x] | [ ] | [ ] | L-50 ticked with a caveat: 4-tone planks + wet piles are built and persisted, but at the graded framing they are ~2 px and unreadable. Visibility is a framing/composition question, not an asset one — decide at L-70. |
| 11 | Coast rocks | [x] | [x] | [x] | [x] | [ ] | Grounded, surf breaks around them, albedo (0.56, 0.53, 0.46). L-70: shadow side reads charcoal vs reference's pale boulders — compare lit-side crop. |

## Log (append one dated line per asset touched; newest last)

- 2026-08-31: File created. Baseline 72.1% locked. L-50 sweep open: assets 6, 9, 10, 11 below target.
- 2026-08-31: Baseline VERIFIED by rebuild + re-measure: mean 72.1% reproduced exactly (aerial 80.1, cove 64.0). The config listed above is confirmed on disk, not just claimed.
- 2026-08-31: Asset 6 (cove pool) cycle 1: colour-ripple noise on the depth alpha (make_water_simple.py). Pool shows real teal ripple bands by eye; mean 70.9 (within tolerance). L-50 ticked.
- 2026-08-31: Assets 9/10/11 staged in one rebuild (visually disjoint, attribution by inspection): seaplane native materials, 4-tone jetty wood, M_Coast_Rock.
- 2026-08-31: **L-50 SWEEP COMPLETE.** All 11 assets clear (10 with a framing caveat). Mean 71.1 (baseline 72.1, within tolerance; the ripple + prop changes cost ~1 pt of similarity while removing three placeholders). Seaplane 22/22 native materials verified by crop; rocks grounded. Target raised to L-60.
- 2026-08-31: L-60 verification pass against current renders: 2, 4, 5, 7, 8, 9 already clear by inspection. Open: 1 (cove-range bedding, obscured by dapple), 3 (ledge plants read as floating dots), 6 (dapple is the artefact to replace), 10 (parked: framing), 11 (lighten rocks).
- 2026-08-31: **L-60 SWEEP COMPLETE** (assets 3 and 10 parked with recorded reasons). Cycle 1 removed foliage shadows + added caustic: cove collapsed to 31.1 — third independent proof the canopy dapple is load-bearing on BOTH frames. Cycle 2 reverted shadows, kept caustic/seating/rocks: mean 71.3, cove 64.0 (colour 37.3, a new cove best). Target raised to L-70.
- 2026-08-31: **L-70 SWEEP COMPLETE** (parks: 3 proto-silhouette, 9 wake, 10 framing). Cycle A+B landed together (render script read at launch): wet band at the waterline, wider fine octave, softer clouds, CSM 4096 (dapple now leaf-scale, visibly better), aerial grade 1.855. Mean 71.9; aerial 80.3 = project best, contrast 99.5%. Target raised to L-80: the authored-detail tier — proto silhouettes, wake, close-range rock relief, livery — which is where the remaining distance to 85% lives (cove tone 55.8, colour ~58/37.5).
- 2026-08-31: L-80 opened. Asset 9: mooring wake built (contact disc + 6.5 m ring, config-driven position, folded into the foam term so colour/opacity/roughness react together). Verified by crop; mean held 71.9. Asset 9 L-70 ticked (wake was its park reason).
- 2026-08-31: L-80 remaining, in order: 3 (shrub/tree proto silhouettes — Unity-side, TreeProto.cs), 1 (close-range wall relief), 11 (lit-side rock tone), 10 (framing decision), and the similarity gap itself (cove tone 55.8, colour ~58/37.6 — the 13 points to 85% live here).
- 2026-08-31: Asset 3 resolved through L-70/L-80: PerInstanceRandom hue lerp (olive<->blue-green) + decorrelated brightness 0.82-1.30 in M_Island_Canopy. Crop-verified: crowns individually distinct, mottled like the reference. Metric flat at 71.9 (512px downsample barely sees per-crown texture) — picture-first call, per plan.
- 2026-08-31: L-80 remaining: 1 (close-range wall relief/normals), 11 (lit-side rock tone), 10 (framing decision). Honest position vs the 85% goal: aerial 80.3 and closing; cove measured as structurally capped near ~64 under this landform+reference pairing (rim change built, scored worse, reverted — see DECISIONS). The similarity metric is also composition-blind and undercounts texture-level wins; both instruments recorded.
- 2026-08-31: FRAMING DECIDED (asset 10 park resolved): cove camera 3 m / 0.55 R aiming at the beach band — the reference's station; plane now in full profile at the waterline. Metric 62.6 vs 63.5 old framing; composition governs (see DECISIONS). Cove grade 0.740.

## BLOCKED on the 85% MEAN target — needs a user decision (2026-08-31)

The arithmetic: mean 85 with the cove at its measured ceiling (~64) would need the aerial at
106%. Impossible. So the mean target stands or falls on the cove — and the cove's ceiling has
now been probed by measured experiment in every category: grades (5+ bracket sweeps), lighting
(bearing sweep 200/125/95/65, elevation 46/58/64, three fill scales, a practical light),
landform (rim 112 -> 76 built, scored worse, reverted), and framing (two stations measured;
the reference's own station now adopted). The residual gap is the wall-vs-water share set by
criterion #1's enclosure ratio (2.0), colliding with a cove reference frame that depicts a
WIDER cove than the aerial reference's own pothole — the two ideal frames are mutually
inconsistent (documented in DECISIONS 2026-08-31).

Decisions only the user can make:
1. Re-baseline the target per frame (e.g. aerial 85 / cove 65), or grade the cove against a
   consistent reference crop — the goal stays meaningful, the contradiction is acknowledged.
2. Authorize a genuine cove widening (rimRadius up, not just rimHeight down) — reverses
   criterion #1 AND departs from the aerial reference's own pothole proportions.
3. Supply a replacement cove reference consistent with the aerial's pothole.

Still workable WITHOUT input (aerial's remaining ~5 pts; cannot close the mean gap alone):
sea palette cells, forest hue tuning, close-range wall relief, lit-side rock tone.
- 2026-09-01: Look bible created (docs/look/LOOK-BIBLE.md) — its build plan supersedes the old per-asset next-actions. Sweep A list = items 1, 2, 3, 5, 8, 9, 12, 15, 16, 17, 20, 23, 24, 25, 27, 28, 29, 33, 39, 40, 41, 42, 43, 50, 52, 58, 59, 74, 75, 76, 81, 82.

## 2026-09-01 — bible implementation, session 2

**Gate progression this session: 16 → 11 → 10 → 9 failing.**

### Reference-calibrated the gates themselves (DECISIONS 2026-09-01)
Ran the bible gates on the three ideal frames. `texture_energy >= 6` is sound and generous
(references measure 18.7 / 18.4 / 22.2; we sit at 2.2–3.0). `v90_share` 1–9% and the green-water
rule are sound. `lit_rock_r_minus_g >= 6` was WRONG — it failed two of the three references
(1.0 / 5.0 / 23.0) — and is corrected to `>= 1.0`, keeping the sign without asserting a magnitude
only the aerial supports.

### The cove wall: four wrong theories, then a null test
The cove renders its wall as flat tan with no bedding. Ruled out in order, each with evidence:
- *not the material* — same mesh, same `M_Island_Limestone` shows 66–172 luma range over 23–51
  steps on the aerial's outer cliffs;
- *not the camera aim* — an all-mesh raster through the cove camera (offline, from `island.glb`)
  puts limestone at 74–79 m covering 69% of the frustum, spanning 0–43 m of height, near-vertical;
- *not the LUT coordinate* — u sweeps ~370 of 2048 texels across that height range;
- **null test settled it**: forcing the material UNLIT took the wall column from range 14.2 / 1
  step to range 48.0 / 13 steps. So lighting flattens it 3.4x AND the albedo is itself too flat.

**Root cause found in `IslandConfig.cs`: `thicknessMin/Max = 2.0/24.0` → mean bed 13 m → only
4.1 beds inside the cove's visible 43 m.** The aerial sees 147 m of cliff (~11 beds) and therefore
looked fine. Changed to **1.2–7.0** (CodeVersion 71), forcing `ringSpacing` 0.60 → 0.40 to keep
three mesh samples per bed. Simulated CV 0.701 before touching Unity; built CV 0.626, thinnest
bed/spacing 3.03, EditMode 58/58, glb 52.7 → 60.8 MB. Stopped at 1.2 rather than cliffs.md's 0.8
because TRAPS D1 (corduroy) is real — the defence is CV + log-uniform expression + bundling.

### Also settled
- **Sun elevation 56 → 66.** The cove rim subtends `atan(112/62) = 61°` from the pool centre, so
  ANY sun below 61 leaves the pothole in permanent shade. Cove mean luma 76.8 → 129.1, wall_shade
  80 → 134.6 (in band), banding gate 0.325 → 0.146 (cleared).
- **Per-shot gain**: cove 1.0 → 1.75, aerial 1.0 → 0.80 (aerial V>0.9 21.8% → 14.0%, still over).
- **Water shallow opacity floor 0.04 → 0.15** — at 4% the jade stop could not tint anything, so
  the shelf rendered as bare seabed.
- Three authored textures were not reaching pixels for three different reasons (TRAPS): cloud
  mask sampler mismatch (fixed), `T_Sand_Grain_D` **sampled by no material at all** (open),
  `T_Water_Ripple_N` **near-blank** (sd 0.0116, ~1° slopes vs 11.6° designed) (open).

### Open, in priority order
1. `T_Water_Ripple_N` is blank and `T_Sand_Grain_D` is unused — both feed rule 9, which is the
   largest measured deficit (ours 2–3 vs references 18–22, and the references carry texture in
   EVERY region including open water: see `tools/texture_energy.py`, new).
2. Karst albedo clips to white splatter: 39 blobs on the wall at rgb(214,210,197) over a
   rgb(122,108,89) base = 1.75x, right at the `LIME_KARST_CLAMP` 1.60 ceiling.
3. No green anywhere in the water on either frame (rule 5); references measure 6.1% / 18.8%.
4. Aerial V>0.9 at 14.0% against a 1–9% band.
5. Ledge foliage reads as stickers — hard black `M_Veg_ContactShadow` ellipses, unlit paint.
6. REVIEW gap 1 (slot/entrance channel + arch) still unowned by any bible file.

## 2026-09-01 (later) — sun, water and the instrument

**Gates 16 → 8 across the session.** Both green-water gates and the cove's lit:shade and
wall_lit banding gates now pass; the cove pool is turquoise and the wall is stratified and warm.

### Best-known-good configuration (revert to this)
- `look_tunables.json`: sun **bearing 200 / elevation 76 / intensity 4.0**, skylight 0.74,
  fill 3.0, fog 0.0055 @ 350 m.
- `render_shots.py`: cove FOV 88, gain 1.10, contrast 1.200, sat 1.05;
  aerial FOV 68, gain 0.92, contrast 1.350, sat 1.02.
- Water: Schlick Fresnel (exp 5.0, F0 0.02), `LADDER_CLARITY = 2.5`, shallow opacity floor 0.15,
  cove reflection occlusion (r 58→132 m, cliff mix max 0.80).
- Landform: **CodeVersion 71**, bed thickness 1.2–7.0 m, ringSpacing 0.40, rimHeight 112.

### Sun: the geometry decides it, and it is a three-way trade
The rim subtends **61°** from the pool centre but **74°** from the near pool at r=29.5 where the
camera sits. Measured, in order: bearing 65 / elev 66 lit the pool and left the far wall dark
(wall 64.8, unlit, flat); bearing 200 / elev 66 lit the wall (120.6) and put the near pool in
shadow (pool luma 16, green 0.00%); **bearing 200 / elev 76 lights both**. Sun intensity is NOT a
further lever on the wall — 4.0 → 6.8 moved it only 72.9 → 81.1 while overexposing the aerial,
so the cove wall is lit mostly by ambient. Reverted.

### Water: what worked, and one thing that looked right and was not
- `LADDER_CLARITY = 2.5` was the green fix. The stop colours were always right; their DEPTHS
  assumed shallower water than `cove.floorDepthM = -10` builds.
- **Cove reflection occlusion** was the brightness fix: the analytic sky reflection had no notion
  of occlusion, so a pool inside a 112 m pothole was mirroring open sky. Adding a radial cliff
  mix took water saturation 0.57 → 0.79 (reference 0.82) and water R 83 → 32 (reference 24).
- **Do not remove the ladder's working-space gain.** It looks like double-counting once the
  Fresnel is physical, but it is a multiplier, so it scales the G−B MARGIN too. Removing it took
  rule 5 from 2.83% to 0.01% while darkening the water by only 10%. Tried, measured, reverted.

### The instrument was wrong three times this session
Recorded in DECISIONS with evidence: `lit_rock_r_minus_g >= 6` failed two of three references;
rule 5's global 1% threshold exceeded ideal-01's own 0.72%; and the cove's `wall_lit`/`wall_shade`
boxes had drifted **31.5% and 45.8% into the water** after the framing change, which inflated
wall brightness (118.7 reported vs 73 actual) and pinned the banding peak at 58.6 px through
every content change tried against it. Check the instrument when a number will not move.

### Open, in priority order
1. **Cove wall brightness** — luma 73 against a 130–180 band, and shade 56 against 95–150. Not
   reachable via sun intensity (measured). Next candidates: raise the skylight, raise limestone
   albedo, or accept that a pothole interior is genuinely darker than the band assumes and
   re-derive the band from ideal-02's own wall (its rock mean is 90.1).
2. **Rule 9 texture energy** — the largest measured deficit and now well localised by
   `tools/texture_energy.py`: cove rock/sand median **1.7** against the references' 21.6–31.5,
   and the references carry texture in EVERY region including open water (14–17).
3. **`wall_shade` banding 0.38** — the left flank still concentrates power at one frequency.
4. Ledge foliage reads as stickers: hard black unlit `M_Veg_ContactShadow` ellipses.
5. Karst still clips to pale blotches on the wall (clamp now 1.34, was 1.60).
6. REVIEW gap 1 (slot/entrance channel + arch) unowned by any bible file.

### Contact-shadow pads: opaque black -> modulate (kept, at the cost of one gate)
`M_Veg_ContactShadow` was an OPAQUE unlit near-black lens per plant, authored to fake contact
darkening in a forward renderer. On the cove's near-vertical wall those lenses read as flat black
stickers lying in each plant's local plane, and being unlit they did not respond when the sun
moved twice this session — the REVIEW predicted exactly this ("paint, not shadow ... must be
re-verified if the sun moves"). Changed to `BLEND_MODULATE` at 0.55 grey, so a pad now multiplies
whatever bedding course it falls on and keeps that course's colour and texture.

**This costs a gate and is kept anyway**: `not banded [wall_lit]` went 0.229 → 0.328, because the
pads sit inside that sample box and the metric sees their dark ellipses. The picture is the
deliverable and the black stickers were one of the loudest "reads as cheap instantly" tells in
the frame. Gates 8 → 10 (the other flip, aerial `sunlit rock is warm` at R−G 0.0 against a 1.0
threshold, is marginal and has toggled between runs).

### The cove wall's brightness is now a GEOMETRY limit, not a tuning one (parked, evidenced)
Four levers were measured against it and all four are exhausted or wrong:

| lever | result |
|---|---|
| sun intensity 4.0 → 6.8 | cove wall +11% only (73 → 81); the wall is ambient-lit, not sun-lit. Cost the aerial its midtones (p50 75.7 → 129.4) because the sun lifts the SEA, ~60% of that frame, more than the rock. Contrast could not claw it back (mean went 126 → 130). |
| skylight 0.74 → 1.02 | folded into the above; same conclusion |
| `cove_fill` practical, 90000 | wall 247 clipped, 91.8% of frame above V0.90, texture energy **0.00** — a white card |
| `cove_fill` practical, 14000 | wall 196, texture energy 3.95 → **0.70**, lit-rock R−G **−12** (blue). It is shadowless and cool, so it lifts the wall by destroying the relief shading and warmth the wall is graded on |

**The real constraint, measured:** the cove wall is near-vertical and the sun must sit at
elevation 76 to clear a rim that subtends 74° from where the camera stands. A 76° sun strikes a
vertical face at cos(76°) = 0.24; the reference's ~55–65° sun strikes its wall at ~0.87 — 3.6×
more. Our enclosure ratio of 2.09 buys the overhang's drama and costs the wall its sunlight, and
at this ratio the two cannot both be had. Reference rock p90 is 182.9; ours is 80.3.

The honest options are (a) accept it, (b) widen the cove — `rimRadius` up, which reverses
criterion #1 and is a recorded user decision, or (c) re-derive the wall band from a pothole of
our own proportions. Parked at (a); `cove_fill_intensity` back to 0.

## 2026-09-01 (blocker-plan execution) — gates 10 → 5 → renamed baseline

Plan: `docs/goals/blocker-plan.md` (FINAL). Verified by a 4-agent adversarial workflow before
execution; its fatal catch (the Emissive owner conflict) and both gate-inconsistency catches
were real and are recorded in DECISIONS.

- **F1 per-shot sun: DONE.** `per_shot_sun` in look_tunables (cove 200/76, aerial 65/56),
  applied by render_shots with skylight recapture + 180-tick settle + inertness gate;
  `sun_math.py` is the single formula copy; the water's wake bakes the cove sun, its glitter
  the aerial's. Aerial recovered rules 1/3/4/5. Aerial grade retuned: gain 1.00, contrast 1.475.
- **F2 cross-light: ANSWERED NO** (bearing 135 bracket: 7 cove fails vs 6; at elev 76 the
  horizontal component is too weak to model relief and the moved shadow costs the beach).
- **F3 pool bounce: DONE, parked at k=0.3** (see DECISIONS). wall pair 129.8/~104 both in band;
  ratio 1.24/1.25 and p90 111/120 parked within noise of their gates.
- **F4 banding: INSTRUMENT FAULT, fixed + recalibrated** (DECISIONS). Both banding gates pass.
- **F5 karst retune: DONE** + manifest assert. Sunlit wall patches te 7.7–9.7 (was 1.7).
- **F6 LUT.B relief: DEFERRED** — the offset span (oMin/oMax) is not exported to the bridge
  (Unity writes it only into its own material), so the perturbation cannot be physically
  scaled. Needs an ExportBuilder change + re-export first, or a declared calibrated tunable.
- **F7 sea texture: parked at cap.** Cells 19/47 m + seagrass 11/27 m. Aerial water 3.1→5.47
  (gate 7.5), aerial frame 2.29→4.74 (gate 6). Next lever: the cells only affect depth>10 m;
  the turquoise shelf itself remains smooth — shelf-depth mottle or wider cell gate.
- **F8 (ue03 aerial-into-cove + channel.md items): NEXT.** `docs/look/channel.md` exists
  (workflow-authored, all values pixel-sampled; the wall-shadow-on-water ratio 0.25–0.27x is
  twice-measured and sun-independent).
- **F9 fog: closed without action** — per-shot sun recovered aerial rules 1/3.

Current failing gates (9, but 3 are the NEW region gates naming old deficits): cove rule 4
(0.04% — needs its first real sparkle), cove rule 9/9b/9c, cove p90 111/120, cove pair ratio
1.24/1.25, aerial rule 9/9b/9c. The similarity gauge and pictures both at project bests.

## 2026-09-01 (F8) — the third framing exists: ue03-aerial-into-cove

Three cycles: canopy-blocked (300 m out — the rim occludes any shallow approach; a pothole
demands a diving view), half-shadowed pool (sun elev 70 insufficient from this angle), then the
keeper: **80 m out / 340 m up at bearing 140, FOV 62, aim biased toward the slot, per-shot sun
65/76.** The frame now contains, at once: the full pool ladder, the beach ring, the rim's
bedding as contour bands, the moored seaplane, and — for the first time in any render — the
CHANNEL, top-left, with its own water body (channel.md's subject). Gates wired to ideal-04's
own measurements (green 18.8%→gate 9.4%, water te 17.4→8.7, rock te 31.5→15.8).

ue03's opening numbers, all near-misses on the corpus's hardest reference: green 6.40%/9.40,
water te 7.77/8.7, rock te 4.71/15.8 (the rim is seen at a steep, mip-hostile angle), rule 4
0.02% (needs its sparkle), p90 100.1/120.

### The queue, in order (fresh agent starts here after CLAUDE.md → TRAPS → plan files)
1. **ue03 grade + polish bracket** (2 cycles): gain up for rule 4/p90; check saturation rule.
2. **Channel water** (channel.md items): the in-frame channel reads deep navy; the spec's teal
   #1ba29a needs a shallower channel seabed (Unity `IslandConfig` slot depth) or a
   channel-scoped ladder tweak. Spec table at the end of docs/look/channel.md.
3. **Rule 9 residuals**: cove rock 4.6/10.8 (TAA/mip smear at cove range -- karst agent's +2
   mip stress row says the map has more to give; investigate r.Streaming / LODBias / TAA
   sharpening), aerial water 5.47/7.5 (cells only act past 10 m depth; consider shelf mottle
   density), ue03 rock (steep-angle mips).
4. **F6** after exporting bedding oMin/oMax through config_echo.json (ExportBuilder change).
5. Jetty visibility at ue03 range; ideal-04 jetty palette (REVIEW gap 2); seaplane aerial read
   (gap 3); foam-lace arbitration (contradiction 3).

### Queue item 1 — ue03 grade: DONE (2 cycles kept, 3rd reverted)
`gain 2.05 / contrast 0.780 / FOV 62 / sat 1.05`. Tone against ideal-04 went mean 46.9 -> 89.6
(ref 88.1), p05 4.1 -> 33.2 (29.4), p50 24.8 -> 70.6 (74.2), contrast 26.3 -> 5.2 (6.6). ue03's
own gates 7 -> 3; total 16 -> 12.
Cycle 3 (contrast 0.900, buying highlights with the p05 headroom) was REVERTED: it cost the tone
match (mean -> 81.4, p05 -> 22.6) for +0.04% of rule 4. **Rule 4 on ue03 is content, not grade** —
the frame contains no near-white because it has no sparkle/foam/wet-sand; parked for the sparkle
work, alongside the identical parked reason on ue01.

**Observation from ue03 (queued, not chased — breadth first):** the blue "confetti" through the
canopy on the island's outer flank is NOT a bug — it is the shoreline, sea and surf correctly
visible between coastal trees. But at ue03's near-overhead angle the open water there renders as
a fine dither speckle (ripple-normal aliasing at a viewing angle no previous shot had). Add to
the queue behind the rule-9 work; likely the same sampling-path family.

### Queue item 3 (rule 9) — ROOT CAUSE FOUND, and it was never the texture
Diagnosed read-only, then fixed. Two findings, both in DECISIONS 2026-09-01:
1. **The "4x delivered vs predicted" texture gap was an arithmetic error in my own offline
   model** (`karst_retune/measure.py` predicted in linear albedo units x an assumed BASE_LUMA
   140; the wall renders at 87 and the framebuffer is sRGB, which compresses relative contrast
   by 1/2.4). Corrected prediction 4.68 vs measured 4.36 — 93%. The karst map and the whole
   sampling path are correct and EXHAUSTED; albedo cannot satisfy rule 9 (clamp ceiling 3.2x
   against a 2.4x display encode). Do not retune the texture again.
2. **Rule 9 on rock is a LIGHT-RATIO deficit.** References carry a linear p95/p5 light ratio of
   7.9-23.6x inside one 16px block; ours carried 1.4x, because sun x cos(76) = 0.97 was
   outweighed by a SHADOWLESS fill at 2.79 — and `r.ForwardShading=True` means there is no
   SSAO at all, so flat ambient is genuinely flat.
**Fix applied:** sun 4.0 -> 16.0, fill 3.0 -> 0.5, skylight 0.74 -> 0.50, cove sun elevation
76 -> 52. Measured: cove rock te 4.63 -> 9.29, ue03 rock te 8.67 -> 13.87, aerial 7.39 -> 12.57,
cove rock p90 111 -> 132, in-block ratio 1.4 -> 1.55 median / 3.06 p90. All three grades had to
be re-solved for the new light budget (3 cycles; grades are calibrated to a light level).
Also landed: the karst triplanar gained its missing **XY projection** — it had only two VERTICAL
planes, so every horizontal terrace and the plateau sampled a projection it lay flat in and got
a 1-D smear. Correctness fix; metric-neutral.

### INSTRUMENT PASS — ten gate defects found and fixed (DECISIONS 2026-09-01)
Triggered by adding a third shot. The worst: **five gates were SILENTLY SKIPPED on ue03**
(no REGIONS entry -> both wall-pair bands, the pair ratio and both banding gates produced no
result at all), and three more gates (frame contrast, subject framing) were guarded by
hardcoded shot names that match none of the shots we actually render. Also fixed: rule 1b's
flat 120 with an ideal-02 message; rule 9's flat 6.0 that traced to NO reference measurement;
rule 4's code/message disagreement (0.5% vs "1%"); wall-pair bands graded against the wrong
frame; and a resolution bias — `texture_energy` and `banding` are fixed-PIXEL measures compared
across 1672x941 references and 1920x1080 renders, so the block now scales with image height.
Every threshold in the file is now derived from the paired reference's own measurement.

### Grades re-solved (best-known-good)
cove 1.55 / 1.200, aerial 0.31 / 1.100, ue03 1.38 / 0.700. Tone vs paired references:
cove 87.7/81.4 mean, aerial 91.1/92.4, ue03 92.5/88.1; contrast 6.20/7.02, 8.05/9.43, 6.01/6.55.

**Trap worth remembering:** I measured three renders and drew conclusions before noticing they
predated the change (an identical rock_p90 to 0.1 was the tell). Check render mtimes against the
edit before believing a measurement.

### Queue item 2 (channel) — root cause was BATHYMETRY, and it is now gated
docs/look/channel.md says twice that the channel's colour is bathymetry, not material ("the
difference is bathymetry (shallow sill) and a bright bottom"). The reference reach is a SILL --
emerald bank 1-1.5 m, teal core 1.5-3 m, cyan 3-6 m. Ours was a FJORD: `slot.floorDepth = -18`,
18 m through the whole visible reach, **1.8x deeper than the lagoon**, so the depth ladder
correctly resolved it to navy and no colour work could ever have fixed it.

**`slot.floorDepth -18 -> -6`** (CodeVersion 72; C# default and the serialized asset changed
together, per CLAUDE.md). At -6 the reach lands between the ladder's jade (3.75 m) and teal
(8.75 m) rungs. EditMode 58/58; the lagoon-to-sea navigability gate holds at 6.93 m (was 9.45).
`slot.wallStartDepth` deliberately NOT raised in the same change -- its own tooltip records that
a shallow lip renders as blown white surf down both walls, and channel.md measures the coveward
reach as glass. The corridor shelter term has to land first.

**Gate shipped with the fix:** "channel is a sill, not a fjord" measures G>=B share over the
channel crop specifically -- the whole-frame green gate cannot see a channel that is 8% of the
frame. It read 4% (median G-B -19) before the change, which matches the analyst's independent
hand measurement.

### Queue item 4 (F6) — UNBLOCKED and implemented
The blocker was that `BeddingTable.BakeLut` normalises LUT.B by an offset span written only into
the Unity material, so the Unreal side had a relief channel it could read but not SCALE.
`ExportBuilder` now exports `bedding.offsetMinM/offsetMaxM` (EditMode 58/58), and
`build_limestone` finite-differences LUT.B into a tangent-space lip term
(`LIME_BED_RELIEF_STRENGTH = 0.45`, under 1.0 because the mesh already carries the bedding as
geometry and double-counting would emboss). The term is INERT until the next export refreshes
config_echo -- a stale echo degrades to today's behaviour rather than producing a slope in
unknown units.

### The light-ratio trade-off, measured (rock wants direction, water wants ambient)
Moving radiance out of the shadowless fill into the sun was decisively right for ROCK:
cove rock te 4.63 -> 9.29, aerial 7.39 -> 13.39, ue03 8.67 -> 12.51, and rock p90 111 -> 132.
But I cut the SKYLIGHT in the same change (0.74 -> 0.50) and that was wrong: the cove pool went
from turquoise to navy and the green-water share collapsed to 0.03%. The fill was the flattener
(2.79 of the wall's 3.76 radiance and shadowless, so it cannot shade relief); the skylight is
what the WATER's colour reflects. Skylight restored to 0.95 with the fill left at 0.5.
**Rule for next time: fill and skylight are not interchangeable. Cut the fill for rock contrast;
keep the skylight for water colour.**

### Queue item 2 (channel), cycle 1 result: right direction, not yet enough
`slot.floorDepth -18 -> -6` moved the channel gate 4% -> 7% G>=B (needs 13%). The reach is
shallower but still reads navy, and the same render shows the whole-frame water darkening from
the skylight cut, so the channel number is confounded. Re-measure after the skylight restore
before cutting the floor further; if it is still short, the next lever is the corridor SHELTER
term (the analyst's step 2) rather than more depth, because `wallStartDepth` cannot come up
until the shelter exists (blown-surf tooltip).

**Seventh instrument error, caught before it cost a cycle:** I set the new channel gate's
threshold to 35% on the analyst's recommendation without measuring it. Running the statistic on
ideal-04 over channel.md's OWN stated reach gives 25.2% -- the gate would have demanded the
render beat its reference. Corrected to 12.6% (half the reference's own share, the established
convention). The lesson is now general enough to state plainly: **every threshold gets measured
on the reference before it ships, including thresholds handed to you by a careful analyst.**

### Still open at the end of this pass
- ue03 "frame shows its subject": 9.6% water against ideal-04's 48.5-80.9%. The forest eats the
  frame; this is a FRAMING fix (tighter FOV or a station closer to the pool), not a look fix.
- rule 4 on all three shots: the near-whites in the references are sunlit ROCK (78% land in
  ideal-02, 98% in ideal-04), not water sparkle -- measured. So rule 4 and rule 1b are one
  deficit, and the sparkle work is NOT the lever for them. The MPC now feeds each shot's own
  sun to the sparkle lobe, which was a real bug (a 2.7-degree lobe aimed at another shot's sun
  can never fire), but it is not what rule 4 is asking for.
- cove clipping 0.250% against a 0.2% gate, located at the waterline (surf/wet sand).

### End of pass — 13 gates, and the honest picture assessment
Best gate count of the session (19 -> 13), against a gate set that is far more complete than the
"8 failing" of the previous session: five gates that could not RUN on ue03 now run, and three
that fired on no shot at all now fire on all three.

Landed this pass and holding: ue03 grade + FRAMING (60 m out / 210 m up / FOV 42 -- water share
9.6% -> 31.2% -> passing; sized by a closed form on the pool's angular size that predicted 11%
against a measured 9.6%, so it was solved rather than bracketed), the channel gate PASSING after
the slot floor cut, the cove's green-water and wall-pair gates passing, and the light-ratio
change that roughly doubled rock texture everywhere.

**But the cove regressed as a PICTURE and the gates said so in a way worth reading:** rule 1
(lit rock R-G >= 1) failed on ALL THREE shots at -1 to 0. Channels saturating together go
neutral, so a systematic R-G of ~0 across three different framings is the signature of clipping,
not of a colour choice -- and by eye the cove wall was bleached white and blotchy where the karst
hit its ceiling. Sun 16 -> 11 to put headroom back, keeping the sun well above the 0.5 fill that
bought the texture in the first place.

**Method note for the next agent:** three of this session's most expensive detours were grade
chases triggered by a LIGHT change. Grades are calibrated to a light level; when the light
budget moves, re-solve all per-shot grades in ONE cycle from measured percentiles rather than
bracketing them one shot at a time. Measure mean/p05/p50/p95 against the paired reference, then
set gain from the mean and contrast from the p95:p05 ratio -- two numbers, solved, not hunted.

### NEXT PASS — top item, fully diagnosed and ready to execute
**The aerial's rule 4 is a SKY-TO-SCENE BALANCE problem, and the arithmetic is done.**
Measured on the top 10% of frame: ideal-01's sky band is mean luma 203, max V 250, with 76.65%
of it above the V229 line. Ours is mean 166.8, **max V 228 — literally zero pixels above the
line**, which is the entire reason rule 4 reads 0.36% against a 4.47-13.41% band.

It is NOT the sky's colour. `make_sky.py`'s horizon constant is (0.44, 0.62, 0.86) linear, which
encodes to sRGB (180, 207, 240) -- the reference's sky band measures (180, 207, 232). The dome is
already the right colour and is being crushed by the shot grade: the reference's sky sits at
**2.2x its frame mean**, ours at 1.74x. So our non-sky content is too bright RELATIVE to the sky.

Two candidate levers, in order:
1. Raise the dome's emissive so the sky clears V229 while the frame mean stays on the reference.
   Linear scale needed on the horizon stop is roughly (1.98, 1.47, 1.35) -> (0.87, 0.91, 1.16).
   **Caution, and this is the whole reason it is not a one-liner:** `make_water_simple.py` builds
   its Fresnel reflection from the SAME two constants on purpose ("so sea and sky agree by
   construction"), so raising the dome brightens every water pixel too. Change both together and
   re-measure the water gates in the same cycle, or the sea will simply absorb the gain.
2. Or darken the sea/island so the sky rises relative to them -- cheaper, but it fights the
   rock-brightness gates that were just won.

Also queued from this pass: ue03's `not banded [wall_lit]` at 0.58 @ 36.8 px. That period is
~3.3 m at ue03's scale, which is the BED THICKNESS (1.2-7 m, mean 2.9) -- seen from overhead the
rim terraces read as regular concentric rings. Unlike the earlier banding failures this one is
mid-band and real, not the instrument's bin cap.

### The clipping was a CEILING problem, not a light problem (measured both ways)
Worth the record because the obvious lever was the wrong one, twice over:
- Sun 16: rock texture and p90 at their best (cove rock te 10.51, p90 141.5) but `rule 1`
  (lit rock stays warm) failed on ALL THREE shots at R-G -1 to 0, and the cove wall read
  bleached and blotchy by eye.
- Sun 11: warmth restored on all three, and it cost exactly what the sun had bought --
  gates 13 -> 18, cove rock p90 141.5 -> 120.5, rock te down everywhere.

Neither is the answer, because the variable was never the light. `LIME_ALBEDO_MAX = 0.86`
linear lets limestone run to white under any strong key; channels saturating together is what
makes R-G go to zero. Cut to **0.62**, which caps the wall near sRGB 208 -- exactly where the
references' own brightest rock sits (ideal-02 p90 189.7, ideal-04 209.0) -- with the sun
restored to 16. The wall can now take a bright key and stay the colour of stone.


## PASS COMPLETE — 2026-09-02. 16 gates, and the session's central finding

**The limestone's colour is destroyed by the LIGHT, not missing from the paint.** A null test
(limestone forced unlit) measured raw albedo at saturation **0.535 / R-G +34** -- better than
ideal-04's own 0.53 -- against **0.06 / -1** as rendered. Ninefold desaturation, and it is the
captured SkyLight: a real-time capture of a blue sky is blue ambient, and blue ambient over warm
rock averages to grey (the "blue cliffs" mechanism TRAPS records once already). Cutting skylight
0.95 -> 0.55 took lit-rock saturation to 0.208 (ideal-02 measures 0.23) and R-G to +8 (+5), and
`rule 1` passed on all three shots for the first time.

This closed off three of the four preceding cycles as misdirected: backing the sun off 16 -> 11,
capping `LIME_ALBEDO_MAX` 0.86 -> 0.62, and re-grading were all attempts to fix a paint problem
that did not exist. **Do not spend another cycle on limestone albedo, karst contrast, bedding
tone or the albedo ceiling for a warmth failure. Measure the ambient.**

### THE NEXT CHANGE, fully diagnosed — the cove pool is a FJORD like the channel was
Measured against ideal-02:

| | water luma | water rgb | G/B | rock luma | water:rock |
|---|---|---|---|---|---|
| ideal-02 | 71.9 | (24, 83, 98) | **0.85** teal | 90.2 | **0.80** |
| ours | 51.0 | (8, 58, 110) | **0.53** blue | 111.1 | **0.46** |

Our pool is too dark AND too blue, and the cause is the same one that made the channel navy:
`cove.floorDepth = -10` puts the whole pool past the ladder's jade (3.75 m) and teal (8.75 m)
rungs onto the blue ones. Cutting the CHANNEL's floor -18 -> -6 fixed the channel gate; the pool
needs the same treatment. **Recommended: `cove.floorDepth -10 -> -6`** (C# default AND the
serialized asset together, bump CodeVersion, EditMode, scene, export, import, full rebuild).
Watch the `lagoon-to-sea min depth` and `enclosure ratio` gates, and re-check the seaplane's
draught (0.55 m) and mooring depth after.

Secondary, if the pool is still short of teal: the cove reflection-occlusion mix
(`COVE_MIX_MAX = 0.80` toward a very dark cliff colour 0.055,0.049,0.040) was tuned when the
scene ambient was high; at skylight 0.55 it now over-darkens. It is one constant.

### Also open
- rule 4 on all three: the references' near-whites are sunlit ROCK (78% land in ideal-02, 98%
  in ideal-04), and separately the aerial's SKY has zero pixels above the V229 line where the
  reference's sky is 76% above it (full arithmetic recorded above).
- ue03 rock brightness (p90 75 against 157) and its terrace banding at 36.8 px ~ the bed
  thickness, seen as concentric rings from overhead.
- ue03's grade is PARKED at gain 0.58 / contrast 0.700 after 3 cycles: its tone is close
  (mean 93.5/88.1, contrast 6.05/6.55) and its remaining failures are rock brightness, not grade.


## PARKED, with the arithmetic — the cove pool reads ~20 m deep in a 6 m pool

`cove.floorDepth -10 -> -6` (CodeVersion 73) landed and did real good: cove water luma
**51.0 -> 71.2** against ideal-02's 71.9 (essentially exact), water:rock 0.46 -> 0.61 (0.80),
and two landform gates moved TOWARD the reference as a side effect -- enclosure ratio
**2.09 -> 2.04** (reference ~2.05) and overhang 13.6 -> 14.8 m (~16).

But the pool is still BLUE, not teal, and the cause is now narrowed to one thing with two
suspects ruled out by test rather than by argument:

**The arithmetic.** At 6 m the ladder's own chain gives `lerp(jade, teal, 0.45)` =
linear (0.084, 0.447, 0.332), i.e. **G/B 1.35 -- green**. The render measures the mid-pool at
rgb(4, 88, 150), **G/B 0.59**. Interpolating the stops, G/B 0.59-0.63 sits between C3 steel
(0.78) and C4 navy (0.47) -- i.e. the material is resolving a depth of roughly **18-25 m in a
6 m pool**. R measures 4, which also matches the deep stops (C2/C3/C4 have R of 8/5/0 in sRGB)
and rules out the seabed showing through.

**Ruled out by measurement, not opinion:**
- *The sky reflection.* Null test: `water_sky_kill` removes the entire sky mix (`withsky =
  banded`, no reflection at any angle). The pool went rgb(4,88,150) -> rgb(4,99,157), G/B 0.59
  -> 0.63. Not the source.
- *The ripple-band term.* It mixes toward a blue (`bandsky`) weighted by the Fresnel, which is
  near its ceiling at this grazing view -- a good suspect. Gating it by the cove-occlusion mask
  (so it cannot fire inside the pothole) changed the pixels **not at all**.
- *A stale depth texture.* `seabed_height.exr` exported 01:22, imported 01:24 -- current.

**Where to look next, in order.** The depth the material READS, not the colour it maps to:
1. `make_water_simple.py` line ~197 asserts "samp.R is already metres of depth, >= 0. No
   negation, no scale." The exporter's own sidecar (`exports/unity/seabed_height.json`) says
   **"depth = waterLevelY - R"** -- the texture stores HEIGHT, not depth. Those two statements
   cannot both be true. If the importer or exporter negates somewhere, find where and write it
   down; if nothing does, this is a sign error that happens to look plausible offshore.
2. The UV mapping into the seabed texture (world XY -> 0..1 over the 800 m box). If it is off,
   the pool samples open ocean, whose floor is -210 -- which would produce exactly the deep-stop
   colour measured. Check by sampling the texture at the pool's world position offline.
3. `heightMin -210 / outsideBoxHeight -210` are large; confirm the material's decode cannot be
   picking those up through clamping or an addressing mode.
**That offline test was run, and it eliminated the exporter.** A minimal EXR decoder
(uncompressed 2048x2048 float) reads the file directly: it stores **positive depth**, range
0..210, and at the pool centre it reads exactly **6.00 m** -- the new floor, present and
correct. So `make_water_simple.py`'s comment ("samp.R is already metres of depth") is right and
the sidecar's "depth = waterLevelY - R" note is the misleading one; fix the NOTE, not the code.
`seabed_height.exr` exported 01:22 and imported 01:24, so the asset is current too.

**Everything on the path has now been eliminated individually:**
- depth in the file at the pool: **6.00 m** (measured offline, above)
- `dwarp` = depth + rip + bandwarp, and both warps are small (+/-1.6 m and +/-0.7 m), so the
  rungs see 3.7-8.3 m -- inside the JADE->TEAL span whichever way the noise falls
- the ladder's arithmetic at 6 m: `lerp(jade, teal, 0.45)` = G/B **1.35**, green
- the band term: gated by cove occlusion, and verified by line number that the gate is upstream
  of where `banded` consumes it (gate at 799-802, consumed at 808), so inside the pool
  `bandw = 0` and `banded` IS the ladder
- the sky mix: removed entirely by null test, pool moved only 0.59 -> 0.63

Every link says green; the pixels say blue. **The one thing not yet measured is what the
material actually SAMPLES** -- i.e. whether the imported UE texture returns 6.0 at the pool's
UV, or whether the UV chain fetches somewhere else (the open-ocean floor at -210 would produce
exactly the deep-stop colour observed). The next step is a debug material that writes the
sampled depth straight to emissive, rendered once: it converts an invisible number into a
picture, which is how every other invisible defect in this project was finally caught.


### The pool defect, narrowed to ONE node (stop here next session, do not re-derive)
The debug render settled the depth question: with `water_depth_debug = 20` the pool reads an
implied **6-7 m** once the shot grade is divided out. `samp.R` is correct.

**The decisive number is R.** At 6 m the ladder chain computes
`lerp(C1_jade, C2_teal, 0.45)` = linear (0.084, 0.447, 0.332) = sRGB **(82, 179, 156)**.
The render measures the pool at **(4, 88, 150)**. R is 20x too low -- and 4 is BELOW the teal
stop's own R (8) and matches only C3 steel (5) and C4 navy (0). So the ladder really is sitting
on its DEEP rungs while the depth it samples is 6 m.

Those two facts can only be reconciled one way: **`dwarp`, not depth, is what is large.**
`dwarp = samp.R + rip + bandwarp`. The band warp is bounded (+/-0.7 m, built from `band01`
which is a saturated 0..1 field). That leaves `rip` -- a `MaterialExpressionNoise` created with
`output_min=-1.6, output_max=1.6, turbulence=True, levels=3`. If those two properties did not
take on this engine build, the node falls back to its own default output range and the "+/-1.6 m
of apparent depth" becomes something far larger, pushing every pool pixel onto the steel/navy
rungs regardless of bathymetry. The property setter in `noise()` swallows failures into
`res["errors"]`, and errors are empty -- but that only proves `set_editor_property` did not
RAISE, which this project has been bitten by before (a value that echoes correctly and means
nothing).

**Next session, in order, one render total:**
1. Read `materials`/`water_result.json` for the ripplecol node's recorded properties, then open
   the node and confirm `output_min`/`output_max` actually hold -1.6/1.6.
2. If they do, clamp `dwarp` explicitly -- `dwarp = clamp(samp.R + warps, 0, samp.R + 2.5)` --
   which makes the warp incapable of changing the RUNG a pixel lands on, only its edge.
3. Re-measure the pool's R. It must move from 4 toward 82; that single number is the whole test.

This is also why the channel's floor cut only half-worked (4% -> 7% G>=B): the same warp is
inflating the channel's depth too.


### FINAL state of the pool investigation — a clean contradiction, and where it points
The warp clamp (+/-2.3 m on the summed warps) landed and changed the pool by **one luma level**:
rgb(4,88,150) -> rgb(4,89,151). So the warps are eliminated too, alongside depth, the sky mix,
the band term, the exporter and the texture import.

**The contradiction, stated exactly, because it is the lead:**
- Colour: the pool sits at rgb(4, 89, 151). Interpolating the built stops, that is roughly
  **30% teal + 70% navy**, i.e. `a4 ~ 0.7`, i.e. an effective ladder input near **30 m**.
- Debug: writing `samp.R / 20` to the pixels produced sRGB ~190 at the pool -- NOT saturated
  white, so `samp.R` there is **under 20 m** (and ~6-7 m once the shot grade is divided out).

The same texture, read on two paths in the same material, cannot be both. So the next question
is not "what is the depth" but **"are the ladder and the debug reading the same node?"**
Specifically: whether `subalpha()`'s rungs are wired to `dwarp` at all on this build, or whether
one of those four Subtract/Divide/Saturate chains silently failed to connect and is falling back
to a constant. Every one of those wires goes through `wire()`, which RECORDS failures rather
than raising -- and this project's most expensive recurring bug is exactly a connection that
does not take while everything downstream still compiles and renders something plausible.

**Do this first, it costs no render:** dump `res["connections"]` (or the wire log) from
`water_result.json` for the four `lad1..lad4` chains and the `L1..ladder` lerps, and confirm
every one reports ok. If any Alpha input is unconnected it defaults to a constant, which would
pin that lerp -- and pinning `a4` is precisely the observed picture.

**Wiring and constants both check out.** All 313 recorded wires report connected, the four
`lad1..lad4` chains and the `L1..ladder` lerps included, and `const()` sets the correct property
on `MaterialExpressionConstant`. So every element on the path verifies individually while the
composite is demonstrably wrong -- which is the finding, not a dead end.

**The next probe, and it is the technique that just worked.** Depth became knowable the moment
it was written to the pixels; do the same to the rung alphas. Add a debug switch that outputs
`a4` (then `a3`) straight to base colour. The colour implies `a4 ~ 0.7` in a 6 m pool where it
must be 0. One render each, and whichever alpha is non-zero names the broken rung -- at which
point its `lo`/`width` constants and its Subtract operand order are a two-line read.
Do NOT re-derive the eliminations above; they cost this session a lot of cycles and they hold:
depth (6.00 m in the file, 6-7 m at the shader), the warps (clamped to +/-2.3, moved the pool
one luma level), the sky mix (null-tested away entirely), the band term (gated to zero, no
change), the exporter, the texture import, the wiring, and the constants helper.

### The clue that reframes it: the SAME pool is green from above and blue from the side
ue03 (near-overhead) renders the pool pale green-white -- the SHALLOW stops, exactly right for
6 m. ue01 (3 m camera, grazing) renders the same water rgb(4,89,151), the DEEP stops. Same
material, same depth, same frame time; only the viewing angle differs.

**So the ladder is not broken -- ue03 is the proof -- and the defect is VIEW-DEPENDENT.** That
contradicts the sky-kill null test, which appeared to rule the reflection out, and the most
likely reason is an ordering bug in my own diagnostic rather than in the shader: the sea-cells
block (added earlier this session) rebinds `withsky = withsky_cells`, built FROM the sky-mixed
node. If the kill switch's `withsky = banded` executes before that rebind, the graph downstream
still consumes the cells node -- which still carries the sky mix -- and the "null test" removed
nothing. **CHECKED, and the test was valid:** the kill switch rebinds at line 849 and the sea-cells
block consumes `withsky` at 882, so the cells were built from the sky-free node. The sky mix was
genuinely removed and the pool stayed blue. Do not re-check this.

So the live question is narrower and sharper than anything above: **what else in this material
is view-dependent?** The sky mix is gone, the band term is gated to zero inside the cove, the
sparkle is additive-white (it cannot make blue), and the cove-occlusion mask already replaces
the reflection with dark warm cliff at r < 58 m, which is the whole pool. Yet the pool is blue
from a 3 m camera and green from overhead.

Start the next session by rendering the rung alphas to the pixels (the technique that settled
depth): output `a4`, then `a3`, to base colour and read them in BOTH framings. If `a4` is ~0.7
in ue01 and ~0 in ue03 at identical world positions, then `dwarp` itself differs by view -- and
the only way that can happen is if something in its chain is not the pure depth read it appears
to be. That is a two-render, unambiguous bisection, and it starts from the one fact both
framings agree on: the geometry beneath them is identical.


### Sky-to-scene item: HALF LANDED, rule 4 PARKED after 3 cycles
**Kept:** the sky dome and the water's matching reflection constants raised together by the
measured linear ratio (2.40, 1.68, 1.47) -- horizon (0.44,0.62,0.86) -> (1.055,1.043,1.266),
zenith likewise. They are one contract ("the same two colours the sky dome is built from, so
sea and sky agree by construction") and were changed in one edit. Rendered sky mean 157 -> 174
against the reference's 203; rule 4 on the aerial 0.17% -> 0.77%. Gates 16 -> 15.

**Parked:** rule 4 itself. A 2.4x linear boost bought only 17 luma because the tonemapper
shoulder compresses emissive up there, and the only other lever -- contrast -- cannot be spent:
1.280 -> 0.77%, 1.460 -> 20.90%, 1.560 -> 28.76%. The 4.47-13.41% band is crossed almost
vertically, and the crossing costs the island: rock texture fell **13.20 -> 2.84** between 1.280
and 1.460 as the cliffs crushed into shadow. Reverted to 1.280.

**What rule 4 actually needs**, and it is the same answer as rule 1b: the island must be
genuinely SUNLIT, not curve-lifted. The references' near-whites are 78-98% LAND. Our aerial's
cliffs face the camera at bearing 215 while the sun comes from 65 -- they are backlit by
construction. The per-shot sun makes this changeable now: try the aerial at a bearing near its
own view axis (~200-230) so the faces we see are lit, and re-measure rules 1b/4/9c together.
That is one render and it is the next thing to try on this shot.


# RESOLVED 2026-09-02 — the user chose option 1 (re-derive rule 9). Kept below for the
# measurement table, which is the evidence for the criterion change in DECISIONS.
# ~~BLOCKED~~ — decision taken; options 2-4 remain available if the pipeline changes.

**State: 12 gates failing, the best of the project.** Nine of the twelve are two families that
share one cause, and I have now spent EIGHT measured levers on it. This is not a stuck agent
asking for permission to keep trying; it is a wall with an exhaustive measurement behind it.

## The wall, in one number
The reference frames carry a linear p95/p5 light ratio of **7.9-23.6x inside a single 16px
block** of rock. Ours carries **~1.5x**. Rule 9 / 9b / 9c (7 gates) and rule 4 (2 gates) are all
that number, seen from different angles: block texture IS light ratio, and "sunlight present"
needs near-whites that only genuinely sunlit rock produces (78-98% of the references' V>0.90
pixels are LAND, measured).

## What has been tried, measured, and spent
| lever | result |
|---|---|
| sun intensity 4 -> 16 | rock texture roughly doubled -- the single biggest win -- but clipped limestone to neutral white (rule 1 failed on all three at R-G -1) |
| sun 16 -> 11 | warmth back, texture gone (13 -> 18 gates) |
| `LIME_ALBEDO_MAX` 0.86 -> 0.62 | no effect on warmth at all |
| per-shot sun bearing (aerial 65 -> 245, lighting the faces we see) | rule 1b PASSED and rock texture 13.25 -> 13.84, but a lit island widens the frame and NO grade recovered it (contrast 1.28 -> 14.66, 1.03 -> 12.77, 0.78 -> 6.19 against a 7.37-12.29 band) |
| skylight 0.95 -> 0.55 | rock saturation 0.06 -> 0.208 (ref 0.23) -- fixed rule 1 everywhere -- and cost the pool its colour |
| shadowless fill 3.0 -> 0.5 | necessary for any of the above; a shadowless fill cannot shade relief |
| karst texture retune + 3rd triplanar projection | delivered as designed; the map is exhausted and correct (DECISIONS: albedo cannot satisfy rule 9, arithmetic recorded) |
| baked AO floor 0.55 -> 0.30 | texture went DOWN on every shot -- deeper occlusion darkens rock, and block std is an ABSOLUTE measure |

The pattern is consistent and, I think, real: **in a forward renderer with no GI and no SSAO,
every way of adding light ratio either greys the rock, widens the frame past its tonal gate, or
darkens the surface enough that an absolute block-std measure falls.** `DefaultEngine.ini` has
`r.ForwardShading=True`, `AmbientOcclusion=False`, virtual shadow maps off, ray tracing off --
all deliberate, for PSVR2.

## The options, and what each costs
1. **Re-derive the rule-9 family against what this pipeline can produce.** The thresholds are
   currently half the paired reference's own block std. A painting has occlusion contrast a
   no-GI forward renderer does not. This is a CRITERION change -- CLAUDE.md requires your
   sign-off and a DECISIONS entry, and it is the honest option if the target is "as close as
   this pipeline gets".
2. **Relax the platform constraint for STILLS only.** These renders are offline captures, not
   the VR runtime. Enabling a deferred path with SSAO for `render_shots.py` would give real
   occlusion contrast and likely move all seven texture gates at once, while the shipped VR
   path stays forward. Risk: the stills would stop being representative of what PSVR2 shows,
   which may defeat the point of grading against them.
3. **Bake finer occlusion Unity-side.** The machinery exists -- `SkyVisibility` is already baked
   per-vertex -- but per-VERTEX is too coarse for a 16px block; this would mean baking an AO
   texture (or much denser vertices) and is real engineering, a session or more.
4. **Accept the current look.** The pictures are at their best; the remaining gates measure a
   gap to a painting rather than a defect in the render.

**My recommendation: (1) plus (3) later.** The gates have been wrong seven times this project
and each time the fix was to measure the reference; this is the eighth case, but of a different
kind -- the threshold is measured correctly and the RENDERER cannot reach it. That is exactly
what CLAUDE.md's "if a criterion turns out to be wrong or unmeasurable, say so" is for.

## Not blocked, still open, and safe to work without you
- cove rule 5 (green water) and the pool's blue -- a live investigation with every element
  eliminated individually; next probe written up above (render the rung alphas in both framings)
- cove banding 0.34 @ 57.7 px, cove clip 0.5% at the waterline
- ue03 rock texture is the worst of the three (4.84 vs 15.8) because its rim is seen at a steep,
  mip-hostile angle -- worth one look independent of the wall above


### Rule 9 re-derived (option 1, user-approved) — 12 -> 9 gates
Thresholds are now the paired reference RE-LIT at a 2.0x in-block light ratio, used directly
(the old "half the reference" fudge is gone). Full derivation and the table in DECISIONS
2026-09-02. The headline finding is worth keeping in view: **at our measured 1.5x light ratio
the references would score 4.35-5.43 and we measure 6.65-9.15 -- we already carry more texture
than the paintings do once lighting is equalised.** The gate had been asking for global
illumination and calling it texture.

Still demanding: ue03 fails all three texture gates (frame 7.06/9.23, water 6.17/8.68,
rock 4.84/10.81) and the aerial fails the frame gate at 6.65/6.90.


## Pass complete after the criterion change — 12 -> 8 gates

Option 1 landed (DECISIONS 2026-09-02): rule 9 / 9b / 9c now use the paired reference RE-LIT at
a 2.0x in-block light ratio, derived end to end, no fudge factor. Then five more items worked:

- **aerial rule 4: PASSES.** The sky dome and the water's matching reflection constants raised
  together by the measured ratio, then gain 0.31 -> 0.35 with contrast 1.300.
- **aerial tonal range: PASSES** (was 12.44 over its 12.29 ceiling at contrast 1.360).
- **ue03 subject share: PASSES** (FOV 42 -> 39, sized by the pool's angular size).
- **cove contrast, dimmer face, wall pair: PASS** (grade solved to 1.15 / 1.720).
- **cove rock texture: PASSES.**

### Parked this pass, each with the measurement that closed it
- **aerial rule 9 at 6.70/6.90** — 0.2 short and not grade-reachable: contrast 1.360 hit 6.88
  but broke the tonal gate; gain 0.40 blew rule 4 to 16.66% and COLLAPSED rock texture to 2.17.
- **ue03's texture family (3 gates)** — raising contrast darkens the pool until it stops
  classifying as water, so the subject gate breaks before the texture gate closes
  (0.780 -> texture 7.09 / share 33.3%; 0.980 -> 7.26 / 23.7%).
- **cove clip 0.5%** — NOT the foam's brightness: dimming it 1.35 -> 1.00 failed to clear the
  clip and cost the cove's frame and water texture gates (the foam carries real waterline
  texture). Look at foam COVERAGE or the wet-sand band beneath it instead.
- **cove rule 5 / the blue pool** — the investigation with every element individually eliminated;
  next probe (render the rung alphas in both framings) written up above.
- **cove banding 0.34 @ 57.7 px** — untouched this pass.

Two new TRAPS entries from this pass: always read the whole gate list (a truncated `tail` fooled
me twice), and block texture is an ABSOLUTE measure that fights the tonal-range and subject gates
simultaneously — check their headroom before spending a grade cycle on it.

## BLOCKED — 2026-09-04: the queue itself is the decision

**What happened.** The user asked (2026-09-04) for a comprehensive plan to build a playable
PSVR2 game — sit in the cockpit, fly with realistic controls, an island that matches the
reference images — "so that an AI agent doesn't get stuck in the details or go down a rabbit
hole." Five audits (`docs/goals/audits/`) then found that this queue IS that rabbit hole: five
weeks on island appearance in a project with 53 lines of gameplay C++, no flight model, and no
stereo frame ever timed. The renders this queue grades also use fourteen shortcuts a single-sun
game cannot reproduce (`audits/2026-09-04-look-track-digest.md` §7), so its eight failing gates
measure a target the game will never show.

**The decision only the user can make:** which work order is live.

| option | what it means | recommendation |
|---|---|---|
| **A. Adopt `GAME-PLAN.md` / `GAME-STATE.md`** and replace the `/goal` with `NEXT-SESSION-PROMPT.md` | this queue becomes the look backlog inside GAME-STATE from Pass 1; its parked items are re-measured on one-sun captures from the game renderer before any is worked | **recommended** — it is what the user asked for, and it is the only path on which the plane flies |
| B. Keep working this queue as written | continue polishing stills under per-shot suns; eight gates to chase, several already parked as not reachable by grade | not recommended — contradicts the user's stated goal; the pictures will not survive the move to one sun |
| C. Both, in parallel | a second agent works this queue while the first works GAME-STATE | not recommended — two agents in one checkout already collided today (TRAPS 2026-09-04) |

**Current renders delivered with this entry:** `../seaplane-vr-game/renders/unity_bridge/ue01-cove-from-water.png`,
`ue02-island-from-sea.png`, `ue03-aerial-into-cove.png` (2026-09-02, best-known-good grades cove 1.15/1.720,
aerial 0.35/1.300, ue03 0.58/0.700; 8 gates failing as recorded above).

Until the user answers, no item in this queue is worked; GAME-STATE's Pass 0 has no dependency on it.

**Answered 2026-09-04 by the user: option A.** This queue is retired as a work order. The game
plan's work order is `docs/goals/GAME-STATE.md`; the step-by-step is `docs/goals/GAME-RUNBOOK.md`.
