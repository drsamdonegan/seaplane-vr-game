# Open & deep water

All samples below are real pixels read with PIL from
`docs/reference/ideal/ideal-01-island-from-sea.png` (aerial, 1672x941) and
`ideal-02-cove-from-water.png` (cove, 1672x941). Scale calibration: the island spans
roughly x=250..1520 in the aerial (~1270 px for ~500 m, so ~0.4 m/px at island distance);
the seaplane in the cove shot spans ~250 px for a 12 m wingspan (~0.05 m/px at plane
distance). Statistics (percentiles, FFTs, blob counts) were computed with numpy/scipy on
the stated windows.

## What the reference actually shows

The open sea is genuinely dark — not "dark blue", dark. The cleanest window of deep water
in the aerial, right of the island and clear of any glitter (window 1480,600–1672,941),
has a median of RGB(0,35,79) with a 5th percentile of RGB(0,22,49) and a luma median of
31/255. The nearest water at frame bottom drops to #001b42 (1350,900), and the water in
the shadow of the NE sea cliff is the darkest thing in the whole frame at #001028
(1450,650) — R is pinned at zero across essentially all deep water. Critically, the
darkness is *directional*: this dark side of the sea carries **zero** sparkle (fraction of
pixels above luma 140 in that window: 0.00%). Everything bright the sea does happens in a
sun-glitter corridor on the west side of the frame, and outside that corridor the surface
is a smooth, slightly grained near-black with faint horizontal chop striations. "Clear and
deep are dark away from the island" is exactly what the pixels say — and dark away from
the *sun path* too.

The glitter corridor is the single most charismatic thing in the frame. In the western
third (columns 0–300, rows 600–941) 8–15% of pixels exceed luma 160, falling to 2% by
x≈250 in the mid-field and to a flat 0.00% east of frame centre. The glints themselves are
tiny and neutral-white: median blob size 3 px (~1–1.5 m), 90th percentile 18 px, with p95
sparkle colour RGB(199,199,208) and peaks to 241 — white, not blue. They are *clustered*,
not uniform: FFT of the near-field glitter gives a dominant clump wavelength of 57–80 px
(~25–30 m), diagonal lanes running upper-left to lower-right — glitter riding wave groups.
Between the sun side and the dark side there is no hard seam; the base water itself also
lifts and blues toward the sun (base median RGB(9,58,100) in the corridor vs RGB(0,35,79)
opposite) because more sky and sun is being scattered back there.

Vertically, the sea runs a strict three-act gradient. At the horizon line there is a thin
pale sheen — #dae2e7 at (150,110) on the sun side, cooler #93b8df at (1640,95) opposite —
only ~30–40 px tall. Below it the sea *saturates* before it darkens: by y=300 the right
side is a full azure #015aa5 RGB(1,90,165), the most saturated blue in the frame, then
value falls steadily — #044e8f at y=500, #02467d at y=650, #002556 at y=930 — while hue
barely moves. So the recipe is: white sheen line, then an azure band where reflected sky
dominates at grazing angles, then progressively darker, slightly greyer cobalt as the view
angle steepens and the water's own (near-black) body takes over. The shelf break, where it
is visible on the SW side, is *sharp*: a transect at y=880 holds indigo RGB(0,34–45,73–88)
until x=345 and is teal RGB(1,67,87) by x=360 — the whole indigo-to-teal step happens in
~15 px, call it 5–8 m of water, and the teal collar then runs only a few tens of metres to
the surf. It is a drawn line, not a wash. In the cove shot the same physics reads at close
range: the deep basin forgrounds at #011d2d–#033554 (note G≈1.5×R+ and well above the open
sea's G/B ratio — the pool keeps a teal cast in its darks), ripples are expressed almost
entirely as *colour modulation* between trough #002436 and lit face #0b5676 with almost no
white glint (only 1% of foreground pixels above luma 140), at a foreground wavelength of
~60 px (~1–2 m).

## Constituent features

