# Global light & painterly grade

All swatches below are real pixels, sampled with PIL as 5x5 or 7x7 patch means at the stated
coordinates. Reference frames are 1672x941; current renders are 1920x1080. Scale calibration:
island ~500 m across in ideal-01, aircraft ~12 m wingspan in ideal-02/04, cliff 60-110 m.


> **CORRECTION (critic pass, 2026-09-01): the sun is FRAME-LEFT, not upper-right.**
> Measured on ideal-01: water pixels above luma 160 are **8.25% in the left third vs 0.25%
> in the right third**, and the sky at y=30 is (175,202,229) at x=50 against (116,173,225)
> at x=1600. sky.md, water-deep.md and canopy.md all independently agree. Every azimuth
> statement in this file has been flipped accordingly; the numeric swatches were all
> verified correct and are unchanged. This mattered: the project has already lost a day to
> a sun that was 90 degrees out of position (see docs/TRAPS.md), and the glitter path,
> the lit cliff faces and the shadow directions all key off this one fact.


## What the reference actually shows

One sun, high and warm, and it is obeyed everywhere. In ideal-02 the tent's shadow is a short
pool that reaches barely half the tent's height to the frame-left of it (crop of (420,440)-(720,570));
in ideal-04 the jetty legs and the moored plane throw their shadows down-left of themselves and
the shadows are short. That puts the sun 55-65 degrees up, from the FRAME-LEFT of the aerial
frames and from behind-left of the cove camera — the cove wall is lit almost frontally, warm.
Everything the sun touches is CREAM, not white: lit limestone tops out at #cfc1aa (V0.81) close
up and #9c9382 (V0.61) at 700 m, lit sand at #f5ead5, jetty planks #e8d3b8. Hue of everything
sunlit sits in a narrow 25-45 degree warm band. The only things allowed to actually clip toward
white are tiny: sea sparkle, foam, the brightest sand grains, cloud tops — together under 9% of
frame in ideal-01 and 3-5% in the close shots.

The colour of shade is the identity decision, and it is NOT one colour — it is a distance law.
At contact scale, shadow keeps the local hue and darkens while gaining saturation: shadow on sand
is warm umber #534637 (H32 — same hue as the lit sand, V 0.92→0.33, S 0.21→0.34); the bed-
underside shadows on the near cove wall are warm brown-grey #685c52/#2d2b25 (H27-45); shadow on
the red plane is #490001 — still hue 359, saturation driven to 1.0; shadow on water keeps the
water's own hue and saturates (#1b5a46 under the jetty on green shallows, #012b3f under the plane
on deep water). Only at range does shade go cool: the shaded cliff planes of ideal-01, 700 m out,
read steel-blue #2f3b3e to #454950 (H192-218), and the darkest crevices there are saturated navy
#031325 (S0.92). So: near shade = multiply + saturate, hue preserved; far shade = sky takes over
and blue-shifts it. Nowhere in any frame is a shadow desaturated grey.

