# Blocker-fix plan — 2026-09-01

**Status: FINAL (2026-09-01), amended by adversarial review and then executed the same day.**
The review (4-agent workflow: plan critic, banding auditor, karst designer, channel author)
made three catches that changed the plan before it could fail:
1. **F3's emissive would have been silently severed** — `add_bounce_and_canopy.py` connects
   MP_EMISSIVE_COLOR after `make_materials.py` and replaces it. The bounce now lives there, in
   `add_limestone_emissive()`, summed with the pre-existing skyVis fill. One property, one owner.
2. **F3's radial gate was weakest at the wall base** (0.27 at r=62); constants re-derived
   (full to 90 m, zero at 170 m) with the wall-base value echoed into the result JSON.
3. **F4's suspicion was confirmed before any art was touched** — the banding peak was the
   period cap itself (a tonal step's spectrum), fixed with a local-maximum requirement and
   reference-recalibrated threshold (0.30).
Execution log and outcomes: DECISIONS 2026-09-01 and breadth-first-state. Residuals and the
next queue live in the state file; F6 is deferred on a missing export (offset span), F8 is the
active item.

**Who executes this: any AI agent.** Read `CLAUDE.md` → `docs/TRAPS.md` →
`docs/goals/breadth-first-plan.md` → `docs/goals/breadth-first-state.md` → this file, then work
the fix queue in order. The breadth-first loop rules still govern every cycle: one change per
render cycle, 3-cycle cap per fix then park-and-log, revert if clearly worse, verify by pixels
never by readback, update the state file after every fix touched.

**The gauge** is the named-gate list from
`python tools\shot_stats.py --dir ..\seaplane-vr-game\renders\unity_bridge` — count failing
gates and read their names. Session history: 16 → 9-10 failing. The similarity score
(`tools/compare_to_ideal.py`) is the secondary gauge for bracket decisions.

**Pipeline mechanics** are in breadth-first-plan.md §"How to run the pipeline". Two hard
warnings that have each already cost a cycle: never run `make_materials.py` without the
downstream assignment scripts (TRAPS — the sea silently reverts to a stale material), and the
sun's config bearing is the bearing light comes FROM, no inversion (TRAPS).

---

## 1. Ground truth (measured 2026-09-01, do not re-derive)

Failing gates at time of writing:

| shot | gate | measured | band | root cause (§2) |
|---|---|---|---|---|
| cove | rule 9 texture | 3.25 | ≥ 4 | RC-3, RC-4 |
| cove | wall_shade brightness | 55.7 | 88–147 (ideal-02: 117.4) | RC-2 |
| cove | rock sunlit tail p90 | 80.3 | ≥ 120 (ideal-02: 182.9) | RC-1, RC-2 |
| cove | banding wall_shade | 0.365 @ 57.5 px | < 0.22 | RC-5 (suspect) |
| cove | banding wall_lit | 0.330 @ 57.7 px | < 0.22 | RC-5 (suspect) |
| aerial | rule 4 sunlight share | 0.02% | 1–9% | RC-1 |
| aerial | rule 3 shade saturation | 0.064 | ≥ 0.08 | RC-1, RC-6 |
| aerial | rule 1 lit rock warmth | R−G 0.0 | ≥ 1.0 | RC-1, RC-6 |
| aerial | rule 9 texture | 1.67 | ≥ 4 | RC-4 (water is 54% of frame at te 2.1) |
| aerial | rule 5 green water | ~0.24% | ≥ 0.36% | RC-1 (marginal; passed at the old sun) |

Key context numbers:
- Reference per-region texture energy (`tools/texture_energy.py`): rock/sand 21.6–31.5,
  water 14.1–17.4, veg 27.1–29.5. Ours: cove rock 1.7 (52% of frame), aerial water 2.1
  (54% of frame). **The cove's rule-9 deficit is rock; the aerial's is water.**
- ideal-02 measured through our own sample boxes: wall_lit 75.8 (ours 72.8 — PASSING),
  wall_shade 117.4 warm rgb(130,116,95).
- Current sun: bearing 200 / elevation 76 / intensity 4.0 — the only global sun that lights
  both the cove wall and the cove pool (rim subtends 74° from the near pool where the camera
  stands).
- Best cove so far: turquoise ladder pool, ~10 stratified courses on the wall, green-water
  gate passing at 2.83–4.36%.

## 2. Root causes

**RC-1 — One sun cannot serve two paintings.** The references are mutually inconsistent by
documented measurement (DECISIONS 2026-08-31), and their suns differ too. The cove demands
bearing 200 / elev 76 (rim geometry). The aerial's best-ever results (80.3% similarity,
glitter corridor, warm lit cliffs, rule 4 in band) were measured at bearing 65 / elev ~46–56;
under the cove's sun the aerial camera (at bearing 215, looking toward 35) has the sun BEHIND
it — no specular path, flat frontal light, four gates regressed.

