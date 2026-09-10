# Goal — world v1

The target this milestone is graded against, written from the five reference frames.
Scope is **the world only**: no VR player, no flight model, no multiplayer.

Every criterion is checkable from a screenshot, a log line, a test result or a number.
Taste is not a criterion.

---

## What done looks like

A karst pothole in a small Adriatic island, 1960. A near-circular pool of water in a collapsed
sea cave, flooded, open to the sky through a hole in its roof, with one narrow slot out to the
open sea. The surrounding land is a flat forested plateau, not a ring of mountains — canopy runs
level right up to the lip and then stops dead at a vertical edge. The walls **overhang**: the
rock curls out over the beach, so the aperture is narrower than the pool. The rock is pale
stratified limestone. The water is saturated turquoise over a visible bottom. It is inhabited —
a tent, a stucco hut, an umbrella, a rowboat, and a red flying boat moored a few metres off the
sand. From the beach the sky is a keyhole.

---

## Grade — iteration 12, 2026-08-22

`PASS` / `FAIL` / `CANNOT-TELL`. CANNOT-TELL is legitimate and is used where it is honest.
A criterion is FAIL until there is evidence that passes it.

### Landform

| # | criterion | measured | verdict |
|---|---|---|---|
| 1 | It is a pothole, not a bay: enclosure ratio (wall height ÷ basin half-width) ≈ 2.0 | **1.97** | PASS |
| 2 | The wall overhangs: max radius exceeds rim radius by ≥ 12 m | **18.5 m** | PASS |
| 3 | Some part of the wall genuinely faces downward | normal.y **−0.63** | PASS |
| 4 | The aperture is narrower than the pool | rim 48 m vs max 66.5 m | PASS |
| 5 | The plateau is flat and forested, not a ring of mountains | undulation 13.5 m on a 131 m plateau | PASS |
| 6 | The outer coast is sheer sea cliff, not terrain slope | batter 6.5° from vertical | PASS |
| 7 | Exactly one channel to the sea, and it reads as a canyon from inside | one `SlotCorridor`; walls face inward | PASS |
| 8 | No slot geometry inside the channel mouth | asserted in `GeneratedMeshTests` | PASS |
| 9 | The landform is expressible only as mesh, not heightfield | overhang > 0 by construction | PASS |

### Rock

| # | criterion | measured | verdict |
|---|---|---|---|
| 10 | Bed thickness CV ≥ 0.45 | **0.524** | PASS |
| 11 | Bed **expression** CV ≥ 0.55 (the anti-corduroy gate) | **0.814** | PASS |
| 12 | Thinnest bed ≥ 3 × mesh ring spacing | **3.16 ×** | PASS |
| 13 | Geometry and albedo share one bedding implementation | LUT round-trips in `BeddingTableTests` | PASS |
| 14 | The C# and HLSL sides of `EffectiveY` agree | 2000 samples, ≤ 1e-3 | PASS |
| 15 | No single-frequency banding on the wall (peak power share < 0.22) | **0.26 / 0.28** on the two lit-wall regions | **FAIL** |

### Light

| # | criterion | measured | verdict |
|---|---|---|---|
| 16 | Crown : underside sky visibility ≥ 3.0 | **6.38** | PASS |
| 17 | Sky visibility is baked per vertex and actually varies | range 0.04 → 0.98 across the wall | PASS |
| 18 | Shadow distance exceeds the interior sightline | 280 m vs 191 m | PASS |
| 19 | Sunlit wall at luma 130–180 | **160 / 133** | PASS |
| 20 | Shaded wall at luma 95–150 | **107 / 107** | PASS |
| 21 | Lit : shade ratio 1.25–2.10 | **1.49** on ref02, **1.24** on ref05 | **FAIL** (ref05 only, by 0.01) |
| 22 | Frame contrast p95:p05 between 4:1 and 9:1 | **3.62 / 2.35 / 1.47** | **FAIL** |
| 23 | No blown highlights (tonemapped) | Neutral tonemap, p95 ≤ 253 | PASS |

### Water

