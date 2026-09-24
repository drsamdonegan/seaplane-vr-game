# Ledge & undergrowth vegetation

Analyst read of `docs/reference/ideal/ideal-02-cove-from-water.png` and
`ideal-04-aerial-into-cove.png` (both 1672x941). All colours below are sampled from real
pixels (5x5 mean at the stated coordinate). Calibration used throughout: in ideal-02 the
seaplane spans ~240 px = 12 m (20 px/m at mid-cove); the wall runs from rim y~60 to
waterline y~470 = 410 px, taken as ~80 m, so ~5 px/m at wall depth.

## What the reference actually shows

The wall vegetation is not scattered on the wall — it is scattered on the *horizontal
structure of* the wall. Every green mass in ideal-02 sits either on a bedding tread (small
pines standing upright on a walkable ledge, trunk visible, crown clear of the rock behind)
or hangs in the shadow line directly under a ledge lip, where the tufts read as dark
mats squeezed into the seam. Zoom into (990,170)-(1200,340) and the mechanism is explicit:
a ~3 m pine at (1085,290) stands on a tread, a dark undergrowth mat runs horizontally away
from its base along the same tread, and the ledge above casts a hard occlusion shadow that
the mat lives inside. The orientation of the whole system is therefore horizontal — veg
forms broken, aperiodic dashes along bedding lines, never a uniform sprinkle across the
face. The dashes cluster: a colony of 3-8 tufts within ~5-10 m, then 15-30 m of bare rock.

The density gradient is strong and measurable. Masking foliage-coloured pixels
(G−(R+B)/2 > 8) over the ideal-02 wall and binning by tenth of wall height gives:
25.8% / 21.1% at the top two bands (the plateau canopy physically spilling over the rim,
crowns leaning out over the void), collapsing to 4-7% through the mid-wall, 3.2% at band
0.8-0.9 (the spray zone is nearly bare), then jumping back to 11.9% in the bottom band —
the talus/beach-fringe uptick. Blob statistics on the same mask: 307 blobs ≥12 px, median
equivalent diameter 7.7 px ≈ **1.5 m**, p90 ≈ **4 m**, largest connected mass 113 px ≈
**22 m** (the rim spill, where crowns merge). So: many small tufts, few large bushes, one
giant connected fringe at the top.

Colour is doing two different jobs on the two sides of the cove. On the shadowed right
wall the ledge pines are almost achromatic — RGB(39,49,42) at median, a desaturated
green-grey with a *blue-grey skylight lift* (B within 3-8 of G), darker than the shaded
rock behind them (rock RGB(56,58,63)), so they read as dark punctuation against grey. On
the sunlit left wall the same scrub goes warm khaki-sage — RGB(114,107,55) median, R≈G,
B half of G — a dry Mediterranean olive that is *yellower and lighter than the plateau
canopy above* (canopy median RGB(91,97,70)). The single most saturated accent in the whole
vegetation system is the sunlit bush at the right corner: lit tips reach #b7b13a
RGB(183,177,58), an almost chartreuse rim where sun grazes through the foliage — leaves
transmit and edge-glow; nothing about it is a flat fill. At the wall base, the fringe is a
third population again: wispy open shrubs with visible thin stems and individually lit
leaves (crop (390,340)-(530,440)), plus dry-grass tufts colonising the talus-sand contact
in a broken line, with pale grey-green grass heads up to #d0d2be against sand #e0cead.

## Constituent features

1. **Ledge-tread pine saplings** — small upright pines standing ON bedding treads, visible
   trunk, tiered branch tufts; the anchor species of the mid-wall. 2-4.5 m tall
   (10-22 px at 5 px/m); one at (1085,290) ideal-02, a taller one at (1180,250).
   `colour:` #1c261f RGB(28,38,31) @ (1057,218); #242d24 RGB(36,45,36) @ (1058,257);
   #27312a RGB(39,49,42) @ (1104,272); #2f3830 RGB(47,56,48) @ (1029,219); #454d41
   RGB(69,77,65) @ (1067,278) — all shaded-side samples; note B tracks within ~6 of G
   (skylight fill), never orange.
   `pattern:` clustered along horizontal bedding lines, 1-3 per tread, colonies spaced
   15-30 m apart, aperiodic; upright orientation regardless of wall lean.
   `pbr:` albedo dark 0.04-0.12 linear; roughness ~0.85 (no specular ping anywhere on
   shaded foliage); no visible SSS on the shaded side; fully opaque core with ragged
   ~0.3-1 m silhouette gaps between branch tiers (sky/rock shows through — see crop at
   (1180,200): rock visible between tufts of one crown).
   `edges:` hard ragged silhouette against lit rock; base disappears into a dark mat/shadow
   — never a clean geometric contact.
   `variation:` height varies 2:1 within a colony; some lean slightly out from the wall;
   crown density varies from full to straggly.