**RC-2 — The cove wall is ambient-dominated and the missing light is BOUNCE.** Measured: sun
intensity +70% moved the wall +11% — direct sun barely reaches it (a 76° sun strikes a
near-vertical, 7°-overhanging wall at cos ≤ 0.24). A real cove of turquoise water + white sand
throws enormous bounce up the wall; this forward renderer has zero GI, so that light simply
does not exist here. The reference painter painted it (wall_shade 117.4 and WARM). The
shadowless practical light was tried at two intensities and destroyed exactly what the wall is
graded on (texture 3.95 → 0.70, lit R−G → −12) because it was flat and cool — see state file.

**RC-3 — Frontal light kills relief texture in the cove.** The cove sun (bearing 200) sits
directly behind the cove camera: photographer's flash-on-axis. Mesh bedding relief (prominence
to 2.3 m) casts no visible shading in that geometry. Side-light is what makes relief read.

**RC-4 — The texture maps do not survive their viewing distance, and the sea has no
large-scale structure.** Karst grain (2.5 px, sd 0.055) mips away at 74 m; nodule energy is
concentrated at low frequencies that clip into blotches (clamp now 1.34). The aerial sea is a
smooth Fresnel gradient: no palette cells, no glitter (RC-1), against a reference water region
that carries te 17.4.

**RC-5 — The banding gate is suspected of measuring its own bin cap.** Peak period has sat at
54–58.6 px through: two different sample boxes, three sun positions, 13 m and 2.9 m beds, two
ring spacings, and an added 23 m karst scale. The metric caps its search at 60 px and
quadratic-detrends; a residual long-wave component would land in the lowest allowed bin every
time, i.e. always "just under 60 px". Three instrument faults were already found and fixed this
session (DECISIONS). **Audit before art.**

**RC-6 — Bluish fog desaturates and cools distant rock.** Fog inscattering (176,196,218) mixed
over distant cliffs pulls shade saturation under 0.08 and lit R−G toward 0. Partially treated
once before (TRAPS: blue cliffs were the fog, proven by null test). May resolve by itself under
RC-1's fix (warm side light); re-measure before touching.

## 3. Rejected options — do not re-litigate

**Widening the cove so a lower sun lights the wall — REJECTED by arithmetic.** With the camera
at −0.55·p (pool radius p) and the blocking rim behind it at R = p + 8.4, the sun-side rim is
d = 0.45p + 8.4 away. Lit foreground water requires 112/tan(elev) ≤ d:

| elevation | required p | enclosure 112/p | wall incidence cos(elev) |
|---|---|---|---|
| 66° | ≥ 92 m | 1.22 — fails the 1.6 validation gate | 0.41 |
| 70° | ≥ 72 m | 1.56 — fails | 0.34 |
| 72° | ≥ 62 m | 1.80 — passes | 0.31 vs current 0.24 |

The only geometry-legal widening buys cos 0.24 → 0.31 on a wall that is ambient-dominated
(+70% sun → +11% wall), i.e. roughly +4% wall luma, for a landform rebuild that also departs
from the aerial reference's own pothole. Criterion #1 stands untouched.

**Global sun compromise — REJECTED by measurement.** Sun 6.8 + contrast could not hold the
aerial (p50 129 vs 75.7; the sun lifts the sea, 60% of that frame, more than the rock).

**Shadowless practical fill — REJECTED by measurement** (see RC-2 and the state file's parked
table: 90000 → white card; 14000 → texture 0.70, R−G −12).

## 4. The fixes, in execution order

### F1 — Per-shot sun (dissolves RC-1) — HIGHEST LEVERAGE
Each rendered shot pairs one reference painting; give each its own sun.
- `look_tunables.json`: add
  `"per_shot_sun": {"ue01-cove-from-water": {"bearing": 200, "elevation": 76},
  "ue02-island-from-sea": {"bearing": 65, "elevation": 56}}`. The level default stays the cove
  sun.
