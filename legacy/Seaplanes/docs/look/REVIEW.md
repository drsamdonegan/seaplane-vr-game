# Look-bible completeness review

Critic pass, 2026-09-01. Method: re-read all three reference frames
(`ideal-01-island-from-sea.png`, `ideal-02-cove-from-water.png`,
`ideal-04-aerial-into-cove.png`), read all eleven element files, then re-sampled ~40 of
their claimed colours with PIL (matching each file's stated sampling method — single
pixel, 3x3, 5x5, or 7x7 — where the first pass disagreed). Flags below are the ones that
survived that second pass.

## Coverage gaps

1. **The slot / entrance channel and the arch — no file owns it.** ideal-04's top-left
   quarter shows the winding water channel leaving the cove between cliff walls — bright
   teal, sampled RGB(27,162,154) at (150,120) and emerald RGB(29,127,86) at (300,60) —
   and ideal-01 shows the corresponding surf-filled inlet on the SW side. This is the
   feature the project's own geometry code centres on (`MeshKit` slot corridor, the
   recently committed tapered arch), it is the seaplane's way in, and it has its own water
   story (channel narrows, wall shadow on the water, colour distinct from both pool and
   open sea). water-deep.md brushes the NE shadow inlet; nobody covers the channel's
   walls, its depth/colour ladder, the arch, or the arch's shadow. Highest-value gap.

2. **The ideal-04 jetty is never analyzed, and it disagrees with camp.md's palette.**
   camp.md samples only ideal-02 and prescribes a bleached cream-tan deck (#e0c19a,
   verify target "median sRGB 190-245 luma"). The ideal-04 jetty deck actually samples
   RGB(189,134,90) / (201,136,94) / (202,142,98) — a distinctly warmer, darker
   amber-brown with an R-G gap of ~60 (vs ~30 in ideal-02). ideal-04 also shows the pile
   shadows cast onto the shallow seabed through clear water and the jetty's plan-view
   silhouette, neither of which any file describes. camp.md's verify gates would fail a
   render that matched ideal-04.

3. **The seaplane's aerial read (ideal-04) is uncovered.** seaplane.md samples only
   ideal-02 and ranks "blown salmon-cream wing tops — sun-facing planes near white" as
   cue 4. In ideal-04 the wing tops are the opposite: fully saturated red (#f82d31,
   verified exact at (750,433)). The claim is scoped "in this shot" but the cue list is
   not, and an implementer grading an aerial render against seaplane.md would be steered
   wrong. The top-down layout, wing shadow, and down-sun plume are only half-covered by
   water-pool.md feature 8 and light-grade.md feature 7 in passing.

Checked and genuinely absent from the references (no gap): birds, visible cloud
reflections in the pool, boat wakes, distant vessels. The distant sea texture change,
beach debris, undercut notches, and wet-sand mirror streaks are all covered
(water-deep 3/5, beach-rocks 2, cliffs 9, beach-rocks 4 respectively).

## Spot-check results

~40 claimed swatches re-sampled across all eleven files. The corpus is unusually honest:
once the sampling method matched the file's stated one, almost everything verified to
within a few RGB levels — many exactly (sky.md, water-shallow.md's lace-zone mean AND
peak, light-grade's #f82d31, water-pool's ladder, cliffs' partings, beach-rocks' sand).

Confirmed discrepancies:

- **canopy.md — wrong coordinate for the lit-floor sample.** Claimed RGB(222,201,176)
  "lit floor @(617,585)" in ideal-01; the actual pixel there is dark canopy (37,49,43).
  The claimed colour exists ~25 px away at (638,601) (exact match). Colour claim
  substantively true, coordinate wrong; anyone scripting a gate off that coordinate gets
  a false failure.
- **light-grade.md — sun azimuth claim contradicted by the pixels.** It states the sun
  "reads upper-right in the aerials". Measured on ideal-01: fraction of water pixels
  above luma 160 is 8.25% in the left third vs 0.25% in the right third, and the sky at
  y=30 is (175,202,229) at x=50 vs (116,173,225) at x=1600 — the sun side is emphatically
  frame-LEFT, agreeing with sky.md, water-deep.md, and canopy.md. All numeric swatches in
  light-grade.md verified (tent shadow 7x7 exact); only this directional reading is wrong.
- Minor: beach-rocks.md and water-shallow.md both cite ideal-01 (280,630) — one as a "lit
  talus top #D6D6D2" (single pixel: exact), one as a "sunlit foam wisp #babab8" (3x3
  mean: exact). Both numbers are real; they disagree about what the object is. Low
  stakes, but the two shoreline plans should not both claim that pixel as evidence.
- seaplane.md states "3x3-averaged unless marked single-pixel", but its bloom/float-crown
  swatches only verify as single pixels ((255,247,241) at (821,487), (249,249,239) at
  (866,522); 3x3 means are 40-80 lower). Values are real; methodology label is wrong.
  The belly-teal 3x3 verifies exactly.

## Constraint violations

No hard violations. No file proposes SSR, Lumen, planar reflections, or any
hand-authored scene edit; every reflection/glitter/shadow effect is an analytic or
texture-authored forward-safe substitute; every generated texture states a seed from
config; every new literal is routed to a config file. Three soft cautions:

