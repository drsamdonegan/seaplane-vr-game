# Jetty & tent

All samples below are 3x3 medians from `docs/reference/ideal/ideal-02-cove-from-water.png`
(1672x941), coordinates given as (x,y). Scale calibration: the moored aircraft spans
x735-950 = 215 px for a ~12 m wingspan, so ~18 px/m at camp depth. The jetty deck runs
x288-700 (412 px ≈ 23 m); the tent sits behind it at x497-585.

## What the reference actually shows

The jetty is a long, low, sun-bleached plank walk — 23 m of it — starting a couple of
metres up the dry sand and running out over the pool, deck about 1.1-1.3 m above the water
and only ~0.6 m thick. The thing to understand before touching a material is that the deck
TOP is nearly the colour of the sand: bleached warm cream-tan (#e0c19a near, up to #f4e5cd
where the sun catches a plank square-on), with per-plank value wobble of about ±10% and a
saturation wobble (some planks grey out to #c7b79f, some stay warm #d1b189). What makes the
jetty read as wood at all is not the top — it is the near-black understructure. The edge
stringer and shaded plank ends form a continuous dark band directly under the deck line
(#060200 to #2c1a0d — genuinely almost black, still warm), and every pile above the
waterline is a dark wet umber (#2b1a0c, lightening to #553518 where it stands on lit sand).
The whole object is a two-tone statement: pale horizontal, near-black vertical, nothing in
between.

The deck rhythm is quiet. Individual planks (20-26 cm) are at the edge of resolution; what
the eye actually receives is a stronger transverse seam every ~1.0-1.3 m (measured dips
along y=523 at x=551, 576, 599, 622, 643, 657 — spacing 25, 23, 23, 21, 14 px, i.e.
loosely regular, tightening with distance, never metronomic). Pairs of post heads protrude
ABOVE the deck line as small dark bollard blocks (visible at x≈292/322, 470/502, 632/656 —
pairs ~1.6 m apart, stations roughly every 8-9 m) and they are what break the deck's
otherwise ruler-straight silhouette. The shadow story is the most paintable part: at the
near end the deck floats on a pool of its own shadow, but there is a BRIGHT slot of
bounce-lit sand (#ebe2d0 at (350,532)) between the dark understructure and the cast shadow
— a vertical scan at x=350 goes plank (225,195,158) → near-black stringer (6,2,0) → lit
sand slot (235,226,208) → warm penumbra (211,186,141) → shadow core on damp sand (85,83,62,
going olive #5d5842 over wet sand) → dark green shadow over shallow water (#293a33). Out at
the far end the water simply darkens under the deck — a soft-edged reflection/occlusion
patch (#086256 under the deck end vs #1b817e ambient a metre away, roughly a 45-55%
darkening) — and the submerged pile continues visibly through the clear water as a
blurred teal-dark column (#0b483f).

The tent is an open-gable A-frame canvas shelter, about 4 m along the ridge, ~2.4 m tall
(apex (517,447), corners (497,489) and (585,489)), pitched on dry sand ~4 m behind the
jetty. Its sunlit slope is a flat, almost unshaded khaki plane (#bfa77d → #c7ae7e — the
canvas barely gradients across 2 m, classic Ghibli flat fill); the near gable is open and
you see the canvas from inside, in shade: #5a4928-#675430. The critical colour fact: the
shaded canvas is MORE saturated than the lit face, not greyer (shade/lit ratio R 0.53,
G 0.50, B 0.39 — blue drops hardest). Inside the opening sits a pale cream bundle
(bedroll, #ccb386 in shade) and the tent pools a genuinely dark occlusion shadow on the
sand under and behind itself (#342921-#3d322a — darker than any open cast shadow in the
frame, because it is shadow plus canvas occlusion). Thin cream guy lines run from each
gable corner to small stakes ((499,489)→(487,501) on the left), one pixel wide and only
readable because they cross the dark shadow pool. Against the sand (#f2e8d5 lit), the camp
sits as a saturation ladder, not a value ladder: sand nearly neutral, deck slightly warm,
canvas distinctly olive-warm, understructure/shadows very dark and still warm — nothing
in the camp is ever cool.

## Constituent features

1. **Deck plank field (bleached top)** — 23 m x ~1.9 m walking surface, planks transverse.
   `colour:` #e0c19a (224,193,154) @(300,520); #d1b189 (209,177,137) @(330,521-ish scan
   y521); #f4e5cd (244,229,205) @(520,523); #dbc5a5 (219,197,165) @(600,523); #c7b79f
   (199,183,159) @(555,524); #e9d5bb (233,213,187) @(675,524).
   `pattern:` transverse planks 0.20-0.26 m; per-plank tone drawn independently; brightness
   varies ±10%, saturation varies more (grey-bleached vs warm planks interleaved,
   aperiodic).
   `pbr:` albedo mid 0.45-0.55 linear, warm (R>G>B, B≈0.6R); roughness high 0.8-0.9 (no
   specular streak anywhere along 400 px of deck under a 60°+ sun); no translucency; the
   brightest planks (#f4e5cd) are diffuse bleach, not gloss.
   `edges:` top meets the dark stringer band with a hard 1-2 px transition; meets sky/water
   background with a crisp straight silhouette broken only by bollard heads.
   `variation:` per-plank: tone (4+ steps is not enough — reference reads ~6-8 distinct
   plank values), width, and a rare much-darker replacement plank (~1 in 10).

2. **Plank seam / gap rhythm** — the visible transverse divisions.
   `colour:` seam dips measured on scan y=523: luma drops from ~235 to 171-198 (e.g. 174 at
   x551, 171 at x642) — seams are darker tan, NOT black; only post stations drop to 43-106.
   `pattern:` strong seam every ~1.0-1.3 m (25, 23, 23, 21, 14 px at 18 px/m), i.e. every
   4-6 planks one gap reads wider/darker; between them planks separate by barely-visible
   1 px dips.
   `pbr:` n/a (shading feature): seam = occlusion darkening ~25%, wide gaps ~60%.
   `edges:` seams are 1-2 px soft, parallel, slightly non-perpendicular (planks askew ±1°).
   `variation:` seam strength varies; spacing loosely regular, never exact.

3. **Edge stringer / under-deck dark band** — the near-black horizontal that defines the
   jetty.
   `colour:` #060200 (6,2,0) @(350,527); #221204 (34,18,4) @(320,527); #2c1a0d (44,26,13)
   @(360,527); #1a1209 (26,18,9) @(420,528); warming to #66401e (102,64,30) @(300,527) at
   the sunlit near end.
   `pattern:` continuous band 0.3-0.4 m tall under the full deck length; reads 6-8 px in
   frame.
   `pbr:` albedo dark 0.02-0.08 linear, warm; roughness ~0.9; it is shaded geometry (plank
   ends + side stringer + occlusion), so in-engine it can be real geometry that simply
   never sees sun.
   `edges:` hard against deck top; bottom edge dissolves into bounce light near the sand
   (#705a42 at (350,531) transitioning to lit sand #ebe2d0 at (350,532)).
   `variation:` darkest where deck is highest over water; warms where bounce from sand
   reaches it.

4. **Piles and protruding bollard heads** — paired posts, some rising above the deck.
   `colour:` above water/on sand: #2b1a0c (43,26,12) @(302,540); #553518 (85,53,24)
   @(300,532); #4d342a (77,52,42) @(325,532). Bollard blocks above deck read as dark
   silhouettes at (292,516), (470,517), (656,516) (scan shows luma 43-106 vs deck 230+).
   `pattern:` pile pairs across the 1.9 m width, stations every ~3-4.5 m (many hidden
   behind the deck edge at this camera height); bollard-head pairs visible every ~8-9 m,
   heads ~1.6 m apart, protruding ~0.25-0.4 m above deck; pile section reads chunky,
   ~0.2-0.3 m.
   `pbr:` albedo 0.02-0.06 near waterline (wet wood), 0.1-0.15 upper; roughness 0.85 dry,
   ~0.5 in the wet band right at the waterline (slight vertical sheen at (672,545)).
   `edges:` waterline cut is a hard dark line with the submerged column continuing blurred
   teal below (feature 7); tops are blunt rectangles, slightly tilted (±2°).
   `variation:` each pile its own tilt and thickness; waterline wet band darkens the lowest
   ~0.3 m above water.

5. **Deck end fascia** — the far termination over deep water.
   `colour:` #795940 (121,89,64) @(688,525); #7a6a5c (122,106,92) @(694,522).
   `pattern:` single board face ~1.9 m x 0.25 m; mid-value — brighter than the stringer
   because it faces the sun-side.
   `pbr:` albedo ~0.2 warm; roughness 0.85.
   `edges:` hard vertical cut against open teal water — highest-contrast silhouette edge of
   the whole jetty.
   `variation:` none needed; one board.

6. **Cast shadow on sand, with lit slot and penumbra** — the near-end grounding.
   `colour:` bounce-lit sand slot under deck #ebe2d0 (235,226,208) @(350,532); warm
   penumbra #cbb287 (203,178,135) @(350,540); shadow on damp sand #55533e (85,83,62)
   @(350,548) and #4e4337 (78,67,55) @(295,548); olive over wet sand #5d5842 (93,88,66)
   @(350,547); far dry-sand penumbra #d6bd96 (214,189,150) @(250,555).
   `pattern:` shadow band offset ~0.8-1.2 m from the deck footprint (sun ~64° high, from
   upper-right-behind camera; shadow falls toward lower-left/camera); width ≈ deck width
   stretched by projection.
   `pbr:` shadow luma ratio on dry sand ≈ 0.30-0.35 of lit sand, hue stays warm (78,67,55
   vs 242,232,213 — R/B ratio preserved); over wet sand it goes olive; NEVER blue.
   `edges:` leading edge soft (~0.2-0.3 m penumbra at this distance); the lit slot between
   understructure and shadow is the "floating above its own shadow" cue.
   `variation:` shadow crosses three grounds — dry sand (warm grey-brown), wet sand
   (olive), shallow water (dark green #293a33 @(360,556)) — and changes colour at each.

7. **Shadow + reflection on water, submerged pile columns** — how the far half meets the
   pool.
   `colour:` darkened water under deck end #086256 (8,98,86) @(660,565) vs ambient #1b817e
   (27,129,126) @(680,568) and #136e6c @(690,550); submerged pile column #0b483f (11,72,63)
   @(660,558); mid-deck water band #3f6a56 (63,106,86) @(550,551).
   `pattern:` a soft-edged darkening strip ~1-2 m wide hugging the deck line over water,
   strongest (≈50% darkening) within ~0.5 m, gone by ~2 m; pile columns continue below the
   waterline as blurred vertical strokes ~2x pile width, fading over ~1.5 m depth.
   `pbr:` this is occlusion-of-sky + wood reflection, not specular: no highlights inside
   it, edges blurred by ripple.
   `edges:` no foam collar at the piles (calm pool) — just the dark wet ring; ripple
   distortion breaks the column edges.
   `variation:` darkening scales with how much deck is overhead; the near-shore half of
   the band sits over sand so it reads olive, the deep half teal.

8. **Tent lit slope (canvas)** — the khaki plane.
   `colour:` #bfa77d (191,167,125) @(535,458); #c0a879 (192,168,121) @(550,462); #c3a97c
   (195,169,124) @(545,480); #c7ae7e (199,174,126) @(560,484).
   `pattern:` one flat quad ~4 m x 2.6 m slope; tonal spread across the whole face is
   under 5% — deliberately flat.
   `pbr:` albedo ~0.42,0.33,0.19 linear (khaki); roughness ~0.9 (zero highlight under
   direct sun); very slight edge-glow at the hem where light passes the fabric suggests a
   whisper of translucency but it is not needed to sell it.
   `edges:` ridge line reads as a slightly darker seam (#3f372e-ish samples at (540,449)
   mix canvas seam and dark cliff behind); bottom hem casts a thin contact shadow.
   `variation:` a couple of faint fold streaks radiating from the corners — low-frequency,
   ~3% value.

9. **Tent shaded gable + open interior** — the near triangle.
   `colour:` inner canvas in shade #5a4928 (90,73,40) @(510,478); #675430 (103,84,48)
   @(505,484); darker near apex #373324 (55,51,36) @(512,462); under-canopy #5c4a2a
   (92,74,42) @(533,486).
   `pattern:` open gable — no door panel; you see the underside of the far slope and the
   interior; depth cue is dark-to-darker toward the apex.
   `pbr:` same canvas albedo, lit only by warm sand bounce — hence MORE saturated than the
   lit face (shade/lit: R 0.53, G 0.50, B 0.39). Reproducing that ratio matters more than
   the absolute value.
   `edges:` gable edge against lit sand is the highest-contrast edge of the tent; interior
   melts into the shadow pool at the ground line with no hard break.
   `variation:` none beyond the vertical darkening gradient.

10. **White bedroll / gear inside** — the one light accent.
    `colour:` #ccb386 (204,179,134) @(545,487); #e6dbcc (230,219,204) @(527,491) — cream
    in shade, clearly lighter than everything around it.
    `pattern:` one or two lumps, ~0.6-0.9 m, sitting at the opening.
    `pbr:` albedo ~0.7 neutral-warm cloth, rough.
    `edges:` soft lumpy silhouette against the dark interior — this contrast is what makes
    the opening read as an opening rather than a black hole.
    `variation:` n/a; a single prop.

11. **Guy lines and stakes** — the tension lines.
    `colour:` cream line over shadow, ~#d8c8a8 blended (1 px, sampled region (487,501)
    stake dot dark #8a7a60-ish; line only resolvable as a luma ridge).
    `pattern:` one line from each gable corner: left (499,489)→(487,501); right
    (~583,472)→(~595,500); ~1.5-2 m long at ~35-45° to ground.
    `pbr:` matte cord; irrelevant beyond colour.
    `edges:` 1 px; readable only where crossing the dark shadow pool — in-engine they can
    be 2 cm boxes and will read identically.
    `variation:` slight sag is invisible at this scale; straight is fine.

12. **Tent ground-shadow pool** — the darkest sand in the frame.
    `colour:` #342921 (52,41,33) @(530,500); #3d322a (61,50,42) @(545,503); #45382e
    (69,56,46) @(515,499); penumbra #b4a996 (180,169,150) @(500,498).
    `pattern:` an ellipse ~5 m x 2 m under and just toward-camera of the tent, darkest
    directly under the canvas (occlusion), softening outward over ~0.5 m.
    `pbr:` luma ratio ~0.21 of lit sand — noticeably darker than the jetty's open shadow
    (0.30-0.35) because canvas occludes sky as well as sun. Warm, never blue.
    `edges:` soft everywhere; guy-line shadows streak faintly through it.
    `variation:` darker toward the interior, lighter at the sunward hem.

## Signature cues

1. **Pale deck over a near-black understructure.** The two-tone split (bleached #e0c19a
   top vs #060200-#2c1a0d band and piles) IS the jetty. Our render: absent — current wood
   materials are four mid-dark browns (base 0.116,0.076,0.044 linear ≈ sRGB 96,79,62),
   which is dark-on-dark over water and reads as nothing.
2. **The shadow grounds it: bounce-lit slot under the deck, then a warm soft shadow that
   changes colour across dry sand → wet sand → shallow water.** Our render: absent (camp
   not in frame; unverified whether movable cubes cast onto the ground mesh at all).
3. **Open-gable A-frame with a saturated-dark interior and one cream accent inside.**
   Shade is more saturated than lit, not greyer. Our render: absent; current tent is two
   closed panels + ridge pole, no gable face, no interior, one flat canvas colour.
4. **Water darkens under the deck and piles continue as blurred teal columns below the
   waterline.** ~50% local darkening, soft edges. Our render: absent (water only knows the
   aircraft's wake disc).
5. **Loosely-regular seam rhythm and bollard heads breaking the deck silhouette.** Our
   render: plank variation exists in code (good instinct, kept) but there are no bollards
   above deck and no strong every-4-6 seam.

## Delta vs current render

Renders examined: `ue01-cove-from-water.png` (shoreline crops (0,520)-(960,680) and
(960,500)-(1920,660)), `ue02-island-from-sea.png` (whole frame).

1. **The camp is not visible at all in either shot.** `camp_result.json` proves 66 jetty
   actors + 3 tent actors persisted and the world survived, but the hero cove framing
   (camera 3 m up at 0.55R) shows only a bare mauve beach sliver at frame left — no plank
   line, no tent silhouette. Worst possible state: the element effectively does not exist
   in the deliverable. Causes stack: 15 m jetty (reference: 23 m) hugging a distant
   shoreline, deck ~0.6 m over water (reference: ~1.1-1.3 m), and dark-brown wood against
   dark water at a sub-pixel height. Nothing downstream of this matters until pixels
   exist.
2. **Wood palette is mid-dark brown; reference deck is bleached cream-tan.** Brightest
   current tone (mul 1.34) ≈ sRGB (108,89,70) vs reference lit planks (209-244, 177-229,
   137-205). Roughly a 2x brightness and a big desaturation-toward-cream shift needed on
   deck tones, while piles/stringer should go DARKER (reference #2b1a0c).
3. **No understructure.** Current build has planks and piles only — no edge stringer, so
   there is no continuous dark band under the deck line, and piles stop below the deck so
   no bollard heads break the silhouette.
4. **Tent shape wrong and small.** Two 52°-rolled panels + ridge, closed at both ends,
   1.7 m tall vs reference ~2.4 m; no open gable, no interior shade, no bedroll, no guy
   lines. Canvas is one constant (0.320,0.286,0.196, rough 0.92 — hue acceptable, value
   flat) for both lit and shaded faces, so the shade-is-more-saturated cue cannot appear.
5. **No water interaction.** The water material's only camp knowledge is nil: no
   darkening under the deck, no pile columns (piles DO extend to the seabed and water is
   translucent, so columns may appear for free once framing shows them — verify before
   adding anything).
6. **Shadows unverified.** Sun is at 64° with 4 CSM cascades to 2.5 km and camp actors
   are movable with default cast_shadow; plausible it works, but zero rendered pixels
   prove it, and this project's history (82 traps) says assume nothing until sampled.

## Implementation plan

Ordered by visual leverage per effort. One change per render cycle where causality
matters; verify every step by sampling the rendered PNG, not by readbacks.

1. **Get the camp into the hero frame** (features all) — `place_camp.py` +
   `render_shots.py`. Set `JETTY_LEN = 23.0`, raise deck: `origin = (ex0, ey0, 110.0)`
   (deck ~1.1 m over water, matching reference proportion) and lengthen piles to suit; in
   `render_shots.py` bias the cove camera aim toward the beach bearing so the jetty
   crosses the lower-left third the way the reference frames it (jetty near-left, plane
   mid-right). Effort **S** (two params + one aim tweak, but budget one full render cycle
   each). Verify: in `ue01` crop (0,450)-(960,700): a horizontal pale line with dark
   underside must be discernible; measure ≥15 px of deck length at ≥3 px height.
2. **Bleached deck palette, dark piles** (features 1, 4) — `place_camp.py`. Replace
   `base`/`woods` table: deck draws from 6 tones spanning linear (0.30,0.24,0.16) to
   (0.55,0.47,0.36) with per-plank saturation wobble (grey-bleach vs warm alternates,
   seeded); piles/stringer use a dedicated near-black wet-wood pair (0.02,0.012,0.006)
   and (0.05,0.03,0.015), roughness 0.9. Keep the existing per-plank RNG discipline.
   Effort **S**. Verify: sample 6 deck pixels in the render — median must land in sRGB
   190-245 luma with ±10% spread; pile pixels < 60 luma.
3. **Edge stringers + bollard heads** (features 3, 4, 5) — `place_camp.py`. Two stringer
   boxes running the full length under the plank field (0.3 m tall, dark material),
   flush with the deck sides; extend one pile pair per ~3 stations 0.35 m ABOVE deck as
   bollard heads (0.22 m square, darkest wood); add an end fascia board (mid-brown
   0.2,0.13,0.08). Effort **M** (geometry loop additions, same box() pattern). Verify:
   crop the jetty in `ue01`: continuous dark band ≥2 px under the pale deck along its
   whole length; ≥2 dark blocks breaking the top silhouette.
4. **Prove the sand shadow, then shape it** (feature 6) — `build_level.py` /
   `look_tunables.json`. First a verification-only cycle: render and sample sand below
   the deck near-end; want shadow/lit luma ratio 0.30-0.35 and a visibly lit slot
   directly under the deck (bounce). If the shadow is absent, check `cast_shadow` on
   camp actors and CSM range; if it is too hard, raise the sun's
   `light_source_angle`/shadow filter sharpness in `build_level.py` (tunable in
   `look_tunables.json`, not a literal). Effort **S** per cycle. Verify: vertical scan
   through deck near-end in the render must reproduce the reference sequence: pale deck
   → dark band → LIT sand → warm penumbra → shadow core (~0.3 ratio).
5. **Rebuild the tent as an open-gable A-frame** (features 8, 9, 10, 11) —
   `place_camp.py`. `TL = 4.0, TH = 2.35`; keep the two rolled slope panels; add: (a) a
   third slightly-inset panel pair using a **dark shade-canvas material** (linear
   0.11,0.075,0.030 — keeps the saturated-shade ratio R:G:B ≈ 1:0.68:0.27) as the
   interior-facing underside — cheapest path: duplicate each slope panel 4 cm inward
   with the dark material, so the open gable shows dark inside without two-sided
   material work; (b) canvas lit material to linear (0.42,0.33,0.185), roughness 0.9;
   (c) one cream box (0.7,0.62,0.5), 0.8 x 0.5 x 0.4 m, half-inside the opening; (d)
   guy lines as 2 cm x 2 cm boxes from each gable corner to stakes 1.8 m out, pale
   cream material. Effort **L** (biggest single geometry change). Verify: tent crop in
   `ue01`: gable interior samples darker AND more colour-saturated than the lit slope
   (compute sat in HSV: interior > lit); cream bundle visible as a >8 px light blob in
   the opening.
6. **Water darkening under the deck** (feature 7) — `make_water_simple.py`. Reuse the
   mooring-wake recipe: a world-XY **segment** distance mask (distance from point to the
   jetty centreline segment, ends fed from the same config the camp uses:
   `camp.beachBearingDeg`, `poolRadiusM`, jetty length — no literals) that multiplies
   the water base colour toward 0.5x within 1.2 m of the line, smoothstep to 1.0 by
   2.5 m, and also suppresses foam there. First check whether the translucent water
   already shows the submerged piles as columns; only add per-pile darkening discs
   (wake-disc clone at pile stations) if it does not. Effort **M**. Verify: sample water
   6 px below the rendered deck line vs 40 px away: ratio 0.45-0.6, edge soft over
   ~8 px; no foam inside the band.
7. **Seam rhythm and rare dark planks** (features 1, 2) — `place_camp.py`. Every 4-6
   planks (count drawn from the RNG), widen the gap to 0.09-0.13 m; give ~1 in 10 planks
   a much darker tone (the pile material). Effort **S**. Verify: luma scan along the
   rendered deck: strong dips (>25% drop) at 0.9-1.4 m spacing, never equal; weak dips
   between.
8. **Generated wood-grain and canvas-weave textures** (features 1, 8; the untapped
   lever) — new `make_camp_textures.py` writing PNGs next to the seabed EXR, imported
   and wired by `place_camp.py`'s material builder. Wood: 512x512 tiling, per-row
   longitudinal streak noise (1D value noise stretched 20:1) at ±6% value modulating
   BaseColor and ±0.05 roughness, plus sparse knots; tile ~0.6 m so planks don't repeat
   visibly. Canvas: 256x256 weave at ±3% value, tile 0.25 m. Deterministic seed from
   config. Forward-safe (plain textures, no SS anything). Effort **M**. Verify: zoom
   crop of 3 planks shows longitudinal streaking, no visible tiling across the deck;
   step AFTER items 1-7 land — texture on an invisible or wrongly-toned jetty is wasted
   cycle budget.
9. **Tent shadow pool depth** (feature 12) — verify first: with item 5's panels casting,
   sample sand under the tent; want luma ratio ~0.2-0.25 of lit sand, darker than the
   jetty's open shadow. If CSM alone gives ~0.3 (no sky-occlusion term in forward), add
   a ground-blob: one flattened dark disc (scale 5 x 2 x 0.02 m, unlit-dark warm
   material at (0.03,0.023,0.018), or a masked decal-style quad) under the tent from
   `place_camp.py`. Effort **S-M**. Verify: sampled ratio, soft edge, hue stays warm
   (R>B in every shadow sample).

Cycle economics: items 1-2 are one ~10-min material/param cycle each plus renders; 3, 5
are geometry loops in `place_camp.py` (still Python-only, ~10-min cycles, no Unity
re-export needed — the camp never touches `IslandConfig`); 6 and 8 are node-graph/texture
cycles. Nothing here requires the 25-min Unity landform loop.