1. **Deep open-sea body (cobalt to near-black)** — the base colour of all water deeper
   than the shelf; R channel effectively zero, and it darkens with view steepness and
   distance from the sun path.
   `colour:` #00234f RGB(0,35,79) median of window (1480,600)-(1672,941); #002350
   RGB(0,35,80) at (1500,800); #001b42 RGB(0,27,66) at (1350,900); #013a6b RGB(1,58,107)
   at (1620,600); corridor-side base #093a64 RGB(9,58,100) median of (0,650)-(300,941)
   dark pixels.
   `pattern:` continuous field; brightness varies at two scales — the ~25–30 m wave-group
   scale (weak) and the whole-frame sun-side/far-side gradient. Aperiodic, low contrast:
   luma p5–p75 of the clean window is 19–38.
   `pbr:` albedo essentially black (linear ~0.005–0.02, blue-weighted) — evidence: R=0
   and total luma 31 despite full sun; what blue there is arrives as reflected sky, shown
   by the fact that brightness tracks view angle (azure at grazing, black looking down),
   not sun exposure. Roughness low but nonzero (~0.02–0.08): glints are pinpoint (3 px)
   where they exist, meaning a tight specular lobe, yet the dark side still gathers a
   faint sheen. Specular = water F0 (0.02), full strength. Opacity 1 at these depths.
   `edges:` meets the shelf teal in a 5–8 m hard step (feature 6); meets the horizon via
   the azure band (feature 5); under cliffs it deepens into near-black shadow water
   (feature 7) with no boundary line.
   `variation:` +RGB(9,23,21) lift toward the sun corridor; −20 luma into cliff shadow;
   essentially none with position otherwise — no mottle, no patchiness.

2. **Sun-glitter corridor (two-scale sparkle field)** — pinpoint white glints confined to
   the sun-path side of the sea, clustered into diagonal wave-group lanes.
   `colour:` glint p95 #c7c7d0 RGB(199,199,208) (window (0,650)-(300,941)); peaks 241+
   pure white; base between glints #08487a RGB(8,72,122) at (200,600), #073f6f RGB(7,63,111)
   at (250,850).
   `pattern:` coverage 15.3% (luma>160) in columns 0–100 falling to 2.2% at x=200–300 and
   0.00% beyond frame centre — a corridor perhaps 150–250 m wide aligned with the sun
   azimuth. Cell scale: median glint 3 px ≈ 1–1.5 m, p90 18 px; 1067 discrete blobs in a
   300×291 px window. Clump scale: FFT dominant wavelength 57–80 px ≈ 25–30 m, lanes at
   ~45° on screen. Aperiodic at both scales.
   `pbr:` these are specular sun images off wave facets: micro-facets at the sun-mirror
   angle. Neutral colour = sun colour, not water. Implies roughness low (tight cells) and
   a facet-slope distribution wide enough that ~8–15% of surface within the corridor hits
   the mirror condition. No bloom halo — cells are hard-edged at 1–2 px.
   `edges:` corridor fades over ~100–150 m of sea; no hard boundary. Glitter density also
   decays with distance toward the horizon (far-right window frac>160 is 0.06%).
   `variation:` density varies with sun alignment (cos-power falloff), clumped by the
   wave-group field; individual glints vary 1–20 px in size, brightest nearest the direct
   sun line.

3. **Wind-chop texture (anisotropic, 8–10 m)** — the fine surface grain of the open sea,
   visible as horizontal striations on the dark side and as glitter carriers on the sun
   side.
   `colour:` modulates the base ±10–20 luma: dark striation #01152f RGB(1,21,47) at
   (1410,650) vs neighbouring #0a3155 RGB(10,49,85) at (1370,650).
   `pattern:` mid-field FFT radial peak 20–23 px ≈ 8–10 m wavelength; strongly anisotropic
   — frequency energy concentrated at 90–120° in freq-space (3.1× mean in the right-deep
   window), i.e. crest lines run near-horizontal on screen, foreshortened by the grazing
   view. Aperiodic, multi-octave (spectrum is broad, not a single spike).
   `pbr:` reads as normal perturbation only — no albedo change, no foam at this sea
   state. Slope amplitude small: no sky-facing/back-facing colour split visible except at
   the ±15 luma level.
   `edges:` continuous everywhere; amplitude visually flattens toward the horizon
   (distance de-texturing — by y≈300 the sea is a smooth gradient).
   `variation:` orientation is globally consistent (one wind direction); amplitude is
   modulated by the wave-group field (feature 4).

