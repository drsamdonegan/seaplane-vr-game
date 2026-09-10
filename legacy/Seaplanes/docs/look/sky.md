# Sky, clouds & haze

All colour samples below are real pixels read with PIL from the two reference frames
(`docs/reference/ideal/ideal-01-island-from-sea.png`, `ideal-02-cove-from-water.png`, both
1672x941) and the two current renders (`renders/unity_bridge/ue01-cove-from-water.png`,
`ue02-island-from-sea.png`, both 1920x1080). Coordinates are given for every sample.
Angular calibration: assuming ~60 deg horizontal FOV on the 1672 px frames, 1 px is about
0.036 deg.

## What the reference actually shows

The aerial frame gives the sky a thin strip — y=0 to a horizon near y=105-112, about 12% of
frame — and packs three separate systems into it. First, the gradient: the single most
shader-useful fact in either frame is that **the blue channel is constant across the entire
sky**. At the clean right edge, top-of-frame is (93,162,225) at (1640,2) and the haze band is
(145,181,222) at (1620,95): red climbs +52, green +19, blue moves 3 levels. The sky does not
change hue toward the horizon — it desaturates toward white at a fixed blue. Any gradient
authored as a hue shift (blue up top, cyan or warm grey at the bottom) will read wrong next to
this. The cove frame confirms the deep end: at ~35-45 deg elevation the sky is (110,170,215)
at (820,2) — a real cerulean, appreciably more saturated than anything the aerial's shallow
strip shows, so the zenith proper extrapolates to roughly (85-100, 155-170, 215-222).

Second, the haze. There is **no sea horizon line anywhere in the frame**. The luma profile
down the clean right side peaks at 185 around y=77-84 — notably *above* the geometric horizon
— then descends smoothly through (139,180,223) at y=108, (108,164,217) at y=120, reaching a
properly saturated sea (43,123,194) only ~70 px (2.5 deg) below the horizon. The milky veil is
a band roughly 35 px (~1.3 deg) tall above the horizon that bleeds an equal distance below it;
sky and sea meet inside it as a ramp, never as an edge. Saturation tells the same story:
0.28 at the haze peak, 0.56 at top of frame, 0.78 in open sea — the haze band is the
saturation minimum of the whole image.

Third, the sun side. Scanning y=4 from left to right: (167,196,226) at x=20 falling
monotonically to (99,165,223) at x=1580. Same at y=95: (220,228,230) left, (145,181,222)
right. Again red carries the change and blue barely moves — the left (sun-side) sky is
whitened, not yellowed. At its brightest the sun-side haze goes essentially neutral
(220,228,230 — green a hair over blue), which is as warm as this sky ever gets. There is no
visible disc and no localized glare, just a broad lateral wash a quarter-frame wide.

The clouds ride the haze. Cloud coverage measured by thresholding the sky band: 5-8% in the
top rows, rising to 58% at y=70-80 — a loose cumulus street hugging the top of the haze band,
with near-empty blue overhead. Shapes are wider than tall (2:1 to 4:1), cauliflower tops,
flat-ish bases that don't end so much as dissolve into the veil. Crucially, the whites never
reach 255: the brightest core sampled in either frame is (243,244,243). Shading inside a
cloud is not grey — the underside of the (930,*) cloud runs (240,240,240) at top through
(209,218,231) to (183,207,229) at the base: it *desaturates toward the sky blue behind it*,
a cool scatter, not a soot shadow. Top edges are crisp — the cove-shot cloud goes from sky
(128,173,215) to core (237,237,242) in 4 px (~0.15 deg) — while bases take 10-20 px to
let go. This top-crisp/base-soft asymmetry is what makes them read as cumulus instead of
noise blobs.

## Constituent features

