# Cove pool water

Analyst element brief. References: `docs/reference/ideal/ideal-02-cove-from-water.png` (1672x941)
and `docs/reference/ideal/ideal-04-aerial-into-cove.png` (1672x941). Current renders:
`seaplane-vr-game/renders/unity_bridge/ue01-cove-from-water.png`, `ue02-island-from-sea.png`
(both 1920x1080). All colours below are sampled pixels (3x3 or 5x5 patch means), coords given.

Scale calibration: in ideal-04 the plane's red bounding box is x 587-836 (~240 px across the
wings) for a 12 m wingspan, so **~0.05 m/px** in the cove area of the aerial. In ideal-02 the red
bbox spans x 733-939 (206 px) → ~0.058 m/px at the plane's distance; foreground water is closer,
roughly 0.03-0.06 m/px depending on row.

## What the reference actually shows

The pool is not one blue — it is a five-stop ladder walked in about thirty metres, and the whole
frame's credibility hangs on the middle stops being GREEN. At the waterline the sand simply
continues: rgb(139,156,120) at (270,565) in ideal-02 is dry-sand albedo pulled toward olive by a
half-metre of water, and you can follow individual sand mottling two or three metres out. By
~1 m depth the water reads jade — rgb(83,144,118) at (285,585) — by mid-shelf it is a saturated
teal where green still equals or beats blue (rgb(13,119,117) at (500,620), rgb(21,140,138) at
(700,580)), and only past the shelf break does blue win: rgb(2,51,73) at (850,700), falling to a
near-black rgb(0,26,44) in the deepest foreground trough at (1400,900). The critical property is
that hue rotates through green on the way down; nothing in the ladder is grey, and nothing skips
from sand to navy.

On top of that ladder sits the ripple language, and it is a language of INTERLOCKING SINUOUS
BANDS, not of shapes. Bright bands are the sun/sky-facing slopes of long low ripples: they run
broadly horizontal in the cove frame (crests foreshortened by the near-water camera), wander,
fork into Y-junctions, and die into their neighbours — never closing into cells and never
repeating a spacing. Screen wavelength in the foreground is ~11 px (autocorrelation of an 80 px
strip at x 820-900 gives a 5.7 px half-wave), i.e. **0.3-0.7 m crest spacing**, with a second,
larger swell modulation at 3-6 m that groups the fine bands into lighter and darker fields. The
tonal move of a bright band is small and specific: it is LIGHTER and LESS SATURATED than its
trough — rgb(11,87,121) band vs rgb(0,45,65) trough at (1010,742)/(1010,756); rgb(47,136,134) vs
rgb(9,85,95) at (480,640)/(480,652) — because the band is showing reflected pale sky, not a
lighter water body. The same law holds in the aerial deep water: lit band rgb(68,88,108) at
(420,652) against rgb(1,57,100). Bands shift the colour TOWARD desaturated sky-blue-grey; they
do not paint white or cyan.

Over the deep half of the pool the sun scatters a field of true-white sparkles. I isolated 116
blobs above luma 690/765 in the ideal-02 foreground: median size **2 px** (≈5-10 cm — effectively
point sources), 90th percentile 6 px, and the largest are horizontal dashes (11x4 px at
(1146,831), 7x3 at (1170,927)) — crescents flattened along the ripple crests. They cluster
hard in the lower-right of the frame (the down-sun glitter axis) and sit ON band junctions; the
teal shallows carry almost none. In the aerial the same glitter forms a path in the lower-left
deep water (patch mean rgb(41,101,140) at (150,350) — the glitter zone reads two stops lighter
than adjacent deep water purely from accumulated micro-highlights).