4. **Wave-group / swell lanes (25–30 m)** — the long-scale clumping that organises chop
   and glitter into diagonal lanes; the thing that stops the sea reading as one frequency.
   `colour:` expressed through glitter density and ±10 luma base modulation, e.g. lane
   #355f8e RGB(53,95,142) at (100,400) vs gap #08487a RGB(8,72,122) at (200,600).
   `pattern:` FFT dominant blob 57–80 px ≈ 25–30 m in the near field, oriented ~45° to the
   chop; aperiodic, elongated cells (lanes several times longer than wide).
   `pbr:` pure geometry/statistics — it modulates glitter probability and micro-roughness,
   not material.
   `edges:` soft, tens of metres.
   `variation:` lane spacing wanders 20–40 m; contrast strongest in the glitter corridor,
   nearly invisible on the dark side (only the faint striations remain).

5. **Horizon sheen and azure band** — a thin white-blue sheen line at the horizon, then a
   saturated azure belt before the water darkens.
   `colour:` sheen at (150,110) #dae2e7 RGB(218,226,231) sun side, (1640,95) #93b8df
   RGB(147,184,223) far side; azure belt (1640,300) #015aa5 RGB(1,90,165) and (1640,250)
   #126eb5 RGB(18,110,181); mid-transition (1640,150) #438ccd RGB(67,140,205).
   `pattern:` horizontal bands. Sheen ~30–40 px tall (a few hundred m of sea at that
   grazing angle); azure belt occupies y≈150–400; the fade from azure to deep cobalt runs
   y≈400–650 — a long, smooth, monotonic gradient. Left/right asymmetry: the whole
   gradient is ~40 luma brighter and warmer on the sun side.
   `pbr:` this is Fresnel: at grazing incidence reflectance→1 so the sea shows sky+haze
   (the sheen), then a mix of saturated sky-blue reflection and water body (azure), then
   mostly body colour. Evidence: hue tracks the sky dome exactly at the top and the water
   base at the bottom; the azure belt is MORE saturated than either endpoint, which is
   reflected mid-elevation sky (deepest sky blue) at moderate Fresnel weight.
   `edges:` the actual horizon line is soft — sky #dde8f1 above meets sheen #dae2e7 below
   with almost no step on the sun side, a small step (~20 luma) on the far side.
   `variation:` entire gradient shifts with azimuth relative to sun; no local texture
   until y≈400 where chop striations begin to resolve.

6. **Shelf drop-off line (teal to indigo step)** — where the seabed shelf ends, the water
   colour steps, hard.
   `colour:` transect y=880: indigo side #002249 RGB(0,34,73) at x=315, #002d4e
   RGB(0,45,78) at x=345; teal side #014357 RGB(1,67,87) at x=360, #02465d RGB(2,70,93)
   at x=375, #025367 RGB(2,83,103) at x=420 (shallowing toward surf).
   `pattern:` a contour-following line; the full transition occurs in ~15 px ≈ 5–8 m. The
   teal collar between line and surf is narrow — 40–80 px ≈ 15–60 m depending on shelf
   width. On the NE side the collar is nearly absent (cliff drops straight into deep).
   `pbr:` transmission/absorption effect, not a material edge: teal = seabed bounce
   through 3–10 m of water, indigo = no bounce. G channel carries the signal (34→67 across
   the line while R and B barely move).
   `edges:` hard against the deep; the shallow side grades smoothly on into surf
   turquoise. No foam or brightness artefact ON the line itself — it is purely a colour
   step.
   `variation:` line position follows the isobath so it meanders with the coast; step
   size varies with sun exposure (softer, greener in shadowed inlets).