1. **Zenith-to-horizon gradient (constant-blue desaturation ramp)** — the base sky, a
   two-stop ramp that whitens toward the horizon at fixed blue.
   `colour:` zenith-most visible #6eaad7 (110,170,215) at ideal-02 (820,2); mid
   #77b0db (119,176,219) at ideal-02 (820,30); aerial top #5da5df→ sampled #63a5df
   (99,165,223) at ideal-01 (1580,4); low sky #8ab4e0-ish (138,182,225) at ideal-01
   (1640,60); pre-haze #96bbe1 (150,187,225) at ideal-01 (1500,100).
   `pattern:` smooth vertical ramp; on-screen the full run is ~110 px (aerial) but it maps to
   ~0-40+ deg of elevation; no banding visible at 8-bit (dithered by grain/cloud).
   `pbr:` emissive/unlit — no lighting response. Opacity 1. The evidence for "unlit": no
   vignette or shading interacts with it, and the island's shadow state doesn't touch it.
   `edges:` meets the haze band by simple continuation (same blue, rising R/G); occluded by
   cloud with alpha.
   `variation:` doubles as the lateral sun gradient (feature 3); otherwise perfectly smooth —
   any visible noise or stepping here is a defect.

2. **Horizon haze band (the veil that swallows the horizon)** — a milky, low-saturation band
   whose luma *peaks above the geometric horizon* and ramps down into the sea.
   `colour:` peak #a1bce0 avg (161,188,224) at ideal-01 (1630,78); mid-frame
   #bfd4e4 (191,212,228) at (820,95); sun-side #dce4e6 (220,228,230) at (20,95);
   crossing the horizon #8bb4df (139,180,223) at (1630,108); below it #6ca4d9
   (108,164,217) at (1630,120).
   `pattern:` horizontal band, ~35 px (~1.3 deg) above the horizon and bleeding ~25 px
   (~0.9 deg) below; brightness varies laterally with sun azimuth (see 3); vertical profile is
   a soft bump, not a step — max row-to-row luma change through the whole horizon region is
   ~2 levels/px.
   `pbr:` pure inscatter; reads as opacity-over-distance: opacity ~0.55-0.75 at the horizon
   (sea detail fully lost), falling to ~0 by 3 deg above and ~0.2 by 2.5 deg below. Evidence:
   the sea's sparkle texture visibly re-emerges ~40 px below the horizon.
   `edges:` none — this feature IS the edge treatment for sky/sea; also eats cloud bases
   (feature 7) and would eat any distant landform.
   `variation:` height and brightness rise toward the sun azimuth; on the far side it stays
   bluer ((145,181,222) vs (220,228,230)).

3. **Sun-side lateral glow** — a frame-wide horizontal gradient whitening the sky toward the
   sun's azimuth; no disc, no bloom, just scatter.
   `colour:` at y=4: #a7c4e2 (167,196,226) at (20,4) → #99c5ea (153,197,234) at (620,4) →
   #7ab7e8 (122,183,232) at (1100,4) → #63a5df (99,165,223) at (1580,4). At y=95 it spans
   (220,228,230)→(145,181,222).
   `pattern:` monotonic over ~55 deg of azimuth; strongest low (haze amplifies it), still
   ~R+68 at top of frame. Red carries the change; blue is flat — whitening, not yellowing.
   `pbr:` emissive gradient; the warmest sample (220,228,230) is neutral-warm at best, so the
   "warm sun glow" must stay within ~2% of neutral or it will read as sunset.
   `edges:` multiplies features 1 and 2; clouds toward the sun side also run brighter
   ((242,242,242) at (140,4) vs (195,208,227) at (1290,80)).
   `variation:` by azimuth only.

4. **Cumulus street at the haze line** — the main cloud population: a broken chain of
   flat-based puffs riding the top of the haze band, thinning to nothing overhead.
   `colour:` lit core #f0f0f0 (240,240,240) at ideal-01 (200,62); typical body #d5dee9
   (213,222,233) at (930,55); far/small cloud #c3d0e3 (195,208,227) at (1290,80); base
   melting into haze #b7cfe5 (183,207,229) at (930,87).
   `pattern:` coverage 5-8% overhead rising to ~58% at the band (measured by threshold
   R>200 & B-R<30 per row); sizes: large puffs 120-140 px (~4-5 deg) down to horizon
   cloudlets 10-25 px (~0.4-0.9 deg); if the street sits at 800-1500 m altitude that is
   roughly 0.4-1.2 km per large cloud. Spacing aperiodic and *clustered* — clumps of 3-6
   with real gaps, not evenly strewn (TRAPS D1: vary expression too — some clumps are dense
   cauliflower, others are stretched shreds).
   `pbr:` opacity: cores fully opaque (sky blue completely replaced), shreds and small
   cloudlets semi-transparent (their colour is a lerp toward the local sky). No specular, no
   rim glow. Albedo ceiling ~0.95 — nothing reaches 255 anywhere.
   `edges:` tops crisp (3-6 px ≈ 0.1-0.2 deg), sides mid, bases dissolve over 10-20 px into
   feature 2; the smallest horizon cloudlets are entirely soft.
   `variation:` size and contrast both fall with proximity to the horizon (further away):
   distant clouds are smaller, flatter, bluer (195,208,227 vs 240,240,240) — aerial
   perspective applies to the clouds themselves.

