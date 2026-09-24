# Look-spec implementation audit

**Audited** 2026-09-01 · **Target** `C:\Users\User\Desktop\seaplane-vr-game\scripts\unity_bridge`
**Question** is this safe to spend a 25-minute build+render cycle on?

**Verdict: YES. Render it.** No parse failures, no clobbered regions, no missing texture, no
constraint violation. Three fixes applied, all behaviour-neutral. Four things to look at in the
frames, listed at the bottom — none of them is a reason to hold the cycle, and two of them can
only be settled *by* the cycle.

---

## 1. Parse and syntax

`ast.parse` on all nine scripts, `json.load` on the tunables. All clean.

| file | lines | |
|---|---|---|
| gen_textures.py | 1120 | ok |
| import_textures.py | 307 | ok |
| make_materials.py | 1934 | ok |
| make_water_simple.py | 1283 | ok |
| build_level.py | 883 | ok |
| render_shots.py | 740 | ok |
| add_bounce_and_canopy.py | 951 | ok |
| place_foliage.py | 800 | ok |
| place_camp.py | 487 | ok |
| look_tunables.json | — | valid JSON, 14 tunables + `_notes` |

No merge-conflict markers anywhere. No duplicate top-level definitions. A scope-aware
unresolved-name pass over all nine files returns **zero** — which is the strongest single piece
of evidence that no agent deleted a helper another agent still calls.

---

## 2. gen_textures.py — run for real

Ran it three times end to end. No crash, exit 0, `errors: []`. **No fix was needed.**

```
name                     size        bits  chan   mean    sd      tile_m  seam_max   seam_ratio
T_Limestone_Karst_D      2048x2048   16    1      0.4998  0.0907  8.0     0.41785    1.14/1.15
T_Limestone_Karst_N      2048x2048   16    3      0.6318  0.1021  8.0     0.74836    1.17/1.19
T_Water_Ripple_N         1024x1024   16    3      0.6660  0.0163  6.0     0.00604    0.43/0.82
T_Cloud_Mask             2048x1024   8     3      0.0551  0.1253  -       0.46667    1.42
T_Sand_Grain_D           1024x1024   8     3      0.8405  0.0958  4.0     0.46667    1.03/1.14

max wrap discontinuity (0..1 units): 0.748363
worst seam ratio: 1.417 (T_Cloud_Mask.seam_x_ratio)     gate: < 2.5  PASS
```

**Wrap-seam discontinuity: 0.748 in normalised 0..1 units, worst ratio 1.417 on
`T_Cloud_Mask`'s azimuth seam.** Read the ratio, not the raw max. The raw 0.748 belongs to
`T_Limestone_Karst_N`, and it is large only because that field's *interior* gradients are large
too — its ratio against the 99.9th-percentile interior neighbour difference is 1.19, so the
seam is an ordinary pixel pair. Every texture sits between 0.43 and 1.42 against a gate of 2.5.
Nothing escaped the torus.

`T_Cloud_Mask` at 1.42 is the loosest and is expected: it is the only 8-bit field with hard
cumulus edges, so quantisation puts a real step on the seam. At 1.42 it is still well inside
the gate.

**Determinism confirmed** — three runs, byte-identical statistics. `MASTER_SEED = 20260901` is
a literal, and every field draws from `rng_for(name)`. Wall time **17 s**, negligible against
the 25-minute budget.

All five PNGs plus `generated_textures.json` are on disk in `exports/textures/`.

---

## 3. Cross-file conflicts

### The regions specifically asked about — all intact

**`place_foliage.py` coastrocks material block: SURVIVED, complete.** The `M_Coast_Rock` graph
runs unbroken from the `ROCK_*` constants through the tone / pale / algae / wet stain stack to
`MP_BASE_COLOR`, `MP_ROUGHNESS` and `MP_SPECULAR`, then recompiles and saves. The
`M_Veg_ContactShadow` pad material was inserted immediately after it by a different agent — the
likeliest clobber site in the whole fan-out — and both blocks are whole. `padm` is defined
before its use, `rockm` before its, and the `_rockfail` gate still closes over the rock graph.

**Canopy calls: both survived.** `build("canopy", PROTO_PINE, …, label="pine")` and
`build("canopy", PROTO_PALM, …, label="palm")`, sharing one `plateau_edges` table built from
the whole canopy.

**Ledgeplants calls: all three survived.** `ledgepine` (saplings, radius ≥ 1.8), `ledgemat`
(mats), and `ledgepads` (contact shadows on every ledge row). Plus `coastrocks`.

### Deleted-dependency check — nothing was removed