7. **Cliff-shadow near-black water** — deep water inside cliff shadows goes darker than
   any open sea, with visible chop striations but no colour.
   `colour:` #001028 RGB(0,16,40) at (1450,650); #01132c RGB(1,19,44) at (1430,650);
   #01152f RGB(1,21,47) at (1410,650); compare open-sea floor of RGB(0,22,49) p5 — the
   shadow water sits below the open sea's 5th percentile.
   `pattern:` fills the NE inlet and hugs the cliff base for ~50–100 m; boundary follows
   the shadow line, soft over ~10–20 px.
   `pbr:` the sky-reflection term is what is being removed: shadowed water loses direct
   sun AND much of its visible sky dome (occluded by the cliff), so both specular
   contributions collapse and only the near-black body remains. Chop still modulates it
   (±15 luma), so the surface is alive but colourless.
   `edges:` grades to normal deep over the shadow penumbra; meets the cliff base with
   scattered white surf streaks (other analyst's element).
   `variation:` darkness scales with how much sky the point can see — deepest right under
   the overhang.

8. **Cove deep-basin ramp and colour-modulated ripple** — the pool's version of "deep":
   teal-tinted darks, depth-graded, with ripples drawn in colour rather than sparkle.
   `colour:` deep fg #011d2d RGB(1,29,45) at (1200,900), #012c45 RGB(1,44,69) at
   (1500,880), #033554 RGB(3,53,84) at (800,920); mid ramp #01495c RGB(1,73,92) at
   (1000,635), #013248 RGB(1,50,72) at (1000,710); ripple trough #002436 RGB(0,36,54) at
   (1000,810) vs lit face #0b5676 RGB(11,86,118) at (1000,835).
   `pattern:` a smooth depth ramp from turquoise (#097381 at (1000,560)) down the frame,
   modulated by ripple bands at ~60 px foreground ≈ 1–2 m wavelength, aperiodic,
   broadly oriented with the wind fetch across the pool.
   `pbr:` almost no specular event: only 1.0% of foreground pixels exceed luma 140 and
   0.5% exceed 180 (small glint clusters near the camera). The ripple contrast is
   transmission modulation — tilted faces show more/less of the deep column — so it lives
   in base colour, ±(10,50,64) RGB about the local mean. G stays ≥1.5×R everywhere: the
   basin darks are teal-leaning, never the open sea's pure navy.
   `edges:` meets the turquoise shallow smoothly (the pool shelf is gentler than the open
   sea drop-off); meets the cliff shadow on the right edge by simply losing its G lift
   (#082230 at (1400,520)).
   `variation:` ripple amplitude largest in mid-frame fetch, calmer near the beach;
   wavelength shortens toward the camera (perspective) — in world units it is roughly
   constant 1–2 m.

## Signature cues

Ranked. The render's status is noted per cue.

1. **Zero-R near-black cobalt that stays dark and untextured away from the sun path.**
   Median RGB(0,35,79), p95 luma 53, sparkle coverage 0.00%. Our aerial render's near
   water is dark enough (RGB(1,27,57)) but its mid/far sea is milky (RGB(96,123,140) with
   luma p95 207 bottom-right) — LACKING: the dark side is currently the *bright* side.
2. **A confined, two-scale sun-glitter corridor** — 1–1.5 m white pinpoints clustered
   into 25–30 m diagonal lanes, 8–15% coverage inside the corridor, 0% outside. LACKING
   entirely: render frac>140 in the near-left water is 0.0000.
3. **The saturated azure belt under a thin horizon sheen** — sea more saturated at
   y≈250–400 (#015aa5) than anywhere else, sheen only ~35 px tall. LACKING: our fog wash
   turns the whole top half of the sea into #b6cfe1 haze; the azure never happens.
4. **The hard shelf drop-off line** — teal to indigo in 5–8 m, a drawn contour around the
   island. PARTIAL: the render has a turquoise collar but it blends over a wide soft
   band, plus a bright surf mottle that overwhelms the line.
5. **Cliff-shadow near-black inlets** (RGB 0,16,40) — water that loses its sky goes
   black. LACKING: render water shows no response to cliff shadow.

## Delta vs current render

Compared: `ue02-island-from-sea.png` (aerial) and `ue01-cove-from-water.png` (cove),
sampled the same way. Worst first.

1. **Fog wash destroys the entire far sea (aerial).** Render far band (300,150)-(1600,250)
   has median luma 203, median RGB(182,207,225), 98.8% of pixels above luma 140. The
   reference's corresponding region is a saturated azure, median RGB(15,107,179), luma 92.
   The reference horizon sheen is a ~35 px band; ours is 400+ px of milk. This single
   delta accounts for most of the open-sea mismatch.
2. **No sun-glitter corridor anywhere.** Reference: up to 15% white-pixel coverage, 1067
   discrete glints in one 300×291 window, peaks at luma 241. Render: 0.0000 above luma
   140 in the equivalent near-field window. The sea has no sun on it at all.
3. **Uniform fine mottle over the mid/near sea (aerial).** Bottom-right water is
   RGB(96,123,140) median with a 12 px single-frequency grain covering everything — it
   reads as foam-coloured static, is brighter than the reference's *surf*, and runs at
   exactly one frequency (the top grading-discipline tell). Reference deep water there:
   smooth RGB(0,35,79), no grain above luma 62.
4. **Cove pool is marbled with pale grey blotches (cove).** Blotch pixels sample
   #7e827e/#707777 (e.g. (1063,922), (1268,801)) — desaturated GREY, luma ~125 — at a
   107 px FFT scale with hard edges. The reference pool's brightest 5% is luma 83 and its
   ripples are blue-on-blue colour modulation (#002436 vs #0b5676). Ours reads as plastic
   marbling; frac>140 should be ~0.01 and the modulation should carry teal, not grey.
5. **Deep base colour: right darkness, wrong hue balance.** Render cove deep RGB(1,27,50)
   vs reference RGB(1,44,69): G is 40% low — the reference's teal cast in the darks is
   missing, so our deep reads navy-ink instead of deep seawater. The open-sea base is
   closer (render (1,27,57) vs ref (0,35,79)) but shares the low-G lean.
6. **Left/right asymmetry and a visible polygonal seabed silhouette (aerial).** The left
   sea shows a huge angular darker region (the sea-floor mesh edge reading through the
   translucent sheet + fog boundary), e.g. RGB(21,64,107) at (150,700) against
   RGB(52,95,131) at (1750,700) mirrored position. The reference's asymmetry is a smooth
   sun-side lift, not a polygon.
7. **Shelf line too soft, collar too busy.** Reference steps RGB(0,34,73)→RGB(1,67,87) in
   ~15 px with a calm teal collar. Render blends over a wide band and fills the collar
   with high-contrast surf mottle right up to the drop-off.
8. **No cliff-shadow response.** Render inlet water is the same colour as open sea of the
   same depth; reference drops ~20 luma below the open-sea floor there.

## Implementation plan

All node work lands in `scripts/unity_bridge/make_water_simple.py` (rebuilt via its
runner), light/fog tunables in `scripts/unity_bridge/look_tunables.json` +
`build_level.py`, sky constants shared with `make_sky.py`. Textures are generated to disk
by Python/PIL and imported, exactly like the existing seabed EXR. Colour constants below
are given as reference sRGB; convert to linear (`(c/255)^2.2`) when setting
`LinearColor`s. Ordered by visual leverage per effort.

1. **Fog wash off the far sea** (delta 1, cue 3) — **S**.
   `look_tunables.json`: `fog_density` 0.0055 → ~0.0030, `fog_start_m` 350 → ~900; if the
   sky dome still needs the current haze, instead drop `fog_max_opacity` (make_sky.py,
   0.62) toward 0.35 for the height-fog the water sees. One knob per cycle.
   *Verify:* aerial crop (300,150)-(1600,250): median luma must fall from ~203 toward
   90–120 and median colour move from (182,207,225) toward (15,107,179). The sheen band
   above it should survive at ≤50 px tall.

2. **Kill the uniform bright mottle; make the dark side dark** (delta 3, cue 1) — **S/M**.
   The mottle is the two roughness Noise octaves (`swell` 0.155–0.265, `chop` ±0.014)
   spreading pale sky uniformly. In `make_water_simple.py`: (a) narrow `swell`
   `output_min/max` to ~0.10–0.17; (b) attenuate roughness variance with distance —
   multiply the noise contribution by `saturate(1 - dist/2000m)` off a `PixelDepth` or
   camera-distance node, so far water smooths to the plain Fresnel gradient like the
   reference's y<400 sea.
   *Verify:* aerial bottom-right window (1350,900)-(1900,1080): luma p95 must fall from
   207 to <70 and median RGB approach (0,35,79). Check the 12 px grain is gone in a 2x
   zoom crop.

3. **Sun-glitter corridor** (delta 2, cue 2) — **M**. New block in
   `make_water_simple.py` after the sky-reflection lerp:
   `align = pow(saturate(dot(reflect(-V, float3(0,0,1)), sunDir)), k≈200)` using a
   `ReflectionVectorWS` or CameraVector + sun direction constants read from
   `look_tunables.json` (sun bearing 65°, elevation 46°). Glint mask =
   `step(0.965, Noise_hf)` with Noise scale ≈ 0.7/m (cells 1–1.5 m, `levels` 1,
   turbulence on) **multiplied by** a wave-group Noise at ≈ 1/28 m (the 25–30 m lanes)
   remapped to 0.2–1.0, multiplied by `align`. Add as emissive white ×(2–4) — in a
   forward/no-SSR pipeline an authored analytic glitter is the honest equivalent of the
   sun's specular image. Keep total coverage ≈ 8–15% where `align`≈1, 0 elsewhere; both
   scale constants into `look_tunables.json`.
   *Verify:* aerial near-corridor window on the sun side: frac(luma>160) lands 5–15%,
   blob median ≤ 2–4 px (shot_stats-style count via PIL), and the opposite side stays at
   0.00%.

4. **Cove ripple: colour modulation, not grey marbling** (delta 4, feature 8) — **M**.
   In `make_water_simple.py`: the existing colour-ripple (`rip`, scale 0.0033) is the
   right mechanism at the wrong scale/target, and the grey blotches also take
   contributions from the caustic band and roughness patches. (a) shrink ripple scale to
   ~1.5–2 m wavelength (scale ≈ 0.0006 in the Noise node's units relative to the current
   3 m/0.0033 — derive from the existing calibration comment); (b) raise its amplitude
   slightly (±0.07) so trough/face read as #002436 vs #0b5676; (c) cap caustic-band
   brightness so no water pixel outside surf exceeds luma ~90 (ref fg p95 = 83); (d)
   confine the roughness `chop` octave amplitude inside the cove (depth < ~14 m) to
   ±0.006 so it cannot punch grey highlight blotches.
   *Verify:* cove render window (200,700)-(1800,1080): luma p95 ≤ 90, frac>140 ≤ 0.01,
   FFT radial peak moves from 107 px to 40–70 px at this framing; no neutral-grey pixels
   (max RGB spread of "bright" pixels must stay blue-weighted, B−R ≥ 25).

5. **Deep colour: restore the teal G component** (delta 5) — **S**.
   `deep` constant currently (0.028, 0.062, 0.112) linear. Raise G toward the reference
   ratio (ref deep sRGB (1,44,69) → linear ≈ (0.001, 0.026, 0.061); ref open sea
   (0,35,79) → ≈ (0.000, 0.017, 0.078)). Suggest bracketing G at 0.075 and 0.085 with R
   dropped to ~0.012: the ratio G/B ≈ 0.55–0.65 is what separates seawater from ink.
   One constant, two render bracket.
   *Verify:* sample 5 deep pixels each shot: G/B ratio in sRGB output should land
   0.5–0.65 (currently 0.47 cove / 0.47 aerial near); cove darks must hold G ≥ 1.5×R.

6. **Shelf drop-off as a drawn line** (delta 7, cue 4) — **S/M**.
   The 30 m depth-ramp scale (`depc`) is fine for the collar, but the teal→indigo edge
   needs steepening: insert a `SmoothStep` (or Power ≈ 2.5 on the saturated depth alpha)
   remapping depth 8 m→14 m to alpha 0.55→1.0, so the last half of the ramp happens in
   ~6 m of depth — matching the observed 5–8 m step. Constants to
   `look_tunables.json`.
   *Verify:* aerial SW transect (as sampled here, a horizontal line crossing the
   drop-off): G channel must step ≥25 within ≤20 px, with stable R,B; the collar between
   line and surf stays calm (no mottle after item 2).

7. **Authored chop normal texture — the untapped lever** (features 3, 4) — **M**.
   Generate with PIL/numpy to disk (deterministic seed) and import like the seabed EXR:
   a tiling 512×512 normal map, world-mapped at ~10 m tile: sum of 6–10 directional
   Gerstner-profile ripples clustered around one wind heading (±25°, anisotropic — the
   reference's 90–120° freq-energy concentration), amplitude spectrum ~1/k, plus a
   25–30 m modulation baked into a second 256×256 "group mask" texture that multiplies
   both normal strength and (later) glitter probability, giving the diagonal lanes.
   Wire as MP_NORMAL with strength faded by the same distance factor as item 2. This
   replaces "roughness noise pretending to be waves" with actual facet orientation and
   makes item 3's glitter physically anchored (facet-slope test instead of pure noise
   threshold).
   *Verify:* cove fg crop shows oriented 1–2 m ripples (FFT anisotropy ratio ≥ 2× along
   one axis); aerial mid-field shows 8–10 m striations that vanish by the azure band.

8. **Cliff-shadow water darkening** (delta 8, cue 5) — **M**.
   No SSR/GI exists to do this, so author it: the analytic sky-reflection term is what
   the cliff removes. Generate a small world-XY "sky openness" texture for the water
   (Python: for each texel, fraction of azimuth ring not blocked by island silhouette at
   ~30° elevation — the island outline already exists in the seabed EXR pipeline;
   256×256 over the island bounds). Multiply BOTH the `withsky` reflection alpha and the
   glitter term by it.
   *Verify:* aerial NE-inlet sample points: water within one cliff-height of the wall
   must render 15–25 luma below open sea of equal depth (target ≈ RGB(0,16,40)); no
   visible seam at the texture edge.

9. **Horizon sheen + azure belt tuning** (feature 5) — **S**, after items 1–2.
   With fog reduced, the analytic sky lerp already produces a grazing sheen; tune
   `skyhor` (0.44,0.62,0.86) and the Fresnel clamp so mid-grazing water hits the
   saturated azure ≈ #015aa5. Likely the Fresnel exponent needs raising (narrower
   grazing band) and `skyzen` needs more saturation (0.06,0.28,0.72) so the mid band
   reflects deep-sky blue. Keep the pale sheen ≤ ~0.5° of view height. Bracket, one
   constant per render.
   *Verify:* vertical transect at aerial x≈1750: must reproduce the reference shape —
   pale (>200 luma) only within ~40 px of horizon, a saturation MAXIMUM (S in HSV >
   0.85) around 20–30% down the sea, then monotonic darkening to ≤ RGB(0,40,86).

10. **Sun-side base lift** (feature 1 variation) — **S**, cosmetic, last.
    Add a small (+0.02 linear, blue-grey) term to the water body weighted by the same
    `align` lobe as item 3 at low power (k≈4), reproducing the corridor's base lift from
    RGB(0,35,79) to RGB(9,58,100).
    *Verify:* median of dark (non-glint) pixels on the sun side sits 15–25 luma above
    the far side in the aerial.

Known interactions: item 1 must land before 2/9 can be judged (fog currently masks
everything beyond ~600 m); item 7 changes what item 3's glitter should key off, so if 7
is scheduled, do 3 as its threshold test rather than as pure noise. Items 2, 4, 6 are
independent. Every new constant goes to `look_tunables.json`, seeds fixed, one causal
change per render cycle per the project's hard rules.