Contrast is budgeted per zone, and texture contrast decays with distance at a measured rate. The
sky is the quiet zone (luma std 0.07, pure gradient, hue locked at 206-216 from zenith #77b1e3
to a near-white horizon #d8e0e6 — desaturation, not hue drift). The sea is the loud zone near
the camera (luma std 0.19 in the bottom rows of ideal-01, full-on glitter) and it decays to 0.026
at the horizon; the mean colour runs #204064 (V0.39, S0.68) near → #92b7d9 (V0.85, S0.32) far
with hue pinned at 207-211 the whole way. That is the aerial-perspective law of this art
direction: distance lerps value and saturation toward the horizon sky colour and kills texture
amplitude, and never touches hue. Rock holds a middle contrast (std 0.137-0.151). Saturation is
rationed: water owns it (73% of ideal-04's pixels exceed S0.5), the red aircraft is the single
saturated accent (#f82d31, S0.82, V0.97 — never clipping, its grazing highlight desaturates to
salmon #f09689 rather than white), and rock, sand and sky are all held at S≤0.25. There are no
drawn outlines anywhere; silhouettes are made by value steps — dark tree bases against lit rock,
a bright wet-sand band at the waterline, a foam collar at the cliff foot, a dark reflection pool
under the aircraft.

## Constituent features

1. **Sun key — direction, elevation, colour**
   - description: single warm key, elevation ~55-65 deg; azimuth reads FRAME-LEFT in the
     aerials, behind-left-of-camera in the cove (wall lit frontally with a mild left bias:
     left wall #cfc1aa lit vs right wall mean #424444 grey-cool).
   - `colour:` lit limestone i02 (118,154) #cfc1aa RGB(207,193,170); lit sand i02 (492,487)
     #f5ead5 RGB(245,234,213); lit jetty i02 (595,522) #e8d3b8 RGB(232,211,184); lit cliff at
     700 m i01 (408,514) #9c9382 RGB(156,147,130); dry sand i04 (1250,830) #ead3b8.
   - `pattern:` global, one direction; shadow of a ~1.5 m tent extends <1 m (i02 crop);
     jetty-leg shadows in i04 offset ~1-2 m down-left of ~1 m legs.
   - `pbr:` sun colour est. RGB(255,246,228)-ish (lit surfaces all shift +12% R over B vs their
     shade). Evidence: every lit material lands H25-45 regardless of its own hue except the red.
   - `edges:` shadow terminators are soft over ~0.3-1 m at ground scale (tent shadow edge
     blurs over ~8 px = 30 cm), crisp at cliff-bed scale.
   - `variation:` none — one sun; fill comes from sky and warm ground bounce.

2. **Shade on white rock — near warm, far cool (THE identity feature)**
   - `colour:` near bed-underside i02 (265,275) #685c52 RGB(104,92,82) H27; near crevice i02
     (317,159) #2d2b25 H45; cave recess i02 (1450,200) #1a1916 (neutral dark); far shade plane
     i01 (1400,520) #454950 H218; far cliff mean i01 right face #2f3b3e H192; far deep crevice
     i01 (1575,502) #031325 H212 S0.92.
   - `pattern:` transition warm→cool with distance; crossover somewhere around 150-300 m.
   - `pbr:` shade multiplier on rock ≈ x0.35-0.5 of lit value near (V0.81→0.41), x0.4 far
     (V0.61→0.24-0.31). Saturation RISES in the darkest 10% (S0.9+ in navy crevices).
   - `edges:` bed shadows are hard 1-2 px lines under each ledge; large shade planes grade
     softly over metres.
   - `variation:` warmth of shade tracks proximity to lit sand/water (bounce): wall base shade
     warmer (#7d7265) than upper shade (#2d2b25 zone).

3. **Shade on sand**
   - `colour:` lit #f5ea d5 → tent shadow i02 (527,497) #534637 RGB(83,70,55) H32 S0.34 V0.33;
     dappled canopy shade on sand i02 (869,482) #351f19 H13 (deepest, warm).
   - `pattern:` V x0.35, S +0.13, hue preserved warm. No blue sand shadows anywhere.
   - `pbr:` sand albedo est. 0.55-0.65, rough 0.9; evidence: no specular, shadow ratio ~3:1.
   - `edges:` soft 20-40 cm penumbra; wet band overrides it at the waterline.
   - `variation:` shadow deepens where occlusion stacks (under tent floor darker than open shadow).

4. **Shade on water / object shadows on water**
   - `colour:` jetty-leg shadow on green shallows i04 (1110,690) #1b5a46 RGB(27,90,70) H161;
     plane shadow on deep water i04 (633,516) #012b3f H199 S0.98; wing shade patch i02 (850,545)
     #25363e.
   - `pattern:` shadow keeps the water's local hue, drops V ~x0.5, pushes S up; reads as a
     darker, richer version of the same water, displaced down-left (i04) by the sun vector.
   - `pbr:` water shadow = removal of sun sparkle + darkened in-scatter; no grey overlay.
   - `edges:` soft, wobbled by ripple; the plane also carries a *reflection* (red smear) distinct
     from its shadow.
   - `variation:` shallower water = greener shadow, deeper = navier; identical law to the
     unshadowed depth ramp.

5. **Sky gradient and its desaturation law**
   - `colour:` zenith-most i01 (1481,16) #77b1e3 RGB(119,177,227) S0.48; mid (400,20) #afcfeb;
     horizon (200,108) #d8e0e6 RGB(216,224,230) S0.06; cloud lit (930,60) #dce1e9; i02 sky
     (724,39) #eaecf0.
   - `pattern:` hue locked 205-216 top to bottom; the gradient is a saturation ramp 0.48→0.06,
     value nearly flat 0.87-0.94. Horizon band is tight (bottom ~15% of sky height).
   - `pbr:` emissive dome; clouds are soft-edged, only near the horizon in i01, small cumulus
     high in i02.
   - `edges:` sea-sky horizon is a clean 2-3 px value step (#d8e0e6 over #92b7d9), no glow halo.
   - `variation:` luma std 0.07 — the quietest zone in every frame; nothing else may be this flat.

6. **Aerial perspective — the distance law**
   - `colour:` sea column ideal-01 x30-320: y130-160 #92b7d9 (V0.85 S0.32) → y300-380 #4978a6
     (V0.65 S0.56) → y650-780 #2b5475 → y820-935 #204064 (V0.39 S0.68). Hue 206-211 throughout.
   - `pattern:` over ~50 m → ~20 km: V +0.46 toward sky value, S -0.36, hue Δ < 5 deg; texture
     amplitude (luma std) 0.19 → 0.026 — haze eats CONTRAST faster than it eats colour. The
     island itself at 700 m is barely hazed: lit cliff still V0.61 and warm (H39). So the fog
     ramp is gentle to ~1 km and does its work beyond.
   - `pbr:` fog colour IS the horizon sky colour (the far sea converges on #92b7d9 ≈ sky-at-
     horizon #9abfde); consistent with our fog-colour-is-distant-sky design.
   - `edges:` no bloom or glow on the island silhouette against sky.
   - `variation:` none by direction — same law left and right of frame.

7. **Saturation policy — water owns colour, red is the accent**
   - `colour:` cove mid-pool i02 mean #06465b S0.93; turquoise lit streak (765,742) #1b7894;
     shallows i04 (1300,580) #036666 S0.97; submerged rocks i04 (1430,346) #78cfa9; plane red
     i04 (750,433) #f82d31 S0.82 V0.97; rock/sand/sky all S≤0.25.
   - `pattern:` share of pixels with S>0.75: i04 = 54%, i02 = 36%, i01 = 22% — all of it water
     plus the plane. The saturation is achieved in the SOURCE colour (deep clean water), not by
     a grade push; the grade never drags rock or sky along.
   - `pbr:` deep water absorption ramp: green shallows H153-166 → teal H180-195 → navy H199-214,
     saturating as it deepens; foreground water (nearest 10 m, viewing angle steep) is the
     DARKEST water in i02 (#052a3f mean) — a deliberate dark-water vignette framing the bottom.
   - `edges:` hue bands of the depth ramp interleave like contours around submerged rock —
     aperiodic patches 2-10 m across, not smooth gradient alone.
   - `variation:` water saturation drops only where sparkle or foam overlays it.

8. **Highlight / clip policy**
   - `colour:` clip-adjacent whites: sand #f5ead5, foam/sparkle in i01 surf (507,874) #a9afa9
     rendered at V0.69 in shade of distance, jetty #e8d3b8, cloud #eaecf0. Cowl sheen on red
     plane i02 (832,487) #f09689 RGB(240,150,137) — a desaturated SALMON, not white.
   - `pattern:` V>0.9 pixel share: 8.9% (i01, mostly sky), 3.0% (i02), 4.8% (i04). Cliff lit
     never exceeds ~V0.82. Red never clips: its highlight path is hue-preserving desaturation.
   - `pbr:` implies low specular on rock/sand (no white pings), medium gloss on painted metal
     (broad soft sheen), high gloss only on water micro-facets.
   - `edges:` sparkle highlights are 1-3 px points; sand highlight is broad-area.
   - `variation:` clip is a privilege of small areas; any large surface at V>0.9 is off-model.

9. **Sea sparkle and near-field texture**
   - `colour:` sparkle lit i01 (62,436) #a2abb7; sparkle bright (60,480) #8497b0 on base
     #456783; near-sea dark trough (602,927) #07192c.
   - `pattern:` glitter path is directional (toward-sun side of frame, left half of i01);
     point/dash highlights ~0.5-2 m, aperiodic, density and amplitude decay with distance
     (luma std 0.19 bottom rows → 0.085 mid → 0.026 horizon).
   - `pbr:` micro-facet sun spec, roughness ~0.1-0.2 near the glitter axis; evidence: discrete
     saturated-to-white dashes, not a continuous sheen.
   - `edges:` sparkle sits ON TOP of the depth colour without lightening the base between dashes.
   - `variation:` amplitude also drops inside shadowed water (island lee, i01 bottom-right is
     the darkest sea in frame: #001f48 at (1500,920)).

10. **Edge & silhouette treatment (no outlines)**
    - `colour:` wet-sand band i02 (700,505) #91b59c RGB(145,181,156); foam collar i01 (375,770)
      #476478 against turquoise #002943; tree-base darks i01 (1128,391) #101a16 against lit
      rock #9c9382; water under jetty i02 (545,552) #45695a.
    - `pattern:` every material boundary is a 1-3 px VALUE event: bright band (wet sand ~1-2 m
      wide), dark band (crevice/contact shadow), or foam. No drawn dark contour lines, no rim
      light, no glow halos.
    - `pbr:` wet band = darker sand + sky reflection sheen (it reads lighter than water,
      greener than sand).
    - `edges:` self-descriptive; the treatment IS the feature.
    - `variation:` collar brightness tracks exposure to surf; wet band width tracks beach slope.

11. **Zone contrast regimes**
    - `colour:` n/a (statistical): i01 sky luma std 0.070 / sea 0.191 / island 0.151; i02 wall
      0.137 / water 0.117; i04 water 0.130.
    - `pattern:` ranking is always sky << water(cove) < rock < sea(open, near). p5-p95 luma
      spans: sky 0.69-0.92 (tight, high), rock 0.14-0.56, cove water 0.11-0.45.
    - `pbr:` n/a.
    - `edges:` zones meet at the horizon step and the waterline band.
    - `variation:` the loud zone moves: open-sea shots spend contrast on sparkle, the cove
      spends it on the wall's bedding; never on the sky.

12. **Canopy two-tone and hue spread (as a lighting behaviour)**
    - `colour:` lit crowns i01 (1120,250) #485331 H79 olive, (750,240) #515a38 H76; crown shade
      side (860,560) #1a2616 H105; deepest canopy shade (1128,391) #101a16 H156 — shade walks
      olive → green → blue-green as it darkens.
    - `pattern:` two-tone per crown (lit cap / dark base), crown size 3-8 m, aperiodic clusters.
    - `pbr:` foliage albedo est 0.10-0.25, rough ~0.8, slight translucent warmth on lit rims.
    - `edges:` crowns hold a dark contact line against rock; canopy silhouette against sky is
      crisp, no glow.
    - `variation:` hue spread across instances ~H60-110 lit; shade converges toward one dark
      blue-green regardless of instance hue — shade UNIFIES what light varies.

## Signature cues (ranked)

1. **Warm-cream light / hue-preserving warm shade near, steel-blue shade far.** Shadow on sand
   is umber (#534637), shadow on distant rock is #2f3b3e blue. Our renders have neither: cove
   wall shade samples H43-54 at S0.10-0.14 — desaturated grey, the one thing the reference never
   does. MISSING.
2. **Saturation lives in the water only** — deep saturated teal-to-navy ramp with a turquoise
   mid band (#1b7894), while rock/sand/sky stay S≤0.25. Our cove water is navy-only (no
   turquoise band, S0.75-1.0 V0.16-0.24 everywhere); our aerial ring is a uniform glowing cyan
   halo instead of pocketed surf shelf. PARTIAL/WRONG.
3. **Aerial perspective = lerp toward horizon-sky colour, hue pinned at ~208, texture contrast
   decaying 0.19→0.03.** Our aerial's VALUE ramp is close but texture is flat everywhere
   (std 0.02-0.04 near — no sparkle), so distance reads as vignette, not air. PARTIAL.
4. **Small-area clip policy**: only sand/foam/sparkle/cloud may exceed V0.9 (3-9% of frame);
   cliffs top out cream V0.6-0.8; the red never clips (salmon sheen #f09689). Our cove has 0.0%
   of pixels above V0.9 — no sunlight in the frame at all. MISSING.
5. **No outlines — edges are value events**: wet-sand band #91b59c, foam collars, crevice darks.
   Our renders have hard mesh silhouettes with none of these bands. MISSING.

## Delta vs current render (worst first)

Sampled from ue01-cove-from-water.png and ue02-island-from-sea.png (1920x1080).

1. **The cove frame contains no sunlight.** 0.0% of pixels exceed V0.9 (reference i02: 3.0%);
   the brightest thing found anywhere is #b1b0a0 at (1150,103). The wall reads mushroom-taupe
   (mean #5e5b53, its "lit" splotches #a09e8f H53 S0.11) with no warm cream anywhere — reference
   lit wall is #cfc1aa H37 with p95 luma 0.56 and std 0.137 vs our 0.092. The whole identity of
   the shot (sun raking a warm wall over turquoise water) is absent. The sun is high behind the
   rim and/or bearing 65 aims it out of the amphitheatre; the tunables also set
   `cove_fill_intensity: 0.0` against a code default of 90000 — the cove's bounce light is
   switched off in the very file that overrides code.
2. **Cove water has no turquoise band and no highlights.** Mean water #0f283d-#19344e, V0.16-0.31,
   nothing lighter than #597583; reference cove water spans green shallows #5f937c → turquoise
   #1b7894 → navy #001728, with lit sparkle streaks. Our depth ramp collapses straight to navy
   and the ripple overlay renders as pale blue-grey camo patches (H192-200 S0.29) rather than
   sun glitter.
3. **Shade colour is desaturated grey everywhere.** Cove wall shade #49483f/#535249 (S0.12);
   aerial cliff shade #3b3b3b (S0.00) and #303335. Reference: warm umber near (#685c52 H27),
   steel-blue far (#454950 H218), saturated navy in crevices (#031325 S0.92). This single hue
   decision is the largest painterly gap after the missing sun.
4. **Aerial sea is texture-flat.** Left-column luma std 0.02-0.04 at ALL distances vs reference
   0.19 near → 0.026 far. The value ramp itself is nearly right (V0.86→0.22 vs ref 0.85→0.39 —
   ours actually overshoots dark near the camera). No directional glitter path even though the
   shot was re-aimed for one.
5. **Turquoise ring reads as a uniform glowing halo, coast rocks as black blobs.** Ring LIT
   #539aa6 wrapping the whole island evenly; ref turquoise appears only in surf-shelf pockets
   (#7d7771 froth / #78cfa9 submerged rock) with foam breakup. Rock blobs sample #051429
   (V0.16) — unlit navy-black shapes; ref coast rocks are warm grey with foam collars.
6. **Sky is hueless and cloudless in the aerial.** Mean #ccdbe8 S0.12, zenith never reaches the
   reference's #77b1e3 S0.48; no cumulus (make_sky.py has the cloud machinery, none visible at
   this framing). The sky reads as fog, not sky.
7. **Canopy is one green.** #203b25/#162919, H124-131, S0.46 both samples — uniform mid-green
   with black shade; ref crowns spread H60-110 lit (olive-dominant #485331) and shade toward
   blue-green #101a16. The PerInstanceRandom hue lerp exists but its endpoints are both too
   green and too dark.
8. **No edge vocabulary.** No wet-sand band, no foam collar at the cliff foot, no crevice
   contact-darks; the beach in the cove is a ~2 px sliver sampling BLUE (#48545f at (80,600)) —
   the wet band that should read #91b59c green-cream is not there.
9. **The wall's white dapple is a one-frequency camo pattern** (TRAPS D1 tell): the lit/shade
   splotches on the cove wall run at a single ~2-6 m blob scale with uniform expression, and the
   green foliage discs float unanchored on it.

## Implementation plan

Ordered by visual leverage per unit effort. Every verification is a rendered-pixel measurement
(shot_stats-style or a stated crop + sample), never a readback.

1. **Sun into the cove + cove bounce restored (feature 1, 8)** — S.
   File: `scripts/unity_bridge/look_tunables.json`. The cove opens on bearing ~20
   (build_level.py comments); set `sun_bearing_override` ≈ 25-35 so the key rakes in through
   the mouth, `sun_elevation_override` 55-58 (reference shadow evidence 55-65; current 46 makes
   long shadows the references do not show, code default 64 flattens relief). Restore
   `cove_fill_intensity` to the code's 90000 (currently 0.0 — a live contradiction between the
   override file and the argued-for default). One change per cycle: bearing first.
   Verify: re-render ue01; demand >1.5% of pixels V>0.9 and a wall patch sampling H30-45,
   V>0.65 somewhere in the top half; tent-test shadow direction if the camp is in frame.

2. **Shade hue law (features 2, 3)** — S then M.
   S: `look_tunables.json` — skylight is a live capture so it IS the sky; the warm near-shade
   must come from the two fills. Keep `fill_color` [255,214,168]; raise `fill_intensity` until
   the cove wall's shaded beds sample H25-45 at V0.2-0.3 (reference #685c52 / #2d2b25), not grey.
   M: the far-cool half already comes free from the blue sky capture once the near-field is
   warmed — confirm rather than build. Verify: sample ue01 wall shade (expect warm umber) AND
   ue02 distant cliff shade (expect H190-220, e.g. near #454950). If ue02 shade stays neutral
   grey, the fog/skylight balance is eating the sky tint: raise zenith saturation (item 5).

3. **Cove water turquoise band + glitter (features 7, 9)** — M.
   File: `make_water_simple.py`. The depth ramp needs a three-stop authored ramp keyed to depth:
   0-1.5 m #8fb59c-ish green over sand, 1.5-6 m turquoise centred on #1b7894/#0c6f7e, >12 m navy
   #04303f falling to #001728, saturation RISING with depth (S0.35→0.95). Then a sun-glint term:
   specular dashes oriented to the sun vector, amplitude scaled by (1 - distance/D) so near-water
   luma std lands ~0.12-0.19 and horizon ~0.03 (matches ideal-01 decay). Keep the existing
   colour-ripple noise but re-tint it toward the local ramp colour instead of pale blue-grey
   (that pale overlay is delta item 2's camo).
   Verify: ue01 water column profile (x=400-1500): must show three hue stops (H150s, H185-195,
   H200-210) and V range 0.15-0.55; a 300px near crop must contain V>0.85 glint pixels.

4. **Per-shot grade re-centred on the reference numbers (features 8, 11)** — S.
   Files: `look_tunables.json`, `render_shots.py`. Global `saturation 1.2 / contrast 1.38`
   contradicts the reference: saturation there lives in source colours (water), and a global push
   drags rock and sky with it while the cove still measures 0% highlights — grade cannot create
   the missing sun (the render_shots comment history already proved gain cannot). After items
   1-3 land, re-fit: global saturation → ~1.05, contrast → ~1.1; per-shot targets: cove luma
   p5-p95 ≈ 0.11-0.45, wall std ≈ 0.13; aerial sky std ≤ 0.07.
   Verify: `python tools/shot_stats.py` bands + the zone-std table in this doc's section 11.

5. **Sky: saturated zenith, tight desaturating horizon, visible cumulus (feature 5)** — S/M.
   File: `make_sky.py`. Zenith constant (0.12,0.34,0.72) is close to #77b1e3's chroma but the
   rendered aerial sky means S0.12 — the horizon colour and fog wash dominate the visible band.
   Tighten the gradient ease so saturation 0.45+ survives to ~30 deg elevation; keep hue 207.
   Raise cloud band/threshold so 2-4 cumulus actually appear at the ue02 framing (the machinery
   exists, nothing shows). Verify: ue02 top-strip sample at (960,10) expects S≥0.30; count
   distinct cloud blobs ≥1 in the sky strip; horizon step stays clean (no halo, 2-3 px).

6. **Aerial-perspective rate fix (feature 6)** — S.
   Files: `look_tunables.json` (`fog_density`, `fog_start_m`), `make_sky.py` (fog colour is
   already the distant sky — correct design, keep). Reference: island at 700 m still V0.61 warm;
   haze does its work beyond ~1 km; near sea should NOT crush to #011a37 (ours overshoots dark).
   Push `fog_start_m` 350 → ~600-800 and retune density so the sea column matches the reference
   profile (V 0.39/0.46/0.51/0.65/0.76/0.85 at the six bands, S falling 0.68→0.32, hue 206-211).
   Verify: run the 6-row column profile on ue02 x30-320; all six V values within ±0.06 of ref.

7. **Turquoise ring → surf-shelf pockets; coast rocks lit (delta 5, features 7, 10)** — M.
   Files: `make_water_simple.py` (surf/foam gating), `make_materials.py` (M_Coast_Rock).
   Gate the shallow-turquoise term by the seabed-height texture so it appears in pockets and
   lee-side shelves (2-10 m aperiodic patches, ideal-04's #78cfa9 over #036666), not as a
   uniform 360-degree halo; keep the existing depth-gated foam but add the collar at rock
   contacts. M_Coast_Rock currently renders V0.16 navy-black: give it the limestone bedding
   albedo family (#9c9382 lit / #454950 shade) and confirm it receives the sun.
   Verify: ue02 crop of the shoreline: rocks sample V>0.4 warm on their sun side, ring shows
   broken patches with foam pixels V>0.85 between them.

8. **Edge vocabulary: wet-sand band + foam collar + contact darks (feature 10)** — M.
   Files: `make_materials.py` (wet band exists — retune), `make_water_simple.py` (foam),
   camera/framing already fixed in render_shots. Wet band target: 1-2 m wide, colour ≈ #91b59c
   (lighter than the water, greener than sand, a sheen band). Contact darks: the sky-visibility
   AO already exists in the limestone material — deepen it only in the bottom 0.5 m of wall-
   water and wall-sand contacts to ~x0.5.
   Verify: ue01 crop at the beach line: 3-band structure sand→wet→water with the wet band
   sampling H120-150 V0.6-0.75; cliff foot shows a darker contact line ≤4 px.

9. **Canopy hue spread + two-tone shade (feature 12)** — S.
   File: `add_bounce_and_canopy.py`. Move the PerInstanceRandom lerp endpoints from
   olive<->blue-green to the measured lit band: #515a38 (H76) ↔ #485331 (H79) with a wider
   value spread, and let the SHADE side converge to #101a16-#1a2616 (blue-green dark) via a
   normal-dot-sun two-tone term rather than uniform darkening.
   Verify: ue02 canopy crop: hue histogram spread ≥ 30 deg among lit crowns (H60-110), shade
   pixels cluster H100-160; no crown reads H124-131 mid-green flat.

10. **Red accent discipline (features 7, 8)** — S.
    File: `place_seaplane.py` / material post-pass on the 22 glTF materials. The paint must sit
    at #f82d31-class chroma in sun (S≥0.8, V≥0.9), darken hue-true to #490001 in shade, and its
    specular must desaturate toward salmon #f09689, never to white — clamp specular intensity /
    tint spec slightly warm.
    Verify: ue02/ue01 crop of the plane: max-V pixel on the fuselage stays S≥0.35; shade-side
    sample H355-5.

11. **Wall dapple de-camo (delta 9; supports feature 2)** — M/L.
    Files: `make_materials.py` + a NEW generated texture (the untapped lever): bake a
    2048x2048 tiling limestone detail albedo+normal via Python/PIL (bed-parallel streaks 0.3-1 m,
    pit clusters, tone noise at 3 octaves — recipe: layered ridged noise stretched 8:1 along
    bedding, quantised into the BeddingTable's per-bed Tone), import like the seabed EXR, and
    multiply under the bedding LUT. This replaces the single-frequency lit-splotch read with
    multi-scale structure so the sun/shade split (item 1) has something real to reveal.
    Verify: ue01 wall crop at 3 scales (full, 1/4, 1/16): feature energy present at each scale;
    no repeated blob period; wall luma std ≈ 0.13-0.14.

12. **Zone-contrast gate (feature 11)** — S, same commit as item 4 per house rule.
    File: `tools/shot_stats.py` (Unity side) or a bridge-side stats script: add per-zone luma
    std + V>0.9 share + shade-hue checks (sky ≤0.08; cove wall 0.11-0.16; near-sea 0.15-0.20
    aerial; V>0.9 share 1-9%; shade grey-guard: shaded-rock samples must not sit at S<0.08).
    Verify: the gate itself failing on today's renders and passing after items 1-6.

### Current settings that CONTRADICT the reference rules

- `look_tunables.json: cove_fill_intensity 0.0` vs code default 90000 — the cove bounce is off.
- `sun_elevation_override 46` — reference shadows say 55-65.
- `sun_bearing_override 65` — lights the outside of an amphitheatre that opens on ~20; the cove
  interior never sees the key.
- `saturation 1.2, contrast 1.38` global — reference saturates only water; global push is the
  wrong lever and still leaves the cove with zero highlight pixels.
- `fog_start_m 350` — hazes the island itself at 700-800 m where the reference keeps it warm
  and V0.61; the reference haze works beyond ~1 km.
- Water ripple overlay tinted pale blue-grey — reference glitter is white-on-dark and the ripple
  colour should come from the local depth ramp.
- M_Coast_Rock effectively unlit (V0.16 blobs) — violates the "is one object mysteriously the
  wrong brightness" grading rule already in CLAUDE.md.