2. **Under-lip hanging tuft mats** — dark cushion/mat vegetation jammed into the occlusion
   seam directly beneath ledge lips, spreading horizontally 1-4 m, drooping slightly.
   `colour:` #162018 RGB(22,32,24) @ (1384,349); #1e261d RGB(30,38,29) @ (1244,319);
   #212d23 RGB(33,45,35) @ (1225,316); #3f463c RGB(63,70,60) @ (1242,309). Darker than
   any rock pixel in the same band.
   `pattern:` horizontal dashes riding the bedding seams; median mat ~1.5 m, p90 ~4 m
   (from blob stats); broken, aperiodic run lengths; 0-2 seams per bed carry any.
   `pbr:` albedo 0.03-0.08; roughness ~0.9; opacity full at the core, feathered ~20 cm at
   the fringe; zero specular.
   `edges:` top edge cut by the ledge lip's cast shadow (mat and shadow read as one dark
   band — this fusion is what seats them); bottom edge feathers over the next course of
   lit rock.
   `variation:` presence follows ledge prominence — deep treads carry mats, flush beds
   carry none; expression varies from continuous 4 m band to three dots.

3. **Rim-spill canopy fringe** — the plateau forest physically overhangs the rim; crowns
   lean out over the void and the top two tenths of the wall carry 21-26% foliage cover,
   merging into a single ~22 m connected mass in places. In ideal-04 the fringe drapes
   over the aerial cliff lip with warm sunstruck tops.
   `colour:` ideal-02 rim band: #313927 RGB(49,57,39) @ (933,133); #4d502c RGB(77,80,44)
   @ (838,99); #5b6146 RGB(91,97,70) @ (1101,74); #a1aa8d RGB(161,170,141) @ (875,83)
   (lit top). ideal-04 fringe (warmer grade): #272006 RGB(39,32,6) @ (1343,48); #534a14
   RGB(83,74,20) @ (1110,73); #847b38 RGB(132,123,56) @ (1168,6).
   `pattern:` continuous but lumpy band, crown-scale lobes 3-8 m; hangs 5-15 m down the
   face from the rim; scalloped lower edge, aperiodic.
   `pbr:` albedo 0.05-0.25; roughness 0.8; slight translucent warm edge where sun comes
   through crown tops (ideal-04 lit tips go yellow before white — chlorophyll
   transmission, not specular).
   `edges:` casts a visible drop shadow onto the top rock courses (dark band under the
   fringe at y~140-160, x~800-1000 in ideal-02); no gap, no "scalp line" between forest
   and cliff edge.
   `variation:` depth of spill varies with rim shape — deepest in re-entrants, thin on
   noses.

4. **Sunlit sage/khaki wall scrub** — the same clinging scrub as (2) but on the sunlit
   left wall and lower-left buttresses; reads dry olive, much yellower and lighter.
   `colour:` #393116 RGB(57,49,22) @ (44,354); #5a532d RGB(90,83,45) @ (119,363);
   #726b37 RGB(114,107,55) @ (134,367); #938a46 RGB(147,138,70) @ (82,358).
   `pattern:` clustered mats and rounded mini-bushes 0.5-2.5 m along ledges and in
   pockets; denser on the lower-left wall (which is a broken buttress, more treads).
   `pbr:` albedo 0.15-0.30, roughness ~0.8, faint sparkle from individually lit leaves
   (single-pixel highlights at 20 px/m; no broad sheen); opaque.
   `edges:` soft against sunlit rock (values close: scrub RGB(147,138,70) vs lit rock
   ~RGB(200+,190+,165+)) — separated mostly by hue, plus a small contact shadow.
   `variation:` hue swings olive↔sage across instances; the sun side never shows the
   blue-grey lift of the shade side — the two palettes are disjoint.

5. **Corner accent bush with translucent rim** — the one high-chroma vegetation event:
   a 4-6 m bush at the sunlit right corner (ideal-02 x1560-1672, y260-400), backlit/
   grazed so leaf tips glow yellow-green.
   `colour:` core #2e2e1a RGB(46,46,26) @ (1639,324); mid #53583c RGB(83,88,60) @
   (1621,276); lit tips #b7b13a RGB(183,177,58) @ (1668,278).
   `pattern:` singular — one or two per frame, at sun-grazed corners only.
   `pbr:` the tip glow is translucency, not specular: it is *more saturated* than the lit
   core, which specular would wash toward white. SSS/transmission ~0.4 on thin leaves;
   roughness 0.8; albedo core 0.05, tips effective 0.5 with transmission.
   `edges:` sparkly dissolved silhouette — individual leaf clusters separate against dark
   shaded rock behind.
   `variation:` this is a lighting variation of species (4)/(5), not a new species — the
   law is "sun-grazed instance ⇒ chartreuse rim".