5. **Overhead scattered cumulus (cove sliver population)** — the few well-separated puffs
   seen at high elevation in the cove frame, floating over the rim.
   `colour:` core #f3f4f3 (243,244,243) at ideal-02 (770,45); body #e7e8eb (231,232,235) at
   (755,55); shaded flank #e3e6ec (227,230,236) at (760,70); thin shred #86bbe0 (134,187,224)
   at (935,65) — mostly sky showing through.
   `pattern:` 2-4 clouds in the visible sliver, 60-140 px (~2-5 deg) across, aspect ~2:1,
   isolated with wide blue gaps; one large mass clipped by the frame corner at (985,15).
   `pbr:` as feature 4 but higher contrast against the deeper blue: core-to-sky delta is
   ~115 luma here vs ~60 near the aerial horizon. Shreds are translucent (see the (935,65)
   sample — 80% sky).
   `edges:` crispest edges in either frame: (760,34) sky (128,173,215) → (760,38) cloud
   (237,237,242), a 4 px transition; undersides still soften over ~10 px.
   `variation:` each puff has one bright lobe and one soft tail — they are not radially
   symmetric stamps.

6. **Cloud internal shading (never-white whites, blue-grey bases)** — the tonal law inside
   every cloud.
   `colour:` top #f0f0f0 (240,240,240) at ideal-01 (930,35); mid #e3e6ec (227,230,236) at
   (930,43); lower body #d1dae7 (209,218,231) at (930,83); base #b6cee5 (182,206,229) at
   (930,91); cove base #a0c1db (160,193,219) at ideal-02 (760,78).
   `pattern:` vertical within each cloud: brightest at the top lobe, coolest at the base;
   total range inside one cloud ~58 luma levels; the base colour converges on the local haze
   colour, which is why bases vanish into the band.
   `pbr:` reads as single-scatter SSS: the shading is desaturation toward the backdrop blue
   rather than a neutral darkening (R drops 58, G drops 34, B drops 11 top→base). No hard
   shadow terminator anywhere — gradients only.
   `edges:` shading gradient runs top-to-base, aligned to gravity not to sun azimuth — at
   this scale the reference treats cloud shading as ambient, which is cheap for us: no sun
   vector needed inside the cloud shader.
   `variation:` contrast between top and base shrinks with distance (horizon cloudlets are
   almost flat).

7. **Cloud-base dissolve into haze** — the handoff zone where the street's undersides and
   the veil become one texture.
   `colour:` cloud base #b7cfe5 (183,207,229) at ideal-01 (930,87) vs haze two rows down
   #b9cfe6 (185,207,230) at (930,95) — within 2 levels, i.e. continuous; sun-side version
   #d4dfe9 (212,223,233) at (490,95).
   `pattern:` a ~15-25 px (~0.5-0.9 deg) tall zone along the entire street where cloud alpha
   and haze opacity cross-fade; below it no individual cloud is separable.
   `pbr:` effectively additive fog over cloud over sky; nothing here is opaque.
   `edges:` this zone kills every hard edge that touches it — including the island's own
   silhouette in a deeper shot, and the sea horizon.
   `variation:` sun side is brighter and taller; shadow side thinner and bluer.