- `render_shots.py`: before each shot — rotate the `Sun` actor with THE SAME formula as
  `build_level.py` (`yaw = bearing + 90`, `pitch = -elev`; copy the comment, this formula has
  a paid-for history), rotate `BounceFill` by whatever law `build_level.py` uses for it (read
  it first; factor shared maths into a `sun_math.py` both import rather than duplicating —
  canopy.md already went stale from a duplicated sun constant), then
  `SkyLightComponent.recapture_sky()` and allow frames to settle before capture.
- Sun-dependent AUTHORED terms currently bake a sun vector at material-build time (water
  glitter corridor in `make_water_simple.py`; sky-dome glow in `make_sky.py`). Point each at
  the sun of the shot it exists for: glitter corridor and dome glow bake the AERIAL's
  per-shot sun (the cove sees neither — both sit behind its camera). Record which sun each
  term baked in its result JSON. (Durable fix — a MaterialParameterCollection all sun terms
  read, written per shot — lands with F8 when a third shot arrives.)
- **Gate (same change):** each shot's result JSON records applied sun rotation + readback; the
  run FAILS LOUDLY if the two shots' recorded rotations are identical while `per_shot_sun`
  differs. Verify by pixels: aerial glitter visible in a crop; cove wall unchanged vs its
  previous render.
- **Risk:** skylight recapture may not settle between shots inside one editor launch.
  Detection: the cove render from this run differs from the cove-only baseline. Fallback:
  two-pass render (a small `set_sun.py` + one `render_shots.py` launch per shot with a shot
  filter). Budget 2 cycles.
- Expected: aerial rules 1/3/4/5 recover toward their old-sun values. DECISIONS entry
  (formalises the documented two-reference inconsistency; supersedes single-sun assumptions).

### F2 — Cove sun bearing cross-light bracket (RC-3)
With F1 in place the cove's bearing is free (at 76° elevation the wall's direct light is
azimuth-insensitive, cos 76 ≈ 0.24 regardless; the horizontal component only sets WHERE relief
shadows fall). One bracket render: cove bearing 200 (current) vs ~135 (cross-light). Judge by
cove rule 9, banding, and the picture. 1 cycle; keep the better.

### F3 — Pool-bounce term on the cove limestone (RC-2)
In `make_materials.py` `build_limestone`, wire `MP_EMISSIVE_COLOR` =
`albedo × BOUNCE_TINT × k × height_falloff × radial_gate × facing`:
- `radial_gate`: same construction as the water's cove-occlusion mask — world-XY radius in m,
  `saturate((70 − r) / 30)` → full inside the pothole, zero at the outer cliffs (r ≥ 200), so
  the aerial is untouched by construction.
- `height_falloff`: `lerp(1.0, 0.35, saturate(z_m / 60))` — strongest near the water.
- `facing`: `0.5 + 0.5 · dot(normal_xy, −radial_dir)` — pool-facing strongest, flanks still
  lit (bounce is diffuse).
- `BOUNCE_TINT` warm (≈ 1.00, 0.92, 0.78 linear), `k` = ONE tunable
  (`cove_bounce_strength` in `look_tunables.json`), initial ≈ 0.12, bracketed to put
  wall_shade near 110.
- **Why this cannot repeat the practical's failure:** the term MULTIPLIES the albedo, so
  bedding and karst contrast scale UP with the boost instead of washing out, and the tint
  keeps R−G positive. Same authored-fake family the project already accepts (analytic Fresnel,
  contact pads, reflection occlusion); the REVIEW's emissive caution (ignores the sun) is
  acceptable because the pool that sources the bounce is lit in every daytime frame — say so
  in DECISIONS.
- **Gates:** wall_shade into 88–147; rock p90 ≥ 120; cove rule 9 must NOT drop below its
  pre-F3 value; lit R−G stays ≥ 1; `cove_bounce` echoed in the look JSON. Revert rule: texture
  energy falls or shade goes grey → halve k once, then park. Budget 2 cycles.

### F4 — Banding: audit the instrument, then fix what is real (RC-5)
An audit agent is delivering: spectra of the current wall boxes and the references' through the
same code, peak-bin-vs-cap analysis, detrend-order sensitivity, synthetic-input tests, and a
verdict. If the instrument is at fault: apply its proposed patch to `banding_score`,
recalibrate thresholds by running the three reference frames through the fixed code (threshold
change = DECISIONS entry), re-measure — art changes only if still failing. If the content is at
fault: bundle-rhythm variance in `BeddingTable` and irregular pad shapes are the levers.
Budget 2 cycles.