6. **Wall-base talus shrubs** — open, wispy shrubs 1.5-3 m at the foot of the wall, thin
   visible woody stems, sparse individually-lit leaves; NOT solid blobs (crop
   (390,340)-(530,440): rock is visible through most of the crown).
   `colour:` #3c3924 RGB(60,57,36) @ (436,411); #4d503f RGB(77,80,63) @ (463,383);
   #6e6549 RGB(110,101,73) @ (446,389); #91894b RGB(145,137,75) @ (458,413); #aea67e
   RGB(174,166,126) @ (479,410).
   `pattern:` every 5-15 m along the wall-sand contact, clustered near gullies; 1.5-3 m
   tall, aperiodic.
   `pbr:` crown opacity only ~40-60% (see-through); leaf sparkle = tiny bright clusters,
   roughness ~0.75; albedo 0.15-0.35.
   `edges:` grows out from between the lowest rock courses; base tangled with dry grass
   and its own soft ground shadow on sand.
   `variation:` stem-to-leaf ratio varies wildly; some are nearly bare twigs.

7. **Beach-fringe spill line** — a broken horizontal line of green clumps and dry grass
   where the lowest rock courses meet the sand, spilling 1-2 m onto the beach; behind the
   tent it becomes a shadowed tangle of dark twisted stems (crop (380,420)-(700,510)).
   `colour:` #1e2415 RGB(30,36,21) @ (618,455); #323621 RGB(50,54,33) @ (690,441);
   #5e563c RGB(94,86,60) @ (512,466); #828a79 RGB(130,138,121) @ (688,463); grass heads
   #d0d2be RGB(208,210,190) @ (654,494); sand for contrast #e0cead RGB(224,206,173) @
   (480,480). ideal-04 aerial fringe: #191703 RGB(25,23,3) @ (1622,857); #423d15
   RGB(66,61,21) @ (1557,913); #756c12 RGB(117,108,18) @ (1657,917).
   `pattern:` 0.3-1.5 m clumps in a wavering band hugging the contact, gaps of 1-5 m;
   density ~14% cover in the contact strip vs ~0% mid-beach; aperiodic, follows the
   rock line, never the waterline.
   `pbr:` mixed: dark shrubs as (2); dry grass albedo up to 0.6, dead-flat rough; opacity
   of grass tufts ~30% (sand reads through).
   `edges:` soft dappled shadow spill onto sand under each clump; the tangle behind the
   tent sits inside the wall's own shadow band.
   `variation:` green fraction vs dry-straw fraction varies per clump; more straw toward
   open sand, more green tight against the rock.

8. **Joint stain / micro-moss streaks** — sub-tuft green-dark staining living IN the
   horizontal joints, visible mainly in ideal-04's aerial wall where whole joint lines
   carry a green-grey wash between the courses.
   `colour:` #524f47 RGB(82,79,71) @ (1350,140) ideal-04; #4c462b RGB(76,70,43) @
   (1234,275) ideal-04; darkest #0d1b13 RGB(13,27,19) @ (1358,267).
   `pattern:` follows bedding joints exactly; centimetre-to-decimetre scale; broken runs
   of 1-10 m; more frequent on lower, damper courses and near the water.
   `pbr:` it is a surface tint, not geometry: zero silhouette, zero shadow; roughness of
   the rock it sits on; albedo shift of −30-50% with a green hue push.
   `edges:` bleeds a few pixels down the course face below the joint (gravity streak).
   `variation:` density gradient toward water and toward shaded faces.

9. **Density-gradient law (system-level)** — measured cover by wall-height tenth
   (ideal-02, rim→water): 25.8 / 21.1 / 7.1 / 6.0 / 6.5 / 4.2 / 4.3 / 4.7 / 3.2 / 11.9 %.
   `colour:` n/a (governs features 1-7).
   `pattern:` top-heavy spill + sparse mid-wall + near-bare spray zone + basal uptick.
   `pbr:` n/a.
   `edges:` n/a.
   `variation:` the mid-wall minimum shifts with sun exposure — the sunlit left wall holds
   a few points more cover than the shaded right at the same height.

## Signature cues