1. **Emissive glitter vs the "foam must be lit" law.** water-deep.md item 3 and
   water-pool.md item 4 add sun glitter as emissive (x2-4 / x3) so it clips white.
   Emissive does not dim in cliff shadow — the exact failure water-shallow.md item 10
   forbids for foam and water-deep.md's own feature 7 documents (shadow water loses its
   specular). water-deep.md patches this with the sky-openness multiplier (item 8);
   water-pool.md's glitter has no shadow gate. If both land, gate both emissive terms by
   the same openness/shadow mask.
2. **Time-dependence.** water-shallow.md item 8 pans the lace texture at 0.05 m/s.
   Deterministic only if capture time is pinned per shot; a render taken at a different
   engine time is a reseed by another name. Pin it or make the pan a per-shot constant.
3. **Authored unlit darks** (veg-ledge item 4 contact pads, camp item 9 shadow disc)
   are legitimate forward-pipeline fakes but are paint, not shadow — they must be
   re-verified if the sun moves (see contradiction 1, which proposes exactly that).

## Contradictions

1. **Who fixes the unlit hero: move the sun, or fake a light?** light-grade.md's item 1
   (and its "settings that contradict the reference" list) argues the sun bearing 65
   lights the outside of an amphitheatre that opens on ~20, and prescribes re-aiming to
   bearing 25-35, elevation 55-58. seaplane.md item 1 accepts the current sun and adds a
   shadowless "HeroKey" spotlight plus an upward teal bounce light. Both cannot be the
   plan; if light-grade's sun lands first, HeroKey is double lighting. One owner needed
   (light-grade's diagnosis is the better-argued one).
2. **canopy.md carries wrong sun constants.** Item 5 hardcodes "elevation 64 / bearing
   148" for the rim-flash term; every other file (water-deep 3, sky 4, seaplane delta 1,
   light-grade) reads elevation 46 / bearing 65 from the tunables. Bearing 148 appears
   nowhere else. Any file baking a sun vector also goes stale if contradiction 1 changes
   the bearing — all sun-dependent terms (glitter corridor, glow, rim flash, reflection
   ellipse) should read one source, as sky.md already insists.
3. **White foam on the cove beach: yes or zero.** water-shallow.md (from ideal-04)
   documents a scalloped foam lace on the pool sand with peaks at true #fffff9 (verified:
   lace-zone mean and peak both exact) and implements it (items 5, 8). water-pool.md
   (from ideal-02) states "NO white foam collar anywhere in the pool — the water is dead
   calm at the sand" and gates item 9 on "zero white pixels along the pool sand".
   beach-rocks.md sides with water-pool ("the cove has NO foam collars, only the beach
   swash"). Both are accurate reads of their own frame — the two references disagree —
   but the two implementation plans will fight in `make_water_simple.py`. Decide (and
   record in DECISIONS.md) which reference wins at the waterline.
4. **Four owners of one depth ramp.** water-shallow item 1 (256x4 LUT, U=depth/30,
   transmission via depth/8, opacity floor 0.10), water-pool item 1/3 (two chained lerps,
   depth divisor 14, opacity floor 0.04), water-deep item 5 (retune the deep constant's
   G), and light-grade item 3 (three-stop ramp at 0-1.5 / 1.5-6 / >12 m) all rewrite the
   same ramp in `make_water_simple.py`. The colour families agree (green shallows, teal
   mid, navy deep — good), but the mechanisms, depth breakpoints, and the two opacity
   floors (0.10 vs 0.04) conflict. Merge into one prescription before touching the graph.
5. **light-grade vs sky/water-deep on the ideal-01 sun side** — see spot-check section;
   the pixels side with sky.md/water-deep.md (frame-left).
6. Minor: reference sun elevation is quoted as 55-65 (light-grade), ~45-55 (seaplane
   feature 2), ~64 (camp feature 6). They are prescribing one sun; the spread should be
   collapsed when contradiction 1 is resolved. Fog retune targets also differ mildly
   (water-deep: fog_start ->~900; light-grade: ->600-800) — reconcilable, same direction.

## Verdict per file

- **water-deep.md** — solid.
- **water-shallow.md** — needs fixes: reconcile cove foam-lace plan with water-pool's
  zero-white-pixel gate (contradiction 3); align depth-LUT scale and opacity floor with
  water-pool (contradiction 4).
- **water-pool.md** — needs fixes: same two reconciliations from its side; add a shadow
  gate to the emissive glitter term.
- **cliffs.md** — solid.
- **canopy.md** — needs fixes: item 5's sun constants (64/148) contradict every other
  file (46/65); lit-floor sample coordinate is (638,601), not (617,585).
- **veg-ledge.md** — solid.
- **sky.md** — solid.
- **beach-rocks.md** — solid (one-line note: (280,630) identity dispute with
  water-shallow).
- **seaplane.md** — needs fixes: no ideal-04 coverage and cue 4 misleads for aerial
  shots; HeroKey plan conflicts with light-grade's sun re-aim (pick one owner); fix the
  "3x3-averaged" methodology label.
- **camp.md** — needs fixes: analyze the ideal-04 jetty (warm amber-brown deck
  ~RGB(200,138,95), seabed pile shadows) and reconcile the bleached-cream verify targets
  with it.
- **light-grade.md** — needs fixes: correct the "sun upper-right in the aerials" claim
  (pixels say frame-left, agreeing with sky/water-deep); note that its sun re-aim
  invalidates seaplane.md item 1 and every baked sun vector.