### F5 — Karst texture spectrum + manifest assert (RC-4, cove half)
A design agent is delivering re-derived `KARST_*` constants for `gen_textures.py` (energy moved
into scales that survive the mip chain at 74 m; grain that does not vanish; nodules that do not
clip), verified offline against the measured mip-level block-std pipeline before any editor
time. Apply constants → regenerate (offline, deterministic) → reimport → rebuild materials
(FULL tail order!) → render. **Gate (same change):** `make_materials.py` reads
`exports/textures/generated_textures.json` and asserts the sd/mean it calibrates against —
the manifest-assert TRAPS has demanded twice. Budget 2 cycles.

### F6 — Bed-lip relief normals from LUT.B (RC-3/RC-4)
`bedding_lut.exr`'s B channel carries actual relief in metres, baked expressly so "the shader
can finite-difference it for a surface slope and light the bed lips crisply" — and no material
reads it (this session's audit). In `build_limestone`: sample the LUT at u ± 1 texel, convert
the B-difference to a slope via the offset span, perturb the normal's vertical component.
Run AFTER F2 (light direction first, then assess what relief shading is still missing).
1–2 cycles. Gate: cove rule 9 and the picture.

### F7 — Aerial sea texture: palette cells (RC-4, aerial half)
After F1 restores glitter, add two incommensurate large-scale octaves (≈ 19 m and 47 m) of
colour/roughness modulation to the open-sea colour in `make_water_simple.py` — the reference's
sea carries cells and streaks at exactly this scale (te 17.4). **Gate (same change):** extend
`look_bible_stats` with per-region texture energy (reuse `tools/texture_energy.py`'s
classifier): aerial water ≥ 8 (half of ideal-01's region), cove rock ≥ 10 (half of
ideal-02's). These NEW gates will fail before F5–F7 land — expected; they name the deficit
precisely and the failing count will step up when they are added. Track both counts in the
log line. Budget 2 cycles.

### F8 — Third framing + the channel (REVIEW gap 1)
A spec agent is authoring `docs/look/channel.md` (slot waterway, arch, arch shadow, surf inlet
— pixel-sampled in the house format). Implementation: add shot `ue03-aerial-into-cove` pairing
ideal-04 (high, looking ~35° down into the pothole with the channel top-left, per-shot sun of
its own), wire ideal-04 thresholds into the gates for it, then work the channel spec's items.
This is where the MaterialParameterCollection consolidation of sun-dependent terms lands.
Budget: framing 2 cycles; channel items are ordinary sweep work after that.

### F9 — Fog warmth (RC-6) — only if still failing after F1
Re-measure rules 1/3 on the aerial under its restored sun first. If still failing: one bracket
on fog inscattering toward neutral-warm (176,196,218 → ~188,196,210) and density 0.0055 →
0.0045. The fog≈sky rule holds — the sky's own horizon is creamier than the current constant.
1 cycle, park if stubborn.

## 5. After the blockers — continue the goal
Resume the look-bible build plan (state file holds the Sweep A remainder). Priorities after
F1–F9: ideal-04's objects on the new ue03 (jetty top-down palette per REVIEW gap 2, seaplane
aerial read per gap 3), foam lace arbitration (REVIEW contradiction 3), then the Sweep B/C
geometry items (TreeProto lobed crowns, undercut notches). The 85% similarity /goal stands;
gates-failing is the working gauge and `compare_to_ideal.py` arbitrates brackets.

## 6. Bookkeeping (do not skip)
- DECISIONS entries: per-shot sun (F1); painted bounce (F3); any threshold recalibration (F4,
  F7). Criteria changes go in their own commits when commits resume — nothing is committed on
  this branch yet and the user has not asked for commits.
- TRAPS: add entries as fixes land (per-shot-sun echo gate; whatever F4's audit finds).
- `breadth-first-state.md`: dated log line per fix, best-known-good block updated on every
  improvement.
- Ticks: [x] F1 [x] F2(answered: no) [x] F3(parked k=0.3) [x] F4 [x] F5 [deferred] F6 [x] F7(parked at cap) [ ] F8 [x] F9(closed: unnecessary).