| # | criterion | measured | verdict |
|---|---|---|---|
| 24 | The pool shows a depth gradient, not a flat tint | shelf luma 139 vs centre 88 | PASS |
| 25 | The seabed reads through the shallows | Beer-Lambert transmission from the opaque texture | PASS |
| 26 | Shallow water is turquoise, not grey | shelf rgb **(106, 149, 145)**, saturation 59 | PASS |
| 27 | The island has a shallow fringe, not a hard edge into deep water | base rgb (134, 188, 188) vs open sea (84, 163, 164) | PASS |
| 28 | The aircraft casts its shadow on the seabed, not the surface | falls out of transmission compositing | CANNOT-TELL — not isolated in any vantage |

### Vegetation

| # | criterion | measured | verdict |
|---|---|---|---|
| 29 | Canopy scale p90:p10 ≥ 3.0 | **3.07** | PASS |
| 30 | Ledge-plant scale p90:p10 ≥ 3.0 | **3.54** | PASS |
| 31 | Ledge plants cluster: NN distance CV ≥ 0.6 | **0.96** | PASS |
| 32 | No canopy density discontinuity > 3× across the rim | **2.57 ×** | PASS |
| 33 | Ledge plants stand on real bed tops, not a modulo proxy | asserted in `BeddingTableTests` | PASS |
| 34 | The wall face is bare except for a handful of colonies | 11 colonies, 43 clumps | PASS |

### Inhabitation

| # | criterion | measured | verdict |
|---|---|---|---|
| 35 | Tent, hut, umbrella, chairs and rowboat on the sand | all built, visible in ref02 and diag03 | PASS |
| 36 | A red flying boat moored off the sand, no jetty | span 11.0 m, 13 m off the beach, no jetty built | PASS |
| 37 | The aircraft gives the wall a readable scale | visible against the full wall height in ref02 | PASS |

### Reproducibility

| # | criterion | measured | verdict |
|---|---|---|---|
| 38 | The whole world regenerates from one config in one command | `harness.ps1 -Task scene`, ~30 s | PASS |
| 39 | No `UnityEngine.Random` or `DateTime` in any builder | `DeterministicRng` only | PASS |
| 40 | Same seed gives the same world | asserted in `DeterministicRngTests` | PASS |
| 41 | No hand-edited `.unity` or `.prefab` | scene is gitignored build output | PASS |
| 42 | Every tunable lives in the config asset | `IslandConfig`, 9 sections | PASS |
| 43 | Zero compile errors; EditMode suite green | **38/38** | PASS |
| 44 | Every vantage captured, none under 20 KB, no magenta | 9/9, min 704 KB, zero magenta | PASS |

**Totals: 39 PASS, 4 FAIL, 1 CANNOT-TELL.**

Re-graded after the slot-winding fix; the counts are unchanged because criterion 7 was
previously graded PASS on the corridor existing rather than on the channel reading as one.
It had in fact been back-face culled from inside since it was written. Noted here because a
criterion that passes for the wrong reason is worth more attention than one that fails.

---

## The four failures, not explained away

**#15 — residual banding on the lit wall (0.26 and 0.28 against a 0.22 threshold).**
The wall is no longer corduroy by eye, and the shaded regions pass at 0.12–0.17. What the
detector is still catching on the *lit* regions is real: perspective compresses a wide range of
bed thicknesses into a narrow range of screen periods near the top of a look-up shot, so energy
concentrates whatever the underlying stack does. I do not know yet how much of the 0.26 is that
artefact and how much is a genuine residue. Next step would be to measure the same wall from a
square-on vantage where perspective is not compressing anything, and compare.

**#21 — lit:shade ratio 1.24 on ref05, against a floor of 1.25.**
Misses by 0.01. Real, and reported rather than rounded away. ref05 looks almost straight up, so
both sampled regions are near-equally lit; the gate is arguably measuring the wrong thing on
this vantage, but I have already changed one gate this run and did not want to change a second
in the same breath to make a number go green.

