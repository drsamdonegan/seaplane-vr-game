# Limestone cliffs

Analyst read of the three ideal frames against the two current Unreal renders.
All colours below are REAL sampled pixels (3x3 or 5x5 averages) at the stated full-resolution
coordinates. References are 1672x941; renders are 1920x1080. Scale calibration: the island is
~500 m across in ideal-01; the seaplane in ideal-02 spans ~240 px of wing for 12 m (~20 px/m at
its depth); the far cove wall behind the beach runs ~9-11 px/m; the near left wall in ideal-02
runs ~5-6 px/m of its own local scale. Band widths quoted in metres carry that calibration.

## What the reference actually shows

The wall is masonry, not rock-noise. Every reference frame resolves the cliff into a stack of
horizontal courses — beds 0.5 to 3 m thick for the ordinary ones, with occasional massive units
of 4-7 m — and those courses are chopped laterally every 2-5 m by near-vertical joints, so the
face reads as coursed ashlar blocks: flat faces, hard edges, no smooth shading anywhere. A
horizontal luma profile across the sunlit left wall of ideal-02 at y=392 tells the whole story:
#e4d7be (luma 216) at x=82 falls to #856c44 (luma 111) by x=94 — a full 100-point step inside
12 px, i.e. across one joint — then holds a plateau of near-constant tone for 20-40 px (a 4-7 m
facet: #ceb58a → #d0ba8d → #cfbb93 across x=106..118), then steps hard again to #5c472e at
x=124. The shading between steps is almost flat; the modelling of the wall is carried by these
tonal steps, not by gradients. That is the "jagged and flat faced" the art director named, and
it is the single loudest property of the reference.

The bedding is a two-scale hierarchy, and the two scales do different jobs. The fine scale is
the 0.5-3 m course: adjacent courses differ in shade by 5-25 luma points and drift in hue —
at x=130 in ideal-02 the stack walks #6b594a → #6f6052 (greyer) → #745c44 (warmer) → #6a5239 →
#5b4732 → #423b35 (a dark recessive bed) → #877a4f (olive-stained) → #9d8a62 → #b5a17f →
#ccb896, a pale-clay basal run of four near-identical cream beds (#ccb896, #cfb995, #d1bb9b,
#ccb899). "Layers upon layers, each a different shade" is literally measurable: no two adjacent
beds share a swatch, and the differences are small but everywhere. The coarse scale is the
bundle: every 8-15 m a major ledge with a real shadow line (partings dip to #222222 at (300,224),
#1b1f1e at (780,411)) breaks the wall into shelves, and it is on these shelves — never mid-face —
that vegetation roots.

Colour: the lit rock across the whole ideal-02 wall averages #c7b89d (warm cream, R>G>B by a
consistent ~15/25 points — pale clay, not white), while everything in shade averages #31322f —
a near-neutral dark grey with no blue cast inside the cove (the amphitheatre fills shadow with
warm bounce). Out on the open sea faces of ideal-01 the shaded rock does go cool: p50 #313437,
p75 #474d4f, p92 #646263 — a definite blue-grey. So the hue of shade is context-dependent:
neutral-warm inside the cove, blue-grey on the open coast. Sunlit faces on the aerial frames
peak at #e3c9a5 / #f7e4c7 (ideal-04 at (1097,132), (1138,109)) — the rock spans a 4:1 lit range
and roughly 7:1 lit-to-shade, with matte, dead-flat response: no specular ping anywhere, no rim
glow, pure diffuse with hue held even in the brightest patches (they stay cream, never clip to
white). Finally the waterline: the rock does not simply meet the water — it warms and darkens
into it. A column at x=1585 in ideal-04 runs dry pale #e7d2ba (y=556..580) → golden #debe9c
(588) → tan #c29969 (596) → #bf8f58 (604) → wet brown #9d774c (612, contact). That golden splash
collar, plus undercut shadow notches (#32230f at (890,130)), is what makes the cliffs stand IN
the water instead of on it.

## Constituent features

1. **Bedding course stack (thin courses in massive bundles)** — horizontal strata; ~60% of beds
   0.8-2.5 m, ~30% 2.5-4 m, rare massive units 4-7 m (band y300-326 at x=130 ≈ 4.8 m; y335-373
   at x=780 ≈ 7 m at local scale); courses group into 8-15 m bundles delimited by major ledges.
   `colour:` per-course means at ideal-02 x=130: #6b594a (244-256), #745c44 (270-284), #423b35
   (326-339), #9d8a62 (377-388), #ccb896 (408-423); at x=780: #59595d, #45484e, #3b3a3a.
   `pattern:` horizontal, dips ~5 deg, aperiodic thickness (log-uniform look, CV high), runs of
   similar beds then a break — never one frequency.
   `pbr:` albedo 0.25-0.75 lit face, roughness ~0.9 (no highlight shape at all), specular near
   zero visually, opaque, no SSS.
   `edges:` each course ends at a parting line (feature 3) below and a lip above; laterally cut
   by joints (feature 4) so no course reads as a continuous stripe for more than ~5 m.
   `variation:` thickness, tone, and expression all vary per bed; the pale basal bundle shows
   four beds nearly the same shade — variation is clustered, not white-noise.

2. **Per-bed shade/hue differences** — the "different shade per sediment layer" cue. Adjacent
   courses differ by 5-25 luma and swing between warm tan and neutral grey.
   `colour:` adjacent pairs sampled at x=130: #6f6052 vs #745c44 (grey→warm), #6a5239 vs
   #5b4732; olive-stained bed #877a4f (356-373); at x=780 blue-grey #45484e against warm-grey
   #574e49 (205-223).
   `pattern:` per-bed constant along the bed, changes only at partings; hue swing ±8 in R-B
   balance, luma sd across beds ~20.
   `pbr:` pure albedo variation — lighting response identical between beds.
   `edges:` shade changes EXACTLY at the parting line — a hard 1-2 px transition, never a ramp.
   `variation:` Gaussian-ish around the pale-clay mean, with occasional dark outlier beds
   (#423b35) and olive/limonite-stained beds (#877a4f, #8b8f76 at (670,451)).

3. **Parting shadow seams and ledge under-shadows** — a dark recessive line under every course
   lip; deep ones under bundle ledges.
   `colour:` #222222 at ideal-02 (300,224); #1b1f1e at (780,411); #262929 at (900,186); bundle
   ledge shadows reach #171e1e at (983,218); undercut cave #32230f at ideal-04 (890,130).
   `pattern:` horizontal, follows bed dip; thin partings 0.1-0.3 m; bundle ledges carry 0.5-1.5 m
   shadow bands; spacing aperiodic with the beds.
   `pbr:` occlusion, not paint — reads as geometry shadow; darkest values are 6-8x darker than
   the adjacent lit face.
   `edges:` hard top edge (the lip casts it), soft lower falloff over ~0.5 m.
   `variation:` depth scales with bed prominence: most partings faint, a few emphatic — exactly
   the anti-corduroy law already in `BeddingSettings`.

4. **Blocky vertical jointing → flat facets with hard tonal steps** — near-vertical fractures
   every 1.5-5 m chop courses into blocks; each block face is one flat tone; neighbours differ
   by 20-100+ luma.
   `colour:` the y=392 profile: #e4d7be (82) → #856c44 (94) → #d0ba8d (112) → #5c472e (124) →
   #e9e0cc (142) → #44372d (160); mid-wall shaded steps: #616367 vs #535459.
   `pattern:` vertical +-15 deg, spacing 1.5-5 m aperiodic, denser near the rim; block aspect
   mostly wider than tall in massive beds, taller than wide in thin ones.
   `pbr:` steps are half lighting (facet normal flips) and half albedo (fresh vs weathered
   fracture faces); both are hard-edged; roughness unchanged across the step.
   `edges:` 1-2 px tonal cliffs; a thin dark crack line (#2a2d2e-class) where the joint opens.
   `variation:` some joints are tight (tone step only), some open (dark seam + offset), some
   spall a whole block leaving a brighter fresh scar (#e9e0cc at (142,392) reads as one).

5. **Karst pitting / clumpy nodular grain (1-5 m and sub-metre)** — the hard, clumpy
   fine-texture on every face: solution pits, nodules, honeycomb.
   `colour:` within one sunlit face window (x 90-210, y 380-440) luma mean 134, sd 51, min/max
   17/244 — swatches #927c59 (70,392), #c3af8d (76,392), #baa186 (100,392), pit darks #5c472e.
   `pattern:` isotropic clumps 0.2-1.5 m; pits cluster along partings; no orientation; density
   higher on old weathered faces, near zero on fresh scars.
   `pbr:` pure diffuse micro-occlusion; no glint; local contrast is huge (sd ≈ 50 at full sun)
   but hue stays constant — only value varies.
   `edges:` pits have hard dark centres and bright rims (bleached edges), which is what makes
   the texture read "hard" rather than mossy.
   `variation:` amplitude varies per block: some facets nearly smooth, some riddled — a per-cell
   amplitude law, not uniform.

6. **Lit/shade colour split (warm cream vs neutral-to-blue grey)** — `colour:` lit mean #c7b89d
   (whole-wall aggregate, ideal-02), lit peaks #e0d7c4 (126,400), #e3c9a5 (ideal-04 1097,132);
   cove shade mean #31322f (neutral); open-sea shade #313437 / #474d4f / #646263 (ideal-01
   ~1209,773 / 1208,655 / 1240,708 — blue-grey).
   `pattern:` follows sun exposure; inside the amphitheatre the shade is bounce-warmed neutral,
   on open water it is sky-lit cool.
   `pbr:` albedo pale-clay ~0.55-0.75; the 7:1 lit/shade ratio is lighting, not albedo;
   roughness ~0.9 matte everywhere; zero visible specular even at grazing sun.
   `edges:` shadow boundaries from the rim and from ledges are hard (sun-sharp), with 0.3-1 m
   penumbra at 60+ m throw.
   `variation:` shade hue slides neutral→cool with openness to sky — a sky-visibility term, which
   the pipeline already has.

7. **Pale-clay bleached basal band** — the lowest 8-15 m of the cove wall is a run of
   near-identical bright cream beds, visibly cleaner than the wall above.
   `colour:` #ccb896 (130,415), #cfb995 (130,428), #d1bb9b (130,438), #ccb899 (130,447);
   ideal-04 equivalents #dac2ad (1568,550), #f0dac0 (1594,588).
   `pattern:` continuous around the pool; height varies 5-20 m; top fades over 2-4 m into the
   duller wall.
   `pbr:` highest albedo on the cliff (~0.75), still matte.
   `edges:` bottom ends at the golden splash collar (feature 8); top is a soft stain gradient.
   `variation:` brightness dips where gullies drip dark streaks across it.

8. **Golden splash collar + wet contact band** — 1-3 m of warmed, darkened rock at the
   waterline; golden-tan above, wet brown at contact.
   `colour:` column ideal-04 x=1585: #e7d2ba (dry, y556) → #debe9c (588) → #c29969 (596) →
   #bf8f58 (604) → #9d774c (612, contact); also #ccad82 (1010,190), #a28871 (1190,230),
   #875737 (1619,601).
   `pattern:` horizontal collar hugging the waterline, 0.5-2 m of gold + 0.3-1 m of wet dark;
   wider on slabby low shores, thin on plumb walls.
   `pbr:` the wet zone is the ONLY place the rock's roughness drops — faint vertical stretch of
   water-reflected light at the contact; albedo multiplier ~0.6-0.75 and hue pushed +R-B.
   `edges:` soft upper fade, crisp dark line at actual contact; below waterline continues as
   the submerged tan shelf seen through the turquoise.
   `variation:` gold intensity varies with exposure to swell; inside the calm cove it is
   subtler than on the ideal-04 outer shore.

9. **Waterline undercut notches and shadow caves** — the sea has bitten 1-4 m arcs out of the
   base; black shadow pockets punctuate the collar.
   `colour:` #32230f (ideal-04 890,130), #56412a (950,150) inside notch shade against #c8ac95
   (830,120) beside it; ideal-01 notch #2b2a27 (870,830).
   `pattern:` aperiodic, every 10-30 m of shoreline; deeper on the exposed side.
   `pbr:` interiors near-black occlusion with a warm reflected-water floor light.
   `edges:` hard brow line above; water laps straight into darkness — no beach transition.
   `variation:` from a shallow notch (0.5 m) to real cave mouths (ideal-02 right wall carries a
   large dark recess at ~(1400,200)).

10. **Vegetation pockets on bedding ledges** — shrubs and small pines root exclusively on
    bundle ledges and joint intersections, in dotted horizontal runs.
    `colour:` sunlit olive #95a458 (823,225... full-res (883,375)-region scan) and #627136
    (909,173-region); dark pockets #313d2f (977,237), #222e20 near ledges; most cliff greens are
    desaturated grey-olive (#524f4c-class) — only ~580 strongly-green pixels exist on the whole
    ideal-02 wall.
    `pattern:` horizontal strings along ledges every 8-15 m of height; clump spacing 3-10 m,
    clustered; densest at the rim brow and on the bright basal shelf.
    `pbr:` foliage darker than the lit rock behind it (key contrast inversion: dark-on-light in
    sun, light-on-dark where a lit bush sits against shade).
    `edges:` each clump casts a small contact shadow onto its shelf — no floating.
    `variation:` size 0.5-3 m; hue olive→grey-green; a few cascading vines drip below their
    ledge.

11. **Scree, talus slabs and boulders at the base** — tumbled limestone blocks and stepped
    slab pavements where the wall meets water, sharing the cliff's palette.
    `colour:` ideal-04 slabs #eedbcb (1620,520), #d9c0a9 (1655,610), wet-stained #bb9f72
    (1590,560); ideal-01 base blocks read #a79880 (552,736) against surf.
    `pattern:` blocks 0.5-4 m, jumbled but bedding-parallel slabs dominate (they fall flat);
    concentrated below notches and gully mouths, absent along clean plumb wall.
    `pbr:` same matte limestone; wet lower halves darker and warmer.
    `edges:` foam collars and bright submerged aprons around each block; hard shadows between
    blocks.
    `variation:` fresher blocks brighter (less karst grain), old ones tone-matched to the wall.

12. **Rim brow and top-lit ledge planes** — every upward-facing surface (bed tops, ledge
    floors, the rim) is a stop brighter than the face below it, drawing bright horizontal
    dashes across the wall.
    `colour:` rim/ledge tops #e0d7c4 (126,400), #e9e0cc (142,392), ideal-04 rim #f7e4c7
    (1138,109); faces immediately below: #93744c-class.
    `pattern:` thin (0.2-1 m) horizontal highlights at every ledge, plus the continuous bright
    brow at the cliff top under the treeline.
    `pbr:` sun-facing diffuse plus sky dome on a near-horizontal plane — brightest non-clipped
    values in the frame.
    `edges:` knife-edge against the shaded face below; ragged against overhanging foliage above.
    `variation:` follows bed dip; interrupted wherever a bush sits on the ledge.

## Signature cues (ranked)

1. **Hard tonal steps between flat block facets** — the ashlar/masonry read: 100-luma steps in
   12 px, flat plateaus between. Our render has NONE of this; both walls shade smoothly.
2. **Layers upon layers, each a different shade** — 0.5-3 m courses with per-bed tone/hue
   drift, partings darkening to near-black. Our cove render shows zero visible bedding; the
   aerial shows faint uniform ripples (corduroy-adjacent, every bed the same weight).
3. **Karst grain: luma sd ~50 inside a single sunlit face** — hard clumpy pit texture at
   0.2-1.5 m. Our walls have luma sd ~23 across the ENTIRE wall including shadows; per-face
   it is essentially zero. Biggest single gap.
4. **Warm cream lit / neutral-grey shade split with a 4:1+ lit range peaking at #e0d7c4** —
   our cove wall never exceeds #afae9f and idles at #524e46-#5f5c57 grey-olive.
5. **The golden splash collar and black undercut notches at the waterline** — missing entirely;
   our cliffs sit ON the water (the existing 0.60x wet band is invisible in both shots).

## Delta vs current render

Sampled from `ue01-cove-from-water.png` (cove) and `ue02-island-from-sea.png` (aerial), worst
first:

1. **No bedding is visible in the cove shot at all.** The wall from (300,80) to (1650,500) is
   one continuous taupe field: #4f4b43, #524e46, #5c5a55, #5f5b53 — luma std 23 vs the
   reference wall's 40, and most of ours is canopy-shadow dapple, not rock structure. The LUT
   banding, parting darkness and tonal noise are all being flattened into invisibility at this
   range. The reference wall at the same framing is 80% structure.
2. **No jointing / no facets anywhere.** Both renders shade the wall as a smooth curved sheet
   ("melted wax" in the aerial, where the silhouette undulates smoothly at (770-1300, 620-860)).
   There is not one hard tonal step on either cliff. This is signature cue #1 absent.
3. **No fine texture.** Zero karst grain, zero pitting: within any 50x50 px patch of render
   wall the luma sd is single-digit. Every surface is flat-shaded procedural, as the pipeline
   brief says — this is the untapped-texture lever.
4. **Tonal range and hue are wrong.** Lit peaks: render #aaaeab (aerial rim, 1000,620) and
   #afae9f (cove, 1100,520) — greenish-grey, vs reference cream #e0d7c4/#e3c9a5. The render
   wall's hue has G within 2-4 points of R (olive-grey); reference lit rock holds R-G ≈ 13-26
   (warm). The albedo ceiling + grey-dominant mix is muting the pale clay.
5. **Base boulders read as unlit navy blobs**: #030e1e, #243443 at (1330,790), (1420,660) —
   darker than the water shadow around them and colour-disconnected from the limestone. In the
   reference the talus is the brightest rock in frame (#eedbcb) with wet #bb9f72 feet.
6. **No wet band / splash collar / undercuts.** Render cliffs meet water with no darkening,
   no gold, no notch shadow (aerial base, e.g. (900,850)); the wet band constant 0.60x is
   swamped or out of frame.
7. **Cove-shot shrubs float as green blobs** (e.g. (460,490), (1370,390)): no contact shadow,
   not aligned to any ledge — because there are no readable ledges.
8. **Shadow side too uniform.** The aerial's shaded cliff (560-1000, 640-820) sits at
   #262c32-#37393c with almost no bed/ledge modulation; reference shade keeps its structure
   (#313437 through #646263, sd ~18 within shade).

## Implementation plan

Ordered by visual leverage per effort. Files are in
`C:\Users\User\Desktop\seaplane-vr-game\scripts\unity_bridge\` unless flagged Unity
(`C:\Users\User\Desktop\Seaplanes\Assets\Seaplanes\Runtime\World\`). One change per render
cycle where causality matters; every new literal goes to `look_tunables.json` /
`config_echo.json`, not inline.

1. **Karst grain detail texture (features 5, 12 support) — M, highest leverage.**
   Generate with PIL to `exports/unity/karst_detail.png` (or EXR like the seabed): 1024x1024,
   tiling, representing 8x8 m. Recipe: Worley/cell noise F2-F1 at 3 octaves (cell sizes 1.2 m,
   0.5 m, 0.22 m in texture space) for the nodular clumps; multiply by a per-cell amplitude
   mask (large-cell Worley, hard-quantized) so some regions are smooth and some riddled;
   subtract hard-thresholded pit speckle (dark centres) and add a 1-px bright rim via edge
   detection of the pits (dilate minus original). Two outputs: R = albedo multiplier centred
   1.0, range 0.55-1.35; G/B or a second `karst_normal.png` (TC_NORMALMAP import) from the same
   heightfield via Sobel. In `make_materials.py::build_limestone`, sample with two planar
   world projections (world XZ and YZ, `world_position_metres` / 8.0 as UV) blended by
   |normal.x| vs |normal.y| (VertexNormalWS masks); multiply into `colour` after the tonal
   octaves and before the ceiling clamp; feed the normal to MP_NORMAL. Deterministic: seed the
   PIL generator from config. `sampler_type_for` already handles both import classes.
   Verify: cove render crop (200-900, 100-450); luma sd inside a 100x100 px lit patch must rise
   from <10 toward 30+; zoom must show pit darks ~0.4x face tone with bright rims.

2. **Blocky joint/facet quantization texture (feature 4) — M.**
   Second PIL texture `joint_blocks.png`, 1024x1024 tiling over 24x24 m: Voronoi cells with
   vertical-biased anisotropy (stretch Y by ~2.2 before cell lookup so cells are 1.5-5 m wide,
   full-bed tall), R = per-cell flat random tone 0.82-1.18 (hard-edged, NO smoothing — the flat
   facet is the point), G = cell-border seam mask 1-2 px dilated (the open-joint crack).
   In `build_limestone`: sample with the same dual planar projection; multiply colour by R;
   multiply by lerp(1.0, jointSeamDarkness≈0.45, G). Key the strength by the LUT's A channel
   (fraction-within-bed, already baked, currently unused) so seams weaken right at parting
   lines instead of double-darkening. Verify: aerial crop (760-1300, 600-860) must show hard
   vertical tone steps; measure a horizontal luma profile across the lit face — require steps
   of >=25 luma within <=3 px, plateaus 15+ px, like the reference profile at ideal-02 y=392.

3. **Warm the palette and open the lit range (features 6, 7) — S.**
   In `make_materials.py`: LIME_BONE (0.851, 0.812, 0.718) is close but everything funnels
   through LIME_CREAM_MIX 0.62 and the 0.78 ceiling, then the render grade lands lit rock at
   #afae9f (G≈R). Push LIME_CREAM toward measured pale clay (#c7b89d ≈ 0.78, 0.72, 0.615
   linearized judgement to taste), raise LIME_ALBEDO_MAX to ~0.82 ONLY once the karst/joint
   textures exist to keep structure inside bright patches (the comment's clipping trap is real
   — do not raise it before step 1 lands), and check R>G by >=6% at every stop of the ramp.
   Verify: sample lit wall in the new cove render — target R-G >= 10 points at #c0..#e0 luma;
   compare against reference swatches #c7ad97 / #e0d7c4.

4. **Two-zone waterline: golden splash collar + wet contact (feature 8) — S.**
   The current single band (0.60,0.60,0.62 by 1.5 m) is both too subtle and the wrong hue.
   Replace with two smoothsteps in `build_limestone`: zone A (0.15-2.2 m): multiply toward
   warm gold (1.02, 0.88, 0.62)-ish — the reference collar is BRIGTHENED in R relative to
   its dry rock (#debe9c → #c29969); zone B (0.0-0.5 m): multiply 0.55 with hue push
   (0.62, 0.50, 0.38-class) for wet brown #9d774c, and drop roughness to ~0.45 in zone B via
   the same mask into MP_ROUGHNESS. All five numbers to config. Verify: cove render waterline
   crop (0-700, 540-620): a visible gold-then-dark stack under the wall; sample a vertical
   column and require the #d.. → #b.. → #8.. progression.

5. **Fix the base/coast rocks (feature 11) — S/M.**
   `place_foliage.py` coast rocks use `M_Coast_Rock` and render as #030e1e navy blobs. Rebuild
   `M_Coast_Rock` in `make_materials.py` to share the limestone palette (bone/cream lerp on a
   per-instance or world-noise alpha), same karst detail texture, same two-zone wet band —
   talus must be the BRIGHTEST rock (#eedbcb-class lit) with #bb9f72 wet feet. Check they are
   actually receiving light (grading discipline rule 3) — at #030e1e they may be shadowed by
   the water plane or unlit. Verify: aerial crop (1250-1500, 620-820): boulders must sample
   lighter than the water beside them, warm hue.

6. **Per-bed hue channel in the bedding LUT (feature 2) — M (Unity re-export, ~25 min).**
   `BeddingTable.BakeLut` writes R=tone, G=parting, B=radial offset, A=frac-in-bed. B is unused
   by the Unreal material: repurpose or extend — bake a per-bed HUE swing h in B (seeded
   Gaussian, sd to config) and in `build_limestone` lerp between a grey-ramp and a warm-ramp by
   B, so beds walk grey↔tan like #6f6052 vs #745c44 instead of riding one ramp. Also bake the
   occasional dark outlier bed (tone floor −1 → #423b35-class) and olive-stained bed (small
   probability, +G-B push, #877a4f-class). Unity side: `BeddingTable.cs`; Unreal side:
   `make_materials.py`. Verify: cove crop of any 30 m of wall must show >=6 distinguishable
   band shades; adjacent-band sampling like this document's x=130 table.

7. **Parting strength + AO shaping (feature 3) — S.**
   Raise `rock.partingDarkness` (config) so bundle-ledge partings bottom out near 0.25x of face
   tone (reference #222222 against #93744c faces), and raise `rock.skyVisPower` enough that
   under-ledge rock visibly darkens (the aerial's shade currently has almost no ledge
   modulation). One at a time — parting first, render, then AO. Verify: horizontal dark lines
   readable in the cove shot at 100% zoom; vertical column profile shows minima <=45 luma
   between lit beds.

8. **Bedding geometry expression (features 1, 3, 12) — L (IslandConfig.cs + re-export).**
   The aerial silhouette is still smooth soft-serve: prominence/expression are not producing
   readable shelves at render distance. Push `prominenceMax` toward 3.0 and `partingDepthMax`
   toward 1.5, and/or raise `expressionMax` spread — but land the material work (1, 2, 6)
   FIRST: most of the reference's blockiness is tonal, and geometry cycles cost 25 min.
   Verify: aerial silhouette shows stepped ledges against water; raking shadow lines under
   lips in the cove shot.

9. **Ledge-anchored vegetation with contact shadows (feature 10) — M/L.**
   The scatter already roots clumps on bedding planes (IslandConfig cliffPlant settings); the
   render's floating green blobs need (a) the ledges to exist visually (steps 1-8) and (b) a
   contact-shadow: cheapest is a small dark decal-disc quad under each cliff clump, or bake a
   darkening into the karst texture sampling via a per-clump sphere mask — simplest honest fix
   is scale: fewer, larger clumps (0.5-3 m) in dotted horizontal runs. `place_foliage.py` +
   Unity scatter CSV. Verify: cove crop — every green clump must touch a bright ledge line and
   carry a darker pixel row at its base.

10. **Waterline undercut notches (feature 9) — L (CoveGeometry.cs).**
    Add an undercut term to the wall profile: a 0.5-2.5 m inward bite from z=0 to z≈2 m,
    modulated along the contour by seeded low-frequency noise so 10-30 m arcs alternate with
    plumb wall. The overhang capability already exists (the whole mesh is built for it). With
    sky-vis AO these self-shade to the #32230f reference read. Do this last; it is the
    cherry, not the cake. Verify: cove waterline crop shows discrete black pockets between
    splash-collar stretches; aerial base shows notch shadows punctuating the contact line.

11. **Rim brow / bed-top brightening (feature 12) — S.**
    In `build_limestone`, add a world-normal term: saturate(VertexNormalWS.Z) raised to a
    config power, lerping albedo toward LIME_BONE — upward-facing ledge tops catch it, faces
    do not. This is the cheap way to draw the bright horizontal dashes across the wall once
    prominence relief exists. Verify: cove crop — thin bright lines at ledge tops, hex in the
    #d0-#e5 range against #90-class faces below.

Recommended cycle order: 3 → 1 → 2 → 4 → 5 → 7 → 6 → 11 → 8 → 9 → 10, rendering `ue01`/`ue02`
after each and re-measuring the three numbers this document establishes as gates:
wall luma sd (target ≥ 35 in the cove framing), max lit swatch (target ≥ #d8c8a8 with R-G ≥ 12),
and facet-step count (≥ 5 steps of ≥ 25 luma per 300 px of lit wall profile).