Reflections are stylised in a very particular way. The red plane casts almost NO red into the
water: beneath the floats the surface goes to a broken dark-teal smudge — rgb(6,98,113) streaks
at (840,610) against surrounding rgb(0,85,104) — chopped into horizontal slivers by the ripples,
and in the aerial the plane's presence underwater is a huge soft plume barely 15% darker than
the water around it (rgb(0,47,85) at (700,610) vs rgb(0,52,92) at (600,700)), stretched two
plane-lengths down-sun. The only red the water carries is a razor-thin glint right at the hull
contact line: rgb(249,94,88) at (740,470) in ideal-04. The limestone wall likewise reflects only
as soft vertical pale-green streaks confined to a band within ~10-15 m of the wall base —
rgb(49,106,98) streak at (1620,640) over rgb(14,60,73) between-streaks at (1600,600) — the
khaki of the rock pulled into the water's own hue family. Everything reflected is darkened,
desaturated, and shredded horizontally; the water never behaves as a mirror.

## Constituent features

1. **Depth colour ladder (sand → jade → teal → blue → near-black)** — the vertical armature of
   the whole element; hue rotates through green with depth, saturation peaks mid-ladder,
   value falls monotonically.
   `colour:` #eadeca rgb(234,222,202) dry sand (250,520 i02); #8b9c78 rgb(139,156,120) 0.5 m
   (270,565 i02); #539076 rgb(83,144,118) ~1 m (285,585 i02); #0d7775 rgb(13,119,117) shelf teal
   (500,620 i02); #023349 rgb(2,51,73) deep (850,700 i02); #001a2c rgb(0,26,44) deepest trough
   (1400,900 i02). Aerial confirms the same ladder: #117e67 (1050,300), #024e77 (600,300),
   #014471 (350,500).
   `pattern:` smooth monotone ramp over ~0-12 m of depth; jade zone occupies roughly the first
   1.5 m, teal 1.5-5 m, blue 5-10 m, near-black >10 m/in-shadow. No banding, no steps; the ramp
   is warped locally by the ripple field (±1-2 m apparent depth).
   `pbr:` water body "albedo" (transmission colour) runs jade (0.10,0.45,0.38) to navy
   (0.005,0.10,0.17) linear-ish; the surface itself is near-zero albedo. Roughness very low
   (0.02-0.08) in the pool — evidence: discrete sparkle points, sharp band/trough distinction.
   Opacity: see feature 4. No SSS as such; the ladder IS the volumetric absorption made visible.
   `edges:` toward sand — fully transparent, ladder starts at the sand's own colour; toward the
   wall — jumps abruptly to deep (the wall is plumb, depth steps down at the rock, sampled
   emerald-to-dark transition at (1380,500)→(1300,505) happens inside ~2 m).
   `variation:` the jade/teal zone is wide off the beach (gentle slope) and pinched to a 1-3 m
   rim along the wall — the ladder's width tells you the seabed slope everywhere.

2. **Sinuous ripple bands** — interlocking bright bands over darker troughs, the pool's texture
   signature.
   `colour:` band #0b5779 rgb(11,87,121) / trough #002d41 rgb(0,45,65) (1010,742)/(1010,756)
   i02 deep; band #2f8886 rgb(47,136,134) / trough #09555f rgb(9,85,95) (480,640)/(480,652) i02
   teal zone; aerial deep band #44586c rgb(68,88,108) / trough #013964 rgb(1,57,100)
   (420,652)/(420,640). Band = trough shifted +25-40 luma and −30-50% saturation, hue nudged
   toward sky grey-blue.
   `pattern:` aperiodic sinuous bands, crest spacing 0.3-0.7 m (11 px screen wavelength in i02
   fg at ~0.04 m/px), band length 1-4 m before merging; Y-junctions and dead-ends, never closed
   cells; oriented broadly shore-parallel (wind/swell axis) but wandering ±30°; grouped by a
   3-6 m swell modulation into lighter and darker fields. Expression varies: in the glitter
   zone bands carry sparkles, in the teal zone they are soft, near the wall they stretch
   vertical (reflection shear).
   `pbr:` this is a NORMAL/reflection phenomenon, not albedo: bright band = slope catching
   low-elevation pale sky (horizon colour), trough = slope reflecting zenith/showing water body.
   Roughness stays low; the band contrast comes from reflected-ray elevation swinging across
   the sky gradient. Evidence: bands are desaturated (sky is grey-blue), and band brightness
   grows toward the horizon-facing camera side.
   `edges:` bands feather over 1-3 px (5-15 cm) — soft but legible; no hard posterised edges
   anywhere in either reference.
   `variation:` amplitude of the band contrast rises with fetch (strongest mid-pool), falls in
   the wind-shadowed shallows near the beach where the water goes almost glassy (c2_beachedge
   crop: bands nearly vanish inside ~5 m of sand).

