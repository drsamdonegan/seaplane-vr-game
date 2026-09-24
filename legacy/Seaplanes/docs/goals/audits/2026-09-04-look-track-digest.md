# Look-track digest — state, gates, decisions, and what a game cannot reuse

*Agent digest of `breadth-first-state.md`, `LOOK-BIBLE.md`, `blocker-plan.md`, `DECISIONS.md` and
`docs/look/*`, 2026-09-04. Cited by `docs/goals/GAME-PLAN.md`.*

## 1. Element inventory (LOOK-BIBLE.md) + build state

**The bible's 91-item build plan has no tick column.** Nothing in `docs/look/LOOK-BIBLE.md` records completion; the only literal ticks in the repo are `blocker-plan.md`'s last line (`[x] F1 [x] F2 [x] F3 [x] F4 [x] F5 [deferred] F6 [x] F7 [ ] F8 [x] F9`) and the L-level table in `breadth-first-state.md`. "Landed / not landed" below is inferred from the state log.

| Element (bible section) | Spec in one line | Build level | Plan items landed | Not landed |
|---|---|---|---|---|
| Open & deep water | Genuinely dark sea, median `#00234f`, R pinned 0; one-sided glitter corridor 8–15% left / 0.00% right; hard shelf line | Asset 4: L-70 `[x]`, L-80 `[ ]` | 16 (glitter, per-shot sun + MPC), 17, 21-ish, F7 cells 19/47 m | **20 (sky-openness bake) never built**; 15, 18, 19, 22 |
| Shallows, shelf & surf | Three-stage ladder whose middle is GREEN; seabed transmits 15–25 m; foam streaky, brighter than sky | Asset 5: L-70 `[x]` | 23 (`LADDER_CLARITY 2.5`), 24, 25 (caustic), 29 (wet band) | 27, **28 (exposure mask)**, 30, 31, 32 |
| Cove pool | Five-stop ladder in 30 m, sinuous lighter-desaturated ripple bands, down-sun sparkle, plane sits IN water | Asset 6: L-70 `[x]` — **actively broken** | 33 (ripple), 25 caustic, 35 wake | 34 (sparkle), 36, 37, 38. Pool renders blue not teal; unresolved |
| Slot / channel / arch | Teal core `#1ba29a`, emerald bends, wall shadow on water, arch shadow band | not in the asset table | 90 partly: `slot.floorDepth −18 → −6` (CodeVersion 72), channel gate passing | 91; channel.md items 2–8 — **item 8 (a camera that can see the arch) is unbuilt, so the arch is ungradeable** |
| Limestone cliffs | Masonry not rock-noise: 0.5–3 m courses, hard tonal steps, karst sd ~50, warm-cream lit / grey shade | Asset 1: L-70 `[x]`, L-80 `[ ]` | 39 (karst retune + 3rd XY triplanar), 41 (`LIME_ALBEDO_MAX` 0.86→0.62), 43, F6 (LUT.B relief 0.45) | 40, 42, 44, 45, 46, 47, 48 |
| Pine canopy | Individuals: lobed umbrella crowns, olive lit tops (R≈G), near-black wedges, 10:1 gap floors | Asset 3: L-70 `[x]` | 50 (PerInstanceRandom hue + brightness) | 49, 51–57 (all Sweep C geometry) |
| Ledge & undergrowth veg | Rides the bedding treads, two sun/shade palettes, top-heavy density, every tuft seated | folded into asset 3 | 61 (pads → `BLEND_MODULATE` 0.55) | 58, 59, 60, 62–66; "ledge foliage reads as stickers" logged twice |
| Sky, clouds & haze | Blue channel constant top-to-horizon, no horizon line, cumulus street, cores never > (243,244,243) | Asset 7: L-70 `[x]` | 9 (cloud mask), 8 partly | 10–14 |
| Beach sand & boulders | Five bands dry→swash→wet→film→submerged; boulders are the cliff fallen down | Asset 11: L-70 `[x]` | 43 / M_Coast_Rock, 29 | 67 (**`T_Sand_Grain_D` generated, imported, sampled by no material**), 68–73 |
| Red flying boat | One paint from `#fff7f1` to `#0f0202`, gloss ~0.3, saturation inverse to brightness | Asset 9: L-70 `[x]` | 74 (relit via per-shot sun), 75, 76 (22 native materials) | 77–80 |
| Jetty & tent | 23 m pale deck over near-black understructure; lit sand slot; open-gable tent | Asset 10: **L-70 `[ ]`** | 81/82 built | "at the graded framing they are ~2 px and unreadable"; 83–89 |
| Global light & grade | One warm sun elev 55–65 frame-LEFT; warm near shade, blue far shade; saturation rationed to water | Asset 8: L-70 `[x]` | 1, 2 (as F3 emissive bounce k=0.3), 3, 4, 6 | 5 (F9 fog closed without action), 7 |