**Water chain — all four features present *and* reaching the output.** Traced node to node:

```
banded → withsky      (LinearInterpolate, alpha = clamped Fresnel)   analytic sky reflection
       → withplume
       → withcaustic  (Add, caustic noise → threshold → saturate)    caustic band
       → withglint
       → withfoam     (Add, foam colour × foam mask)                 foam / surf
       → MP_BASE_COLOR
```

The mooring wake is not orphaned either: `wsum → foamw → saturate → foam`, so the wake feeds
the same foam term that reaches base colour. Nothing survives as dead nodes.

**Limestone — both required features present and connected.** The bedding LUT is sampled and
drives the per-bed tone, which drives base colour. The sky-visibility AO reaches
`MP_AMBIENT_OCCLUSION`.

### Real drift found between agents

| # | what | severity | disposition |
|---|---|---|---|
| 1 | `make_materials.py` justified `LIME_BONE` against "contrast 1.38, saturation 1.2 in look_tunables.json". The tunables agent moved those to 1.10 / 1.05. | comment-only | **fixed** (comment) |
| 2 | `place_foliage.py` claimed `ROCK_GREY`/`ROCK_CREAM` *are* `LIME_GREY`/`LIME_CREAM`. `LIME_GREY` no longer exists; `LIME_CREAM` is 0.571 against `ROCK_CREAM`'s 0.820. | comment false, value questionable | **comment fixed**, value flagged below |
| 3 | `build_level.py` exposure lock: min hardcoded `1.0`, max `exposure_lock`. | latent trap | **fixed** |
| 4 | `sky_visibility_ao()` is now dead code — every material inlines its own AO. | cosmetic | reported |
| 5 | `build_level.py` defaults are saturation 1.10 / contrast 1.05; the JSON holds 1.05 / 1.10 — transposed. | inert (file wins, override recorded) | reported |
| 6 | `rebuild_and_render.ps1` says generation "is skipped when the manifest is already current". It is not; `gen_textures.main()` has no skip. | cosmetic (17 s) | reported |

---

## 4. Constraint violations

**None found.**