**#22 — frame contrast 3.62 / 2.35 / 1.47 against a 4:1 floor.**
The most substantive failure. The frames have no near-black in them. The references do: the
underside of the overhanging roof is the darkest thing in ref-02 and ref-05. Mine reads mid-grey.
The occlusion model is working (crown:underside is 6.38), so the geometry and the bake are not
the problem — the shaded end is being lifted by ambient boost 5.3 plus a 0.40 bounce term, which
were tuned to satisfy #20. #20 and #22 pull against each other and I resolved it toward #20.
Next step: keep the mid-shade lift but let sky visibility below about 0.15 fall away much
harder, which darkens only the true underside.

**#28 — CANNOT-TELL, not PASS.**
Shadow-on-seabed should follow from transmission compositing, but no vantage isolates it and I
have not measured it. Guessing PASS here would be exactly the failure mode the grade exists to
prevent.

---

## What this loop cannot verify

Nothing here is ever to be marked PASS from a render:

- **Stereo comfort, nausea, and whether the cove reads at the right scale in a headset.** No XR
  in this milestone at all; there is no HMD capture and no stereo pair.
- **Real VR frame timing.** The scene is ~530k triangles in generated meshes with no LODs, no
  occlusion baking and no instancing. It renders offline stills fine. Whether it holds 90 Hz on
  the target headset is unknown and untested.
- **Absolute scale.** The seaplane is 11 m and the wall is 131 m in the config, and they look
  right to each other in the renders — but whether the cove *feels* 131 m tall standing on the
  sand is a headset question.
- **Whether a stranger could sort the renders from the film frames.** That is the actual goal,
  and it needs the paired audit, which needs the five reference images on disk. See
  `docs/reference/README.md`.

---

## Grade — Unreal bridge, 2026-08-31

The world now renders in Unreal rather than Unity, so the grade above (which measures the Unity
landform) is no longer the whole picture. Two new instruments were added this run, and they
measure different things:

- `tools/shot_stats.py` grades ABSOLUTE values against fixed bands — is the wall shade in range,
  is anything blown, is anything banded.
- `tools/compare_to_ideal.py` grades SIMILARITY to the reference frames — do the render and the
  reference use the same tonal spread and the same palette.

A shot can pass one and fail the other, and both facts are worth having.

### Distribution match against the ideal frames

| frame | tone | colour | contrast | overall |
|---|---|---|---|---|
| island from sea | 66.3% | 25.6% | 94.2% | **62.0%** |
| cove from water | 50.0% | 26.7% | 19.4% | **32.0%** |

Mean **47.4%**, against a target of 85%.

**This is lower than the 65–70% / 35% reported earlier, and the earlier figure was a guess.**
It was produced by looking at the renders and estimating, which is precisely the method this
project exists to avoid. The number above is measured, reproducible, and states its own limits:
it compares tone and palette only, and is blind to composition, shape and whether the landform
is right. A render of the wrong island in the right palette would score well.

### What the measurement says to fix, in order

1. **Cove contrast, 35.4:1 against the reference's 6.9:1.** The single worst number anywhere.
   The wall carries bright cream patches against near-black shade with nothing in between.
2. **Colour, ~26% on both frames.** The open ocean sits at rgb(0, 18, 80) for 31% of the aerial;
   the reference's most-occupied cells are rgb(62, 71, 78) and rgb(35, 46, 54) — far lighter and
   far less saturated. The reference sea gets its brightness from sun glitter and haze, not from
   base colour, and the render has neither.
3. **The cliffs render blue.** `cliff_lit` measures rgb(42, 72, 87): B > G > R on limestone.
   A capture skylight is the sky, so it is blue, and it lights everything the sun misses.

### What looking at the PNGs caught that no gate did

The cove frame that produced the numbers above is, to the eye, badly wrong: a dark mottled wall
over a posterised blue-green sheet, with severe barrel distortion. Every automated gate either
passed it or improved on the previous frame — `lit:shade` went 1.04 → 1.64 and passed for the
first time, and the similarity score ROSE from 23.7% to 32.0%. Both readings are honest and both
are correct about their own dimension. Neither is a substitute for opening the file.