## 2. The queue at hand-off (newest section of breadth-first-state.md)

| # | Item | Status | Reason / measured numbers |
|---|---|---|---|
| 1 | ue03 grade + polish bracket | done, cycle 3 reverted | mean 46.9 → 89.6 (ref 88.1); cycle 3 (contrast 0.900) reverted: "cost the tone match for +0.04% of rule 4". Parked at gain 0.58 / 0.700 |
| 2 | Channel water | done + gated | `slot.floorDepth −18 → −6`; gate passing; navigability 6.93 m |
| 3 | Rule 9 residuals | criterion re-derived (user-approved), remainder parked | ue03 frame 7.06/9.23, water 6.17/8.68, rock 4.84/10.81; aerial 6.70/6.90 |
| 4 | F6 (bedding oMin/oMax export) | implemented, INERT until next export | `LIME_BED_RELIEF_STRENGTH = 0.45` |
| 5 | Jetty at ue03 range / foam-lace | open, untouched | — |
| + | aerial rule 9 | parked | "0.2 short and not grade-reachable" |
| + | ue03 texture family (3 gates) | parked | subject gate breaks before the texture gate closes |
| + | cove clip 0.5% | parked | "NOT the foam's brightness" |
| + | cove rule 5 / blue pool | parked mid-investigation | pool rgb(4,89,151) G/B 0.59 vs ladder 1.35; **same water is green from ue03 overhead, blue from ue01 grazing** — next probe: render `a4`/`a3` to base colour in both framings |
| + | cove banding 0.34 @ 57.7 px | parked | — |
| + | ue03 banding 0.58 @ 36.8 px | queued | bed thickness mid-band and real |
| + | ue03 near-overhead water speckle | queued | ripple-normal aliasing at a new viewing angle |

## 3. Gate results as last recorded — "12 → 8 gates"

| Shot | Failing / parked |
|---|---|
| ue01 cove | clip 0.5% vs 0.2% at the waterline; rule 5 / blue pool; banding 0.34 @ 57.7 px |
| ue02 aerial | rule 9 frame **6.70 / 6.90** |
| ue03 aerial-into-cove | frame **7.06 / 9.23**, water **6.17 / 8.68**, rock **4.84 / 10.81**; rock p90 75 / 157; banding 0.58 |

Best-known-good grades: cove 1.15 / 1.720, aerial 0.35 / 1.300, ue03 0.58 / 0.700.

## 4. BLOCKED / user-decision items still standing

**2026-08-31, never resolved:** (1) re-baseline the similarity target per frame, or (2) authorise a genuine cove widening (`rimRadius` up), or (3) supply a replacement cove reference consistent with the aerial's pothole.

**2026-09-02, resolved as option 1; 2–4 live:** (2) relax the platform constraint for STILLS only (deferred + SSAO for `render_shots.py`) — risk: stills stop representing PSVR2; (3) bake finer occlusion Unity-side (an AO texture — real engineering); (4) accept the current look.