- **Reflection captures / SSR / Lumen** — seven textual hits across the scripts, every one a
  comment stating these are *absent* and explaining what is done analytically instead ("no SSR
  and no captures, so the sky is authored analytically"; "no Lumen, no SSAO and no screen-space
  anything"). `make_water_simple.py` records a `SphereReflectionCapture` that was "added,
  measured and removed". **Zero API calls.**
- **Wall-clock randomness** — none reaching a pixel. `gen_textures.py` seeds from the literal
  `MASTER_SEED = 20260901`; `place_camp.py` uses an explicit LCG seeded from the config seed;
  `place_foliage.py` reads deterministic CSVs from the Unity export. The only `time.time()`
  calls are in `render_shots.py`, for elapsed-time and timeout bookkeeping.
- **Hand-placed assets** — none. Every actor is `spawn()`ed; every material is built by script.

### Colour space

Scanned all seven material-writing scripts for the sRGB-as-linear error, comparing every literal
float triple against both `hex/255` and the true linear conversion of the hex quoted beside it.
**Zero matches for sRGB-written-as-linear.** Fifteen triples differ from both, and each is
legitimate on inspection: they are per-bed *tint ratios* (`(0.910, 1.093, 1.464)` — values above
1, a ratio not a colour), *lit-target* derivations, and albedos deliberately offset from the
sample. The suspicious-looking high values are all justified in place with the arithmetic shown:

- `LIME_BONE = (0.790, 0.705, 0.560)` — high, but explicitly "the albedo that gets there once
  the light is applied", with the sRGB round-trip to `#e6dbc5` written out. Correct.
- `LIME_CREAM = (0.571, 0.479, 0.337)` — the full `((199/255 + 0.055)/1.055)^2.4` shown per
  channel. Correct.
- `build_level.py` `fog_color` is the model to copy: authored as sRGB `[176, 196, 218]`,
  converted once through `srgb8_to_linear`, **read back off the actor**, and both values
  recorded, with an error raised if the set did not take.
- `place_camp.py` and `place_foliage.py` pad colour carry per-channel conversions in comments.

The one value worth a human eye is not a colour-space bug — see finding A.

---

## 5. Texture path alignment — the highest-risk failure mode

**Every path lines up. No mismatches, so no fixes were needed here.**

`gen_textures.py` writes to `exports/textures/`; `import_textures.py` globs every `*.png` there
and imports it to `/Game/Generated/UnityIsland/Textures/<basename>`. Consumers name the same
strings:

| asset | produced by | consumed by | status |
|---|---|---|---|
| `T_Limestone_Karst_D` | gen + import | `make_materials.py:73` | **match** |
| `T_Limestone_Karst_N` | gen + import | `make_materials.py:74` | **match** |
| `T_Water_Ripple_N` | gen + import | `make_water_simple.py:223` | **match** |
| `T_Island_BeddingLUT` | `import_unity_island.py` (earlier pass) | `make_materials.py:69` | **on disk**, verified |
| `T_Island_SeabedHeight` | `import_unity_island.py` (earlier pass) | `make_materials.py:70`, `make_water_simple.py:160` | **on disk**, verified |
| `T_Cloud_Mask` | gen + import | **nothing** | orphan — finding B |
| `T_Sand_Grain_D` | gen + import | **nothing** | orphan — finding B |

`PKG_TEX` in `make_materials.py` and `TEX` in `make_water_simple.py` both resolve to
`/Game/Generated/UnityIsland/Textures`, identical to the importer's destination. All seven
in-scope scripts agree on `LEVEL = /Game/Generated/UnityIsland/Maps/L_UnityIsland`.

The two textures the *rebuild does not itself produce* — the bedding LUT and the seabed height —
are `load_texture()` (required, will raise) rather than `load_texture_optional()`. Both were
confirmed present as `.uasset` on disk, so this is safe. The two the rebuild *does* produce are
loaded optionally and degrade gracefully, which is the right way round.

---

## 6. Fixes applied

All three are behaviour-neutral at the current tunable values.

**1. `build_level.py` — exposure lock closed.** `auto_exposure_min_brightness` was the literal
`1.0` while `auto_exposure_max_brightness` was `float(t["exposure_lock"])`. The exposure was
locked only for as long as `exposure_lock` happened to equal 1.0; any other value would have
re-opened the min/max window and handed auto-exposure back silently — and an auto-exposure frame
reads as a material fault, not as a lighting-config fault. Both ends now read the same tunable.
No change at 1.0.

**2. `make_materials.py` — stale grade citation corrected.** The `LIME_BONE` rationale cited a
grade the tunables agent had already changed. Corrected in place, with a note that the extra R-G
separation is now headroom rather than compensation, and that the albedo is deliberately *not*
being retuned in the same cycle as the grade.

**3. `place_foliage.py` — false cross-file claim corrected.** The comment asserting the rock
constants *are* the limestone constants is replaced with the measured truth and a named revert
target. The value itself is untouched.

All three files re-parsed clean; `gen_textures.py` re-run after the edits, still deterministic.

---

## 7. For the render review — look at these four in the frames

None blocks the cycle. Two can only be settled by it.

**A. The coast rocks may now be brighter than the cliff they fell off.** `ROCK_CREAM` is
(0.820, 0.730, 0.550) — 1.44× `LIME_CREAM`, and *above* `LIME_BONE` (0.790), the limestone's
brightest bed. `ROCK_PALE` 1.12 takes up-facing tops to **0.918**, and this material has no
ceiling, while the limestone graph clamps itself at `LIME_ALBEDO_MAX = 0.86`. The derivation is
honest but uses the *lit* cove face `#EDE0C7` as an albedo, which double-counts the sun. This is
a correction to boulders that previously read as near-black eggs, so over-shooting is the
cheaper error to see — but it is the classic "one object is mysteriously the wrong brightness"
tell. **If the rocks out-read the wall behind them, pull `ROCK_CREAM` to 0.790 or below and
`ROCK_PALE` with it.** Needs a human decision after looking; not safe to change blind.

**B. `T_Cloud_Mask` and `T_Sand_Grain_D` are generated, imported, and used by nothing.** The
generator's own docstring cites `sky.md` ("authored cloud texture — the untapped lever") and
`beach-rocks.md` ("sand has zero texture"), but no material samples either. **The sky and the
sand will render exactly as they did before.** If the look spec asked for them, that half of it
did not land — expect no change there, and do not read it as a texture fault.

**C. `sun_bearing_override` is still 65.0, and the tunables `_notes` say so deliberately.** The
file records two readings 180° apart and refuses to guess. Worth resolving with the marker-plane
frame the note proposes, but not this cycle.

**D. The grade values in `look_tunables.json` are near-inert for the two hero shots.**
`render_shots.py` overrides `color_saturation` and `color_contrast` on the camera at blend weight
1.0, so the JSON's 1.05 / 1.10 reach the frame only on the documented fallback path. The `_notes`
already say this. Do not attribute a tone change in the hero shots to that edit.

---

## Ready to render: YES