8. **Aerial perspective on the sea (haze's downward half)** — the sea's climb back to
   saturation below the swallowed horizon, which the eye reads as part of the sky system.
   `colour:` at horizon #97c0e1 (151,192,225) at ideal-01 (700,118); -0.7 deg #79b0dc
   (121,176,220) at (1200,120); -2 deg #629ed2 (98,158,210) at (700,160); -2.5 deg #428dcd
   (66,141,205) at (1200,170); open sea reference #2b7bc2 (43,123,194) at (1630,174).
   `pattern:` exponential-looking recovery over ~70 px (~2.5 deg); sea sparkle/texture
   contrast recovers over the same distance.
   `pbr:` distance fog on a water surface: opacity ~0.6 at the horizon → ~0.05 at 2.5 deg
   below; the fog colour is the same family as feature 2 (blue held ~220+).
   `edges:` continuous with feature 2 across the horizon — the two must share one colour
   ramp or a line appears.
   `variation:` lateral sun gradient applies here too ((167,199,227) at (400,120) vs
   (121,176,220) at (1200,120)).

## Signature cues

Ranked. The render lacks the top three outright.

1. **A cumulus street clustered at the haze line, near-empty blue overhead** — coverage
   58% at the band vs 6% overhead, crisp tops, dissolving bases. *Missing entirely in the
   current render: zero clouds anywhere.*
2. **The horizon does not exist** — a milky band whose luma peaks ~1 deg above the geometric
   horizon and ramps 2.5 deg down into the sea; max gradient ~2 levels/px. *Current render
   partially has this (fog does swallow the line) but the band is lavender-grey, not the
   reference's held-blue white.*
3. **Constant-blue desaturation gradient with a real cerulean up top** — blue pinned at
   ~215-235 everywhere while R/G fall with elevation; (110,170,215) at 40 deg. *Current
   render's sky is (214,228,240) at top of frame — the blue is gone; the whole sky sits
   inside the haze's colour range.*
4. **Whitening toward the sun azimuth, never yellowing** — R+68 lateral sweep at constant
   blue, brightest haze nearly neutral. *Missing — current sky is laterally symmetric.*
5. **Never-white clouds shaded by desaturation** — cores 240-243, bases sliding to
   (183,207,229). *Unverifiable in render (no clouds), but the coded cloud colour
   (0.94,0.95,0.97 flat) has no internal shading, so it would fail this cue as coded.*

## Delta vs current render

Worst first, all sampled:

1. **ue01 (cove) shows no sky at all.** Top corners sample (71,67,60) and (87,84,77) —
   limestone. The reference cove frame reserves a top-centre notch (~x=600-1000, y=0-130)
   of deep-blue sky with 2-4 crisp cumulus; it is the only scale/depth release valve in the
   composition, and it also feeds the water's analytic sky reflection its proper colour.
   The framing (camera pitch in `render_shots.py`) or rim height keeps it out of frame.
2. **ue02 has zero clouds.** `make_sky.py` codes a Noise-thresholded cloud layer, but nothing
   survives to pixels: sky at (960,2)-(960,110) is a featureless ramp 214→212. Either the
   band/threshold kills coverage or fog/tonemap flattens the ~0.94-vs-gradient contrast to
   nothing. The reference's most identifying element is simply absent.
3. **The blue is gone from the whole sky.** ue02 top-of-frame (214,228,240) vs reference
   analogue (99-150,165-196,223-233). The render's entire sky band lives inside the
   reference's *haze* gamut. Diagnosis needed: the dome zenith is authored (0.12,0.34,0.72)
   linear which should render ~(94,158,219); something between dome and pixels (fog reaching
   the dome, SkyAtmosphere aerial perspective at the aerial camera's altitude, or the
   post-grade) is washing it. This must be fixed by measuring, one change per render.
4. **Haze colour is grey-lavender, not held-blue white.** ue02 horizon band (212,224,235) at
   (960,110): R-B gap is 23; reference mid-frame haze (191,212,228) has an R-B gap of 37
   with a visibly bluer cast, and reference blue sits 222-233 while R swings. The current
   `fog_inscattering_luminance` (0.50,0.56,0.66) is close in hue but the whole frame's sky
   sits at its colour — there is no separation between fog colour and sky colour.
5. **No sun-side lateral gradient.** ue02 y=30 reads (183,203,223) / (219,231,240) /
   (191,209,225) at x=60/960/1860 — symmetric edge falloff (a vignette or dome UV artifact),
   brightest in the *centre*. Reference is monotonic left-bright to right-blue.
6. **Haze-over-sea recovery is too slow and too grey.** ue02 at (960,200) — well below the
   horizon — is still (187,211,226), paler than the reference sea only 15 px under its
   horizon. The sea never regains the reference's saturated (43,123,194) family until far
   down the frame. Fog start 350 m / density 0.0055 over sea distance is over-veiling the
   mid ocean.

## Implementation plan

Ordered by visual leverage per effort. Files are under
`C:\Users\User\Desktop\seaplane-vr-game\scripts\unity_bridge\` unless noted. Every tunable
added goes through `look_tunables.json` (build_level) or a config block in `make_sky.py` —
no literals. One change per render cycle; verify by pixels.

1. **Diagnose and restore the blue gradient (features 1, 3 prerequisite) — S.**
   Before touching art: render ue02 with `fog_density` 0.0 (one-key change in
   `look_tunables.json`). Sample (960,2). If it returns ~(94,158,219) the wash is fog
   reaching the dome and the fix is fog-side (step 3); if still pale, bisect next against the
   SkyAtmosphere actor (aerial perspective at altitude) and the `render_shots.py` grade
   (contrast 1.38 lifts pale values; try grade-neutral). VERIFY: vertical profile at x=960,
   y=2..110 — top must land within 10 levels of (99,165,223)-(126,173,225) family and blue
   channel must stay in 220-240 while R/G fall.

2. **Authored cloud texture — the untapped lever (features 4, 5, 6, 7) — M.**
   Replace the Noise-node clouds in `make_sky.py` with a generated texture, exactly like the
   seabed EXR path. New generator (PIL, seeded RNG from config) writes
   `exports/unity/sky_clouds.png`, 2048x1024 RGB, equirect in dome direction space
   (U = azimuth/2pi, V = elevation 0..1 from horizon):
   - R = coverage alpha. Stamp 30-60 clusters: each cluster 3-9 overlapping discs with
     domain-warped fBm edges (2-3 octaves), flattened base (clamp the stamp's lower edge to
     a common cluster baseline), cauliflower top (small discs riding the upper contour).
     Cluster count, size, and density keyed to V: mean size and coverage peak at V≈0.06-0.12
     (the street), coverage ~6% above V≈0.4. Cluster placement Poisson-disc with *clumping*
     (pick 5-8 clump centres, scatter clusters around them) — aperiodic AND varied
     expression per TRAPS D1: per-cluster style parameter (dense cauliflower vs stretched
     shred, aspect 2:1-4:1).
   - G = internal shading field: 1.0 at each cluster's top contour falling to 0.0 at its
     baseline (gravity-aligned, per feature 6 — no sun vector needed).
   - Blur R asymmetrically before save: 1-2 px at cloud tops, 6-10 px at bases (build the
     top-crisp/base-soft law into the texture; at dome scale 2048 px/360 deg ≈ 5.7 px/deg,
     so 1-2 px ≈ the reference's 0.1-0.2 deg tops, 6-10 px ≈ the 10-20 px bases).
   In `M_Island_SkyDome`: view direction → atan2(x,y)/2pi and saturate(-z) → UV;
   sample texture; cloud colour = lerp(basecol, topcol, G) with
   topcol (0.88,0.90,0.92) linear-ish → renders ~(240,240,240), basecol chosen to render
   ~(183,207,229) i.e. converging on the haze colour; final = lerp(gradient, cloudcol, R).
   All stamp parameters (seed, counts, band centre/width, style mix) in a JSON block.
   VERIFY: ue02 crop (0,0,1920,220): per-row coverage by the R>200 & B-R<30 threshold must
   rise from <10% (top rows) to 40-60% just above the horizon; max sampled cloud value
   <= 245; edge scan across one cloud top <= 6 px; base of one cloud within 5 levels of the
   adjacent haze.

3. **Fog re-colour + max-opacity band (features 2, 8) — S.**
   `build_level.py`: set `fog_inscattering_luminance` toward the sampled mid-frame haze —
   target *rendered* (191,212,228) with blue held over 222; start from linear ~(0.52,0.63,
   0.78) and iterate by sampling, since grade sits downstream. Revisit `fog_start_m` /
   `fog_density` so the sea regains saturation ~2.5 deg below the horizon: target rendered
   (66-98,141-158,205-210) at the ue02 row 70-90 px below the horizon line, while the
   horizon row itself stays within 8 levels of the rows adjacent (no line). Keys already in
   `look_tunables.json`.
   VERIFY: luma profile down x=1600-1660 of ue02: single soft peak just above the geometric
   horizon, max row delta < 3 levels, sea at horizon+80 px saturation > 0.6.

4. **Sun-side lateral glow (feature 3) — S/M.**
   Two analytic, forward-safe pieces:
   (a) `build_level.py`: enable directional inscattering on the ExponentialHeightFog —
   `directional_inscattering_color` ~ sun_color at low intensity,
   `directional_inscattering_exponent` ~4-8 — this brightens the haze toward the sun azimuth.
   (b) `make_sky.py`: add to the dome a whitening term
   `glow = pow(saturate(dot(normalize(view.xy), sun_azimuth.xy)) , k) * (1 - elevation)` and
   lerp the gradient toward near-neutral (0.80,0.84,0.86) by glow*strength. Sun azimuth
   comes from the same tunables the light rig reads (bearing 65.0) — one source of truth.
   Clamp so the warmest rendered haze stays within R-B <= +2 of neutral (reference max is
   (220,228,230)).
   VERIFY: ue02 scan y=30 and y=95: monotonic R fall from sun side to far side, total R
   sweep 40-70 levels, blue flat within 12.
5. **Cloud aerial perspective (features 4-edge, 7) — S.**
   In the dome material, after step 2: lerp cloud colour toward the local gradient colour by
   `(1 - elevation)^p` (p≈2) so horizon cloudlets flatten toward (195,208,227) as sampled at
   (1290,80), and cores near the band never exceed the reference's ~213-227 there. One
   multiply-lerp, tunables `cloud_fade_power`, `cloud_fade_floor`.
   VERIFY: sample a low cloud vs a high cloud in ue02: low cloud core must be 30-50 luma
   below the high cloud core.

6. **Put the sky sliver back in the cove frame (feature 5 delivery) — S.**
   `render_shots.py`: raise the cove camera pitch (and/or widen vertical FOV) until sky
   occupies the top ~10-14% of frame above the rim notch, matching ideal-02's band
   (y=0..~130 of 941). No geometry change needed first — try pitch alone. If the rim
   forest wall still seals the notch, that is an IslandConfig/Unity item (L) — flag, don't
   silently absorb.
   VERIFY: ue01 top-centre crop (600,0,1400,220): >=15% of pixels with B>180 & B>R+40
   (sky), and at least two distinct cloud regions (threshold as in step 2) if the authored
   texture's street crosses the visible azimuth window.

7. **Zenith depth for the cove framing (feature 1 finish) — S.**
   After steps 1-3 land, re-tune the two dome stops against the *cove* shot, which looks
   higher up the gradient: target rendered (110,170,215) at the top of the ue01 sky sliver
   and (99-126,165-173,223-225) at ue02 top-of-frame. Adjust `zenith`/`horizon` constants
   and the 0.55 elevation power in `make_sky.py` (promote all three to the config block).
   VERIFY: both shots sampled in the same cycle; blue channel 215-235 at every sky sample
   point in both frames.

8. **Optional polish — cloud shading vs sun side (feature 6 refinement) — S.**
   Multiply the texture's G-shading lerp by the step-4 glow term so sun-side clouds render
   brighter ((242,242,242) at ideal-01 (140,4)) than far-side ones ((195,208,227) at
   (1290,80)). Skip if step 5's aerial fade already produces the asymmetry.
   VERIFY: compare cores of a sun-side vs far-side cloud at similar elevation in ue02;
   sun-side must be 20-45 luma brighter.

Verification tooling: all of the above checks are three-line PIL scripts; fold the stable
ones (blue-channel flatness across sky rows, no-horizon-line max-gradient check, cloud
coverage-by-row histogram) into `tools/shot_stats.py` in the same commit as the fix they
gate, per the project rule.