## 5. DECISIONS.md — criterion changes, one line each

| Date | Change |
|---|---|
| 2026-08-22 | Wall brightness measured on `wall_lit` (130–180) + `wall_shade` (95–150) + ratio 1.25–2.10 |
| 2026-08-22 | Crown:underside = max:min over the wall profile; threshold stays 3.0 |
| 2026-08-30 | Criterion 36 reversed: a jetty is part of the world |
| 2026-08-30 | Ideal frames are canon for surfacing/water/light/colour, **not** for landform |
| 2026-08-31 | Landform follows the AERIAL; cove shot accepts a permanent similarity ceiling |
| 2026-08-31 | `rimHeight` 76 → 112 (lowering it scored worse); cove camera low and close |
| (undated) | Canopy edge measured as a 15%→85% ramp over ≥10 m; overhang measured against the waterline |
| 2026-09-01 | `lit_rock_r_minus_g` ≥ 1.0; rule 5 per shot at half the paired reference; wall boxes moved off the water; wall bands from ideal-02; wall pair side-agnostic; banding needs a strict local max, 0.30; rule 9 split into 9b/9c; per-shot sun; ten gate defects fixed; channel gate 12.6% |
| 2026-09-02 | Rule 9/9b/9c re-derived from the paired reference RE-LIT at a 2.0× in-block ratio (user-approved) |

## 6. The anti-stuck method — where it worked, where it did not

**Worked:** F7 sea texture parked at the 3-cycle cap short of its gate; the limestone-unlit null test closed off albedo/karst/bedding in ONE render; ue03 cycle-3 contrast revert; the banding "peak" tracked the bin cap exactly (the instrument, not the wall).

**Failed anyway:**
1. **Four theories before the null test** on the flat cove wall (rule says two) — twice. Prevented by enforcing the null test at theory two.
2. **The blue pool blew the 3-cycle cap by an order of magnitude** — eight subsystems eliminated one by one across a session, still open. The decisive clue (the SAME pool is green from above and blue from the side) was in renders that already existed. Prevented by parking at cycle 3 and comparing across all framings BEFORE bisecting.
3. **Two changes in one cycle, twice** (fill cut + skylight cut together; measured stale renders; truncated `tail` twice). Pure lost cycles, all now TRAPS entries.

## 7. Look-dev shortcuts a real game could NOT use

1. **A different sun per shot** — `per_shot_sun`: cove 200/52, aerial 65/56, ue03 65/76. One world cannot have three suns.
2. **Two suns baked into one water material** (wake ← cove sun, glitter ← aerial sun).
3. **Sun elevation chosen from the camera's position** ("the rim subtends 74° from where the camera stands").
4. **Per-shot grade and FOV** (cove 1.15/1.720, aerial 0.35/1.300, ue03 0.58/0.700, plus saturation and gain).
5. **Locked exposure per shot** — a VR player needs real adaptation, or one global fixed exposure.
6. **Emissive standing in for bounce light, twice** — the skyVis fill once supplied ~86% of the wall's brightness through Emissive; F3's pool bounce at k=0.3.
7. **That bounce is geographically hardcoded** to one camera's subject (`radial_gate` on world radius, zero at r ≥ 200).
8. **Analytic occlusion by radius** instead of real occlusion (`COVE_R_INNER/OUTER 58/132`) — fails inside the channel.
9. **Painted contact shadows** — unlit pads per plant that do not respond to the sun.
10. **Animated terms frozen per shot** — the pool is dead-calm by construction.
11. **Sky brightness tuned to a gate, coupled to the water's Fresnel constants** in one edit.
12. **Framing chosen to satisfy a gate** (ue03 FOV 42 → 39 for subject share).
13. **Considered: a deferred+SSAO path for stills only** — would make the stills unrepresentative of the headset.
14. **The criterion rewritten around a no-GI renderer** (rule 9 re-lit at 2.0×).