3. **Sun sparkles / glitter path** — true-white point highlights riding band junctions.
   `colour:` #ffffff rgb(255,255,255) at (1290,922), (1144,830), (1120,750), (768,762) i02 —
   fully clipped white, no tint. Glitter-zone accumulation lifts patch mean to #29658c
   rgb(41,101,140) at (150,350) i04.
   `pattern:` 116 blobs in the i02 foreground band; median 2 px (point/5-10 cm), p90 6 px, max
   28 px; larger ones are horizontal dashes (11x4, 7x3) — crescents along crests. Strongly
   clustered down-sun (lower-right third of i02, lower-left of i04); density ~1 per 2-4 m² in
   the glitter axis, near zero elsewhere; they sit on the bright bands, never in troughs.
   `pbr:` pure specular sun-disc reflection off near-mirror facets: roughness locally ≤0.02,
   specular 1.0. Evidence: clipped white regardless of water colour beneath, tiny size, absence
   in shallows (surface calmer AND geometry-to-sun misaligned there).
   `edges:` 1 px falloff — hard little stars; the dashes have soft tips.
   `variation:` size and density both fall off away from the glitter axis; nothing periodic.

4. **Beach-edge transparency (sand under water)** — the clear-window zone that sells "you could
   wade in".
   `colour:` dry sand #eadeca (250,520 i02) → swash #dccdb7 rgb(220,205,183) (262,545) →
   submerged sand #8b9c78 rgb(139,156,120) (270,565) → #539076 (285,585) → #3d7d6b rgb(61,125,107)
   (310,615); warm sand flecks persist inside the green as far as ~(180,660) #2d8d7d.
   `pattern:` sand texture visibly continues 3-8 m past the waterline in i02; in the aerial the
   whole shelf (~20-30 m) shows the bottom. Tint law: multiply bottom albedo by increasing
   jade absorption; value drops ~8%/m, hue swings sand→olive→jade over the first 2 m.
   `pbr:` opacity near 0 at depth 0, ~0.5 by 2-3 m, ~0.95 by 8-10 m. Evidence: sand mottling
   contrast at (270,565) is ~60% of dry-sand contrast, gone by (380,690).
   `edges:` waterline itself is a soft 2-3 px darkened wet-sand line (#dccdb7 vs #eadeca), NO
   white foam collar anywhere in the pool — the water is dead calm at the sand.
   `variation:` window depth varies with bottom slope; over the rock shelf right of frame the
   window shows olive rock instead of sand (c2_right_shallow top).

5. **Caustic web over the shallows** — pale-green net of light on the bottom (read through the
   surface), the aerial shallows' dominant texture.
   `colour:` web strand over sand #61b289 rgb(97,178,137) (1460,620 i04); cell interior
   #1fa08d rgb(31,160,141) (1300,500 i04) and #147b66 rgb(20,123,102) (1430,545); deeper cell
   #0a7967 (1310,480).
   `pattern:` connected net: strands 0.2-0.4 m wide (4-8 px at 0.05 m/px) around cells 0.7-2 m
   across; aperiodic, slightly stretched along the swash direction; contrast strongest at
   0.5-2 m depth, dissolved by ~6 m. In i02 (grazing view) it is barely visible — this feature
   belongs to steep/aerial views.
   `pbr:` additive light on the BOTTOM (sand albedo locally ×1.3-1.6), seen through the water
   ladder; not a surface effect. Evidence: web brightness scales with bottom brightness (bright
   over sand, faint over seagrass).
   `edges:` strands feather ~1 px; the net fades with the same law as feature 4's opacity.
   `variation:` cell size grows slightly with depth; net orientation follows refracted ripple
   field, so it shares the ripple field's anisotropy.

6. **Seagrass/rock blotches under the shallows** — dark patches that give the clear water
   something to be clear OVER.
   `colour:` #1f170a rgb(31,23,10) (1240,260 i04); #302312 rgb(48,35,18) (1200,220 i04);
   viewed deeper they cool to #013b47 rgb(1,59,71) (1180,600 i04).
   `pattern:` irregular blobs 1-5 m across, clustered toward the channel and the rock toe,
   soft-edged (0.3-0.5 m feather from the water above), aperiodic, covering maybe 25-40% of
   the mid-shelf.
   `pbr:` bottom albedo 0.03-0.08, rough matte; they take the same jade tint law as sand does.
   `edges:` no outline; they simply darken the ladder locally.
   `variation:` density increases with depth until the ladder swallows them (~6-8 m).

7. **Wall reflection (near-wall green streaks + emerald rim)** — the wall enters the water as
   colour, not as an image.
   `colour:` streak #316a62 rgb(49,106,98) (1640,560 i02); between #0e3c49 rgb(14,60,73)
   (1600,600); khaki-tinted top of zone #445254 rgb(68,82,84) (1585,540); emerald shelf rim at
   the wall base #126760 rgb(18,103,96) (1480,505).
   `pattern:` vertical soft streaks 0.3-1 m wide, 2-6 m long, confined to a band ~10-15 m out
   from the wall base; they shimmy with the ripple field (horizontal shredding). The emerald
   rim is a 1-3 m wide bright band hugging the rock where the shelf is shallowest.
   `pbr:` reflection at grazing angles picking up wall albedo instead of sky; heavily
   roughness-blurred vertically (streak length >> width), desaturated toward the water hue.
   Evidence: streaks share the wall's khaki-green, elongate vertically, and never show bedding
   detail.
   `edges:` fades out over 3-5 m away from the wall; blends into ripple bands.
   `variation:` brighter below sunlit wall, darker below shadowed wall — it tracks the wall's
   own lighting.

8. **Plane reflection: dark plume + shredded smudge + red waterline glint** — how the hero
   object sits IN the water.
   `colour:` i02 smudge streaks #066271 rgb(6,98,113) (840,610) vs surround #005568
   rgb(0,85,104) (960,610); bright disturbed collar at floats #247675 rgb(36,118,117) (795,592);
   i04 plume #002f55 rgb(0,47,85) (700,610) vs neighbour #00345c rgb(0,52,92) (600,700); red
   glint #f95e58 rgb(249,94,88) (740,470 i04).
   `pattern:` (a) soft dark plume under/behind the hull, 1.5-2 plane-lengths (~18-25 m),
   10-20% darker than ambient water, elongated down-sun, edge feather 1-3 m; (b) near the
   floats, horizontal dark slivers 0.3-2 m long (mirror image shredded by ripples); (c) red
   confined to a ≤0.15 m glint line at the hull/float contact; (d) faint brighter collar
   immediately around the floats (disturbed water).
   `pbr:` the plume is occlusion of sky-reflection + shadow on the water column (not albedo);
   slivers are true reflection at near-grazing rows only; red glint is direct bounce at
   contact. Evidence: no red anywhere except the contact line; plume has no silhouette detail.
   `edges:` all soft; the glint is the only hard element.
   `variation:` plume direction follows sun azimuth; sliver density follows local ripple
   amplitude.

9. **Deep-water trough floor (near-black anchor)** — the darkest water pixels, which set the
   frame's contrast floor.
   `colour:` #001a2c rgb(0,26,44) (1400,900 i02); #002137 rgb(0,33,55) (1310,838); aerial
   darkest #002e3f rgb(0,46,63) (750,560 i04, in plume).
   `pattern:` lives in ripple troughs of the deepest third of the pool; each patch is band-
   shaped (feature 2's negative space).
   `pbr:` this is zenith-sky reflection over a fully absorbed water column: hue stays blue,
   never goes to pure black, value ~0.01-0.03 linear.
   `edges:` graded into bands per feature 2.
   `variation:` deepens toward the camera (steeper reflected rays see darker zenith sky).

## Signature cues (ranked)

1. **The green middle of the depth ladder.** Shallows where G ≥ B (jade #539076, teal #0d7775).
   Our render has NO pixel in the cove where green beats blue — the single loudest failure.
2. **Interlocking sinuous bands that are lighter AND less saturated than their troughs**, 0.3-
   0.7 m spacing under a 3-6 m swell grouping. Our render shows flat hard-edged polygons at one
   apparent scale — reads as posterised, not rippled.
3. **Transparency at the sand: the beach continues underwater** through an olive→jade tint for
   3-8 m. Our render cuts from beach to opaque navy in ~2 px.
4. **Clipped-white point sparkles clustered down-sun** on band junctions (median 2 px, dashes at
   most 11x4 px). Our render has zero pixels above luma 600 in the water.
5. **The plane sits IN the water**: soft dark plume + shredded smudge + one thin red glint, no
   mirror. Our render's plane floats on an undisturbed sheet.

## Delta vs current render

Sampled `ue01-cove-from-water.png` water region (y 620-1080): dominant clusters #01172d,
#0b253f, #051e36, #021b32, #173149 (all navy, 87% of area) and #425961 (pale grey shapes, 13%).
Worst first:

1. **Wrong colour family everywhere.** Every water pixel is blue-grey; the reference pool at
   matching positions is teal/jade (#0d7775, #539076). B > G across our entire cove; the
   reference shallow half has G ≥ B. The depth-scale comment in `make_water_simple.py` (30 m,
   flagged in-code as wrong for the 10 m pool) plus a shallow constant (0.20,0.76,0.70) that
   never survives to the render both implicate the ladder. The two-stop lerp also cannot make
   hue rotate through green — it can only fade between endpoints.
2. **Posterised ripple shapes.** The colour-ripple noise + grade produces hard-edged flat
   polygons (pale #425961 patches ~2-6 m) at ONE scale, with edges 1 px hard. Reference bands
   are 0.3-0.7 m, soft, sinuous, grouped by a larger swell. This is TRAPS grading-tell #1
   (one frequency) plus a value error (shapes are grey, not sky-shifted water).
3. **No beach-edge transparency.** ue01 shows a hard grey-pink strip (#4e5965 at (400,585))
   where the reference shows 3-8 m of submerged sand. Opacity floor 0.22 is too high AND the
   underwater sand isn't receiving a jade tint.
4. **Zero sparkles.** No white pixels in the water at all; the roughness-field approach spreads
   sky but cannot produce the sun-disc points the reference clusters down-sun.
5. **No plane reflection or plume.** The mooring wake disc/ring exists in-graph but reads as
   nothing at this camera; there is no dark plume, no shredded smudge, no red glint.
6. **No wall reflection band.** Water at the wall base is the same navy as mid-pool; reference
   has khaki-green streaks and an emerald rim.
7. **No caustic web / seabed life.** ue02's lagoon ring is one flat cyan (#4d9ba1 at
   (1430,760)); the aerial reference shelf is a #61b289 net over #1f170a blotches. Our shallow
   shelf has literally no interior structure.
8. **Aerial deep sea is fog-flattened** (#506f85 uniform at (1700,900)) — outside this element's
   scope but it removes the glitter path the reference uses to aim the eye at the island.

## Implementation plan

All node work in `C:\Users\User\Desktop\seaplane-vr-game\scripts\unity_bridge\make_water_simple.py`
unless stated; every new literal goes to `look_tunables.json`; textures are PIL-generated to
`exports\unity` and imported like the existing seabed EXR (deterministic seed from config). One
change per render; verify each with a crop and `shot_stats.py` where noted.

Ordered by visual leverage per effort:

1. **Depth colour ladder → 3-stop lerp with green middle** (feature 1) — **S/M**.
   In `make_water_simple.py` replace the shallow→deep 2-stop lerp with two chained lerps:
   `jade (0.10,0.45,0.38)` at depth alpha 0 → `teal (0.03,0.30,0.30)` at alpha ~0.35 →
   `deep (0.006,0.10,0.17)` at alpha 1 (linear values; tune to hit sRGB #539076 / #0d7775 /
   #023349 in the render). Set the depth divisor to 14.0 as the in-code comment already argues
   (the 30 m scale flattens the 10 m pool). Keep the ripple perturbation on the alpha.
   Verify: crop ue01 left third; sample 5 points walking out from the beach; require G ≥ B for
   the first two stops and monotone value fall; compare against the i02 ladder table above.

2. **Authored ripple-band texture replacing the colour noise** (features 2, 9) — **M**, the
   single biggest untapped lever (flat-shaded noise → authored texture).
   New PIL recipe in a small `gen_water_textures.py` (seeded from config): 1024x1024 tiling,
   value = two domain-warped band fields — octave A: sinusoidal bands wavelength 0.5 m with
   ±0.25 m domain warp (warp noise 3 m scale) so bands wander and fork; octave B: swell field
   3-6 m wavelength, amplitude 0.5, multiplying A's contrast. Tile at 24 m world size, sampled
   by the same world-XY UV chain the depth texture already uses. Use it twice:
   (a) drive the colour-ladder alpha perturbation (replace the `rip` Noise node, amplitude
   ±0.055 kept) and (b) LERP the water colour toward the horizon sky colour `(0.44,0.62,0.86)
   × 0.35` by `band_value × fresnel-ish grazing weight` — this is what makes bands lighter AND
   desaturated instead of painting grey polygons. Bilinear filter, mips ON (it is decoration,
   not data — the no-mips rule is for the depth texture only).
   Verify: crop ue01 (700,650)-(1150,941) against `c2_ripples_fg`; band edges must feather over
   ≥2 px, spacing must be visibly two-scaled; sample one band/trough pair and require the band
   to be higher-luma and lower-saturation, hue shifted toward sky.

3. **Beach-edge transparency + submerged-sand tint** (feature 4) — **S + S**.
   (a) In `make_water_simple.py`: opacity lerp floor 0.22 → 0.04, and make the opacity alpha
   `saturate(depth/8)` (slower ramp) so sand reads for the first metres. (b) In
   `make_materials.py` seabed blend: add a shallow-water tint — lerp seabed albedo toward
   jade multiply `(0.55,0.80,0.65)` by `saturate(depth/2.5)` using the same seabed height
   sample the wet band already uses. The two together produce the sand→olive→jade walk.
   Verify: crop ue01 shoreline; sand mottling must be visible ≥3 m past the waterline with an
   olive cast; sample at 1 m out and require hue between sand and jade (reference #8b9c78).

4. **Sun glitter: analytic sun-disc term + sparkle mask** (feature 3) — **M**.
   Forward-safe and analytic: `glint = pow(saturate(dot(ReflectionVectorWS, sunDir)), 1200)`
   (sun direction as constants from `build_level.py`'s sun rotation, written into the graph by
   the script) × a high-threshold sparkle mask (Noise scale ~0.5 m, threshold 0.93 — or a
   channel of the texture from item 2) × depth gate `saturate(depth/4)` so shallows stay
   sparkle-free. Add ×(3,3,3) to emissive so points clip to white through the grade.
   Verify: zoom crop of ue01 lower half down-sun side: expect 1-3 px white points clustered on
   one axis, none over the shallows; count blobs >600 luma — target order 50-150, median ≤3 px.

5. **Plane plume + shredded smudge + red glint** (feature 8) — **M**.
   Extend the existing mooring-wake section (it already has world-XY distance to the mooring
   point): (a) PLUME: elongated soft ellipse — distance in a frame stretched 2.2:1 along the
   sun azimuth, radius ~11 m, that MULTIPLIES the water colour by 0.85 (darkens) instead of
   adding foam; (b) SMUDGE: inside 6 m, multiply plume strength by the band texture (item 2) so
   the darkening shreds into horizontal slivers; (c) GLINT: ring at hull waterline radius
   (~2.5 m, width 0.3 m) adding `(0.9,0.15,0.1) × 0.5`, gated to the down-sun semicircle.
   Verify: ue01 crop around the plane vs `c2_plane_reflect`: dark broken slivers under floats,
   no red mirror image, faint red only at the contact line; sample the plume centre and require
   10-20% darker than same-depth water beside it.

6. **Caustic web texture on the depth band** (feature 5) — **M**.
   Replace the blob Noise `cau` with a generated Voronoi-EDGE texture (PIL: seeded points at
   ~1.2 m mean spacing on a 1024² tile covering 20 m; value = 1 − smoothstep of distance to
   nearest cell edge, strand width 0.3 m; domain-warp by 0.4 m so cells wobble). Keep the
   existing 0.5-7 m depth gate and pale colour, but raise colour to `(0.35,0.62,0.50)` and
   weight by bottom brightness proxy (1 − depth/7) so it is strongest over shallow sand.
   Verify: ue02 crop of the shelf vs `c4_shallow_ladder`: connected net, cells 0.7-2 m,
   strands ~0.3 m, gone by the shelf edge; no closed uniform blobs.

7. **Seabed blotch texture (seagrass/rock)** (feature 6) — **M** (in `make_materials.py`).
   PIL blotch mask: thresholded 2-octave value noise, blobs 1-5 m, coverage ~30%, feather
   0.4 m; multiply seabed albedo toward (0.06,0.05,0.02) where mask is high, gated to depth
   0.5-8 m. World-XY sampled, 40 m tile.
   Verify: ue02 shelf crop shows dark soft blotches with jade tint over them (they must read
   UNDER the water, i.e. cooler with depth — sample one shallow vs one deep blotch).

8. **Near-wall reflection band + emerald rim** (feature 7) — **M/L**.
   Cheapest honest approximation: a world-XY distance-to-wall mask. Generate with PIL from the
   island footprint already known to the exporter (same sidecar bounds as the seabed EXR): a
   signed-distance texture, band = `saturate(1 − d/12 m)`. In the water graph, lerp the SKY
   reflection colour toward wall-khaki `(0.30,0.34,0.26)` by `band × 0.6`, and add the emerald
   rim: `band² × (0.05,0.35,0.30) × saturate(1 − depth/3)`. The vertical streaking comes free
   from item 2's bands modulating the same term. L if the footprint SDF needs a new export from
   Unity (`IslandField` can emit it next geometry cycle); M if approximated from the seabed
   height texture (depth < 1 m near rock ≈ wall proximity — try this first).
   Verify: ue01 right edge vs `c2_right_shallow`: water within ~10 m of the wall must carry
   green-grey streaks and a 1-3 m emerald rim at the rock toe; mid-pool must be untouched.

9. **Wet swash line** (feature 4 edge) — **S** (in `make_materials.py`).
   The wet band exists; tune it to a 0.4-0.8 m strip darkening sand ×0.92 toward #dccdb7 —
   NO white foam in the pool: check the surf term's noise floor cannot paint the pool beach
   (its two-octave breakup should zero out in the wind-shadowed cove; if not, gate surf by
   distance-to-cove-mouth or drop `fn1` output_min).
   Verify: ue01 waterline: a darker damp line, zero white pixels along the pool sand.

10. **Glitter-path grading check** (feature 3 aerial) — **S** (in `render_shots.py` /
    `look_tunables.json`). After items 2+4 land, re-measure ue02: the deep-sea glitter side
    should read ~2 stops lighter than the off-axis side (reference rgb(41,101,140) vs
    rgb(1,68,113)). If fog flattens it, lower `fog_max_opacity` toward 0.55 for the aerial
    shot only.

Render-cycle discipline: items 1 and 3a are parameter edits and can share one cycle ONLY if
verified by different crops (ladder vs shoreline); everything else is one change per render.
After each, run the ue01/ue02 pair and diff the specific crop named above; keep
`shot_stats.py` palette match as the aggregate score but never as the sole gate — the picture
is the deliverable.