1. **Vegetation rides the bedding lines** — horizontal dashes of green along treads and
   under lips, never a sprinkle across the face. Our render lacks this completely: its
   blobs float at arbitrary heights on a smooth wall.
2. **Two disjoint palettes by sun side** — blue-grey-green in shade (RGB≈39,49,42, B≈G)
   vs dry khaki in sun (RGB≈114,107,55, B≪G). Our render has one flat olive everywhere.
3. **Top-heavy density with rim spill** — 25% cover at the rim scalloping down the top
   10-15 m, ~5% mid-wall, uptick at the base. Our aerial shows the inverse: a bare
   "scalp" band between canopy and cliff lip, and a totally bare wall.
4. **Seated by shadow** — every tuft fuses with an occlusion shadow (under-lip seam, or
   a ground shadow pad at the base). Our blobs cast and receive nothing visible.
5. **Ragged, partially transparent silhouettes** — trunks, branch tiers, see-through
   crowns, chartreuse translucent tips where sun grazes. Ours are solid rounded lobes.

## Delta vs current render

Compared against `ue01-cove-from-water.png` and `ue02-island-from-sea.png` (1920x1080).

1. **Ledge plants read as flat green stickers.** Sampled blobs: #2b381f RGB(43,56,31) @
   (460,490), #2c3920 @ (1390,390), #2e3b22 @ (970,275) — one constant olive with no
   per-instance hue/value spread, no shading gradient inside a blob, no silhouette break.
   They sit on a wall that itself renders as smooth tan (#5a554d @ (600,300)), so they
   have no ledge to belong to and no contact shadow seating them. Worst single offender.
2. **No density gradient, no rim spill.** ue02: the canopy stops at a brown scalp band
   (#4c473a @ (1130,600)) *inside* the cliff lip; the wall faces are 100% bare
   (#282b2d @ (900,760)). Reference has 21-26% cover in the top bands hanging over the
   edge and small colonies all the way down.
3. **No wall-base or beach-fringe vegetation at all.** Bands 0.9-1.0 in the reference
   carry ~12% cover (talus shrubs + spill line); both renders show clean rock-to-sand
   and rock-to-water contacts.
4. **No species/size split.** 161 ledgeplant rows all instance the same shrub proto at
   scale_mul 1.35 — no trunked pine saplings, no wispy open shrubs, no mats. Reference
   mixes at least three growth forms with a 2:1-4:1 size spread inside a colony.
5. **No sun/shade palette split, no translucent accents.** Single material, no sky_vis
   or sun-facing response, nothing like the #b7b13a grazed-tip event.
6. **No joint staining.** The limestone reads mint-clean everywhere; reference courses
   carry green-grey joint washes, especially low on the wall.

## Implementation plan

Ordered by visual leverage per effort. Files are under
`C:\Users\User\Desktop\seaplane-vr-game\scripts\unity_bridge\` unless flagged Unity.
The scatter CSV (`exports\unity\scatter\ledgeplants.csv`, 161 rows) already carries
`sky_vis` (0.19-0.66), per-row tint and radius — currently unused in UE. Every change
below is deterministic and config-driven; new tunables go in `look_tunables.json`.

1. **Species/size split of ledgeplants (features 1, 6)** — effort **S**. In
   `place_foliage.py`, split the ledgeplant rows: `radius_m >= 1.8` → instance
   `PROTO_PINE` at scale `radius*0.9` (trunked silhouette on the tread),
   else keep `PROTO_SHRUB`. Both via the existing `build(rows=...)` path exactly as the
   canopy pine/palm split does. Verify: re-render ue01, 4x crop of any wall colony —
   expect vertical trunked silhouettes among rounded mats, size spread visible.

2. **Dedicated M_LedgeFoliage material with sky_vis palette split (features 1, 2, 4)** —
   effort **M**. New material authored in `add_bounce_and_canopy.py` (clone the canopy
   graph): write each row's `sky_vis` into per-instance custom data in
   `place_foliage.py`; in the material, lerp base colour from shade palette
   (0.024, 0.037, 0.028 linear ≈ #27312a, slight B lift) to sun palette
   (0.17, 0.15, 0.05 ≈ #726b37) by custom data, multiply by the existing
   PerInstanceRandom brightness 0.7-1.3, and *reduce* the canopy emissive to near zero
   for shade-side instances (they must be darker than the rock, not glowing). Verify:
   sample 6 blobs in the re-rendered ue01 — hue/value spread must exceed 20 RGB points
   between instances; shaded-side blobs darker than adjacent rock.

3. **Tuft opacity-break texture (feature 1, 2, 6 silhouettes)** — effort **M**, the
   project's stated untapped lever. Generate with PIL a 256x256 grayscale tuft mask
   (3-octave value noise thresholded at ~0.45, seeded constant), save to
   `exports\textures\T_TuftMask.png`, import in `add_bounce_and_canopy.py`, wire as
   masked opacity in M_LedgeFoliage keyed to local UV/position so each lobe's silhouette
   breaks into leaf-cluster raggedness (masked blend is forward/PSVR2-safe; no
   translucency sorting). Verify: 4x crop — blob edges must be ragged with rock reading
   through gaps, no solid ellipse outlines anywhere.

4. **Contact-shadow pads (feature: seated by shadow)** — effort **M**. In
   `place_foliage.py`, add a second HISM reusing the ledgeplant transforms: engine
   sphere, `scale_mul=1.25, squash=0.12, lift=-0.45`, with a new unlit near-black
   material (constant colour ~RGB 18,22,20, fully rough, specular 0) so each plant sits
   in its own dark seam — the cheapest forward-renderer stand-in for the under-lip
   occlusion fusion the reference shows. Verify: 4x crop of a mid-wall colony — every
   tuft must have a dark base line; no plant may float over lit rock.

5. **Density gradient + rim fringe + basal band (features 3, 9)** — effort **L** (Unity
   geometry cycle, ~25 min). In
   `C:\Users\User\Desktop\Seaplanes\Assets\Seaplanes\Runtime\World\IslandConfig.cs`:
   raise `ledgeColonyCount` 34 → ~55 and add a height-bias tunable so colony height
   fraction is drawn from a mixture: 45% in the top 0.0-0.2 band (rim spill), 35%
   spread 0.2-0.85, 20% in 0.85-1.0 (basal uptick) — matching the measured
   26/5/12% profile; widen `ledgeRadiusMax` to ~4.5. Add a `fringe` scatter kind in
   `ScatterBuilder.cs` along the beach-wall contact (clump every 5-15 m, radius
   0.3-1.5 m) exported as `fringe.csv`, instanced in `place_foliage.py` as small shrubs
   with the sun palette. Bump CodeVersion, re-export. Verify: run the greenness
   band-density script (this analysis, box y-rim→water) on the new ue01 — top band must
   exceed 15%, bottom band must exceed 8%, mid bands stay under 8%; ue02 scalp band gone
   (canopy fringe overlaps the lip).

6. **Rim spill on the aerial (feature 3)** — effort **S** first aid before/alongside 5:
   in `place_foliage.py`, for canopy rows within ~6 m of the plateau edge (the CSV has
   positions; edge distance can be derived from the exported rim polyline or approximated
   by sky_vis), add outward pitch of 8-18 deg (deterministic from position hash, like the
   existing yaw). Crowns lean over the void and break the scalp line. Verify: ue02 crop
   of the lip — green must overhang the top rock course with a scalloped shadow under it.

7. **Joint stain streaks (feature 8)** — effort **M**, in `make_materials.py`: extend
   the limestone graph with a thin darkening+green tint band keyed just below each
   bedding LUT ledge lip (the LUT already encodes bed boundaries by height), gated by
   (1 − sky-visibility AO) and by a low-frequency world-XZ noise so runs are broken —
   darkest sample target #0d1b13, typical #4c462b. Strongest on the lowest 20 m.
   Verify: ideal-04-style aerial crop — joint lines must carry intermittent green-grey
   washes, not continuous stripes (TRAPS D1: vary expression, not just spacing).

8. **Chartreuse grazed-tip accent (feature 5)** — effort **M**, optional garnish after
   2+3: in M_LedgeFoliage add a Fresnel-ish rim term gated by dot(sun dir, view) so
   backlit silhouettes lerp toward (0.5, 0.47, 0.05) ≈ #b7b13a at thin edges only —
   forward-friendly analytic transmission fake. Verify: position one colony at the
   sunlit right corner in ue01's frame; tips must go yellow-green, never white.

9. **Saddle/bench dry grass (feature 7's dry component)** — effort **M**: reuse the
   T_TuftMask texture in the ground material (`make_materials.py` sand-rock blend) as a
   sparse straw-coloured (albedo ~0.55, #d0d2be target) detail scatter in the strip
   within ~3 m of the wall contact, density from the same mask thresholded high. Verify:
   ue01 beach crop — pale grass flecks at the wall base, none mid-beach.

Measurement harness for all of the above: the band-density and blob-size script used in
this analysis (greenness mask, 10 height bands, connected components) is ~20 lines of
numpy/scipy and should be added to the render-grading step so the gradient law becomes a
gate, per the "add the gate in the same commit" rule.
