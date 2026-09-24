# Pine forest canopy

Analyst read of the plateau pine forest in the three ideal frames, against the two current
Unreal renders. All colours are real pixel samples (3x3 or 5x5 means) from the reference PNGs;
coordinates are full-resolution (1672x941) pixel positions. Scale calibration: the island is
~500 m across and spans ~1300 px in ideal-01 -> ~0.385 m/px in the island's mid-ground; the
cliff is 60-110 m; the aircraft is 12 m wingspan.

## What the reference actually shows

This is a stone-pine forest seen mostly from above, and the first thing the eye gets is that it
is built out of INDIVIDUALS. Every crown is a flattened umbrella made of three to six distinct
lobes — puffy, rounded tufts of needle mass — and between the lobes the canopy drops instantly
into near-black shadow. The picture alternates lit-lobe / black-wedge / lit-lobe at crown scale
(4-8 m per beat), so the forest reads as thousands of small hemispheres catching sun on their
tops, not as a rolling green field. The lit tops are OLIVE — sampled crowns sit at hue 60-90
with red nearly equal to green (RGB 76,82,37 at (768,425); 76,81,35 at (698,491)) — while the
wedges between lobes fall to a tenth of that luma (RGB 21,33,17 at (745,555)). Blue is almost
absent from the lit canopy; anything blue-green in my samples turned out to be pool water or a
crown sitting fully in another crown's shadow.

Second: the crowns do not share one colour. Working across a dozen crowns in ideal-01 the means
run from bright olive-yellow (92,98,35 at (700,480)) through mid olive (60,66,26 at (861,610)),
grey-green (56,68,44 at (431,281); 72,85,57 at (321,368)) down to crowns that are essentially
black-green masses (14,21,16 at (783,661)). That spread is not random per-pixel noise — each
crown holds ONE identity across its lobes, and neighbouring crowns differ by whole steps in
both hue (60-100) and luma (x3 range). The dark crowns matter as much as the bright ones: they
are what makes the bright ones read as sunlit.

Third: the forest has a floor and admits you to it. There are real gaps — clearings of a few
crown-widths where cream limestone pavement and sand show through, blazing at RGB 222,201,176
(sampled (617,585)) where lit and dropping to 22,31,16 in cast shadow — a 10:1 swing inside a
single gap. Pale bare trunks are visible in these gaps (104,91,79 at (648,606)) leaning at
slight angles, and in the cove shot (ideal-02) trunks silhouette against the sky as thin dark
verticals under the umbrella. Finally, the rim: at the plateau edge and the cove lip the
silhouette is tufty and open — roughly 35-50% sky shows through the top band of the tree line
(measured 0.46 sky fraction in the band x600-1100, y30-150 of ideal-02, clouds included), with
individual crowns standing proud as separate umbrellas, some leaning out over the cliff. On the
sun side those rim crowns flash a saturated yellow-green edge (126,130,44 at (1376,75);
132,128,74 at (300,90)) two to three stops above their shaded cores (78,74,61 at (860,140)) —
strong warm rim-light plus translucent needle glow, and it is confined to the sun-facing edge,
not an all-over lift.

## Constituent features

1. **Umbrella crown form (lobed)** — flattened dome wider than tall, widest just above
   mid-height, made of 3-6 rounded lobes clustered around a common centre; underside is a flat
   dark shelf. Big hero pines have clearly separated lobes; small ones read as 2-3 tufts.
   `colour:` lit lobe tops #4c5225 RGB(76,82,37) @(768,425); #4c5123 RGB(76,81,35) @(698,491);
   #5c6223 RGB(92,98,35) @(700,480); #3c421a RGB(60,66,26) @(861,610).
   `pattern:` clustered aperiodic; crown diameters 6-22 m (measured 20-57 px at 0.385 m/px),
   typical 8-14 m, heroes to ~20 m; lobes 2-5 m each; crowns overlap into loose colonies with
   single-crown outliers on rock.
   `pbr:` albedo (linear) ~0.02-0.09 green-dominant-but-olive; roughness ~0.85-0.95 — no
   specular ping anywhere on the canopy, the "highlight" is purely diffuse top-lighting;
   opacity full in the mass, broken at lobe edges; mild translucency only at sunlit rims
   (see feature 4). Evidence: brightest canopy pixel classes are still darker than mid-grey,
   and brightness follows surface-normal-vs-sun, not view angle.
   `edges:` lobe-vs-lobe boundaries are hard 1-2 px transitions into wedge shadow; crown
   silhouette against sky is finely serrated (needle tufts), not smooth.
   `variation:` lobe count, crown flatness (some near-spherical young trees, most flat-topped),
   diameter by log-ish law — many 6-10 m, few 14-22 m.

2. **Inter-lobe shadow wedges and under-crown shadow** — the black creases BETWEEN lobes and
   the flat dark shelf under each umbrella. This is what separates crowns from carpet.
   `colour:` #152111 RGB(21,33,17) @(745,555); #212c19 RGB(33,44,25) @(660,590); #272b21
   RGB(39,43,33) @(590,540); gap-shade floor #161f10 RGB(22,31,16) @(700,640).
   `pattern:` one wedge per lobe pair, radiating from crown centre, 0.5-2 m wide; under-crown
   shadow is a continuous skirt on the shade side, ~1/3 of crown area at this sun elevation.
   `pbr:` effectively unlit — luma 0.07-0.14, ~1/3 to 1/10 of the lit lobes; hue stays green
   (never grey), i.e. some green bounce lives in the shadow.
   `edges:` hard against lit lobes; wedges connect downward into the trunk-space darkness so
   crowns feel volumetric, not painted.
   `variation:` wedge depth scales with crown size; shade side of every crown agrees with one
   sun bearing (upper-left in ideal-01) — the whole canopy shades consistently.

3. **Per-crown colour identity** — each crown carries one hue/brightness identity; neighbours
   differ in steps. Sampled 12 crowns in ideal-01: hues 60-100, luma 0.07-0.28.
   `colour:` olive-yellow #5c6223 RGB(92,98,35) @(700,480); olive #4c5225 RGB(76,82,37)
   @(768,425); grey-green #485539 RGB(72,85,57) @(321,368); sage #38442c RGB(56,68,44)
   @(431,281); dark green-black #0e1510 RGB(14,21,16) @(783,661); near-black #161c14
   RGB(22,28,20) @(745,591).
   `pattern:` aperiodic per instance; roughly 40% mid-olive, 25% yellow-olive, 20% grey/sage,
   15% dark; darks clump slightly (shaded colonies).
   `pbr:` albedo spread of x3 luma and 40 degrees of hue BETWEEN instances, small variance
   WITHIN one crown.
   `edges:` identity holds across a crown's lobes, so the boundary between two crowns is a
   visible colour step in addition to a shadow crease.
   `variation:` canopy-wide stats (green-masked, ideal-01 plateau box 300..950x300..650):
   hue mean 92 sd 36, sat mean 0.26 sd 0.14, luma mean 0.20 sd 0.09.

4. **Sun-side rim flash (yellow-green translucency)** — rim-lit crowns at the cove lip and
   skyline get a saturated yellow-green glow on the sun-facing edge only; reads as needle
   transmission plus grazing key.
   `colour:` #7e822c RGB(126,130,44) @(1376,75) ideal-02; #737439 RGB(115,116,57) @(900,100);
   #84804a RGB(132,128,74) @(300,90); shaded core of same trees #4e4a3d RGB(78,74,61)
   @(860,140), #383f35 RGB(56,63,53) @(1050,120).
   `pattern:` confined to a 0.5-1.5 m band on the sun side of each exposed crown; strongest on
   skyline trees, absent inside the canopy mass.
   `pbr:` sun-side edge is 2-3x the luma and ~2x the saturation of the crown core with hue
   pushed from ~90 toward ~60 — classic thin-foliage transmission; no white specular
   component (it is coloured light, not sheen).
   `edges:` glow follows the serrated tuft outline, giving the skyline a bright fringe.
   `variation:` scales with sky exposure — rim and skyline trees flash hardest, plateau
   interior crowns barely at all.

5. **Plateau-edge / rim silhouette** — the tree line at the cliff lip: tufty, open, uneven.
   Umbrella crowns stand as separate silhouettes; some overhang the void; heights stagger by
   half a tree.
   `colour:` skyline crown #48543b RGB(72,84,59) @(680,220) ideal-01; hazier top crown
   #496157 RGB(73,97,87) @(753,188); sky holes between crowns #e3e7ea RGB(227,231,235)
   @(760,60) ideal-02.
   `pattern:` ~35-50% sky through the top band of the tree line (0.46 measured incl. cloud,
   band x600-1100 y30-150, ideal-02); crown spacing at the rim 5-15 m, aperiodic, with single
   trees on outlying rock knobs (ideal-01 summit at ~(1410,135)).
   `pbr:` silhouetted foliage still reads dark green not black (sky fill), with the feature-4
   fringe where sun grazes.
   `edges:` trees CREST the lip — canopy spills over the cliff edge and shrubs continue a few
   metres DOWN the wall on ledges (ideal-02 right side), so rock and forest interlock rather
   than abut along a clean line.
   `variation:` skyline height envelope wanders ±40% of tree height over 30-50 m runs.

6. **Canopy gaps with lit floor and shadow pools** — clearings of 0.5-3 crown widths showing
   cream pavement/sand, each split by tree-cast shadow.
   `colour:` lit floor #dec9b0 RGB(222,201,176) @(617,585); shadowed floor #161f10
   RGB(22,31,16) @(700,640); half-lit scree #766a52 RGB(118,106,82) @(820,540).
   `pattern:` gaps clustered along rock outcrops and the pool rim; maybe 15-25% of plateau
   area; every gap carries a cast-shadow pool agreeing with the sun bearing.
   `pbr:` floor is the brightest thing in the forest (10:1 over adjacent shade) — the gaps are
   what give the canopy its exposure range.
   `edges:` crown shadows on the floor have soft 0.5-1 m penumbra; gap edges are undercut by
   under-crown shadow (feature 2) so the floor darkens before the foliage starts.
   `variation:` gap size follows outcrop size; small gaps show only shadow, big ones show the
   lit/shadow split.

7. **Trunk visibility** — bare pale trunks in gaps and silhouetted under rim umbrellas; the
   "held up on sticks" read of stone pine.
   `colour:` lit trunk #685b4f RGB(104,91,79) @(648,606) ideal-01; shaded trunk against water
   #191f20 RGB(25,31,32) @(762,637); warm grey trunk cluster #77705f RGB(119,112,95)
   @(1313,20) ideal-02.
   `pattern:` visible only where floor or sky shows: gaps, rim, skyline; ~0.3-0.8 m thick at
   this scale, 30-60% of tree height bare, slight lean (5-15 degrees).
   `pbr:` matte, warm grey-brown, no highlight; darker than limestone, lighter than the
   under-crown shadow behind it.
   `edges:` reads as a thin vertical interrupting a bright background — never against foliage.
   `variation:` lean direction random; rim trees lean outward over the drop.

8. **Distance and haze grading of far crowns** — crowns on the far (NE) plateau lose contrast
   and warm toward stone colour; the nearest canopy holds full darks.
   `colour:` far crowns #746d60 RGB(116,109,96) @(1200,220), #797165 RGB(121,113,101)
   @(1330,260) vs near crown #4c5225 RGB(76,82,37) @(768,425) — far crowns are +0.2 luma,
   near-zero saturation.
   `pattern:` monotonic with depth across ~400 m; the wedge shadows (feature 2) fade first,
   then hue.
   `pbr:` atmospheric, not material: same trees, hazed.
   `edges:` far tree line melts toward the limestone tone but never toward sky blue.
   `variation:` per-frame; strongest in ideal-01's far half.

## Signature cues (ranked)

1. **Lobed umbrellas separated by black wedges** — lit tuft / dark crease alternation at 4-8 m
   scale. Our render has none of this: crowns are striped discs with no inter-lobe shadow.
2. **Olive, not green** — lit canopy hue 60-90 with R~=G (76,82,37); our crowns sample at
   RGB(27,52,32)/(20,41,23): G is double R, a cool saturated green the reference never shows.
3. **Per-crown identity steps** — neighbouring crowns differ x3 in luma and 40 degrees in hue.
   Our canopy has mild PerInstanceRandom variation but it reads as one green carpet.
4. **Tufty open rim with sky-through and yellow rim flash** — separate umbrellas cresting and
   overhanging the lip. Our rim is a clean-edged green mat stopping short of the cliff edge
   behind a bare brown band; ue01 shows essentially no rim canopy at all.
5. **Gaps with 10:1 lit-floor/shadow swing and visible trunks** — missing entirely; our only
   "gap" is the uniform brown scalp ring.

## Delta vs current render

Read against ue02-island-from-sea.png (canopy fills frame) and ue01-cove-from-water.png
(canopy nearly absent — only small dark shrub blobs on the wall; the rim tree line never
crests into frame). Worst first:

1. **Venetian-blind crowns.** The TreeProto pine builds 3-6 flat stacked discs; from the
   aerial every tree renders as horizontal light/dark stripes (bright disc tops, dark disc
   undersides) — a laddered texture at exactly one frequency, the top tell on the grading
   list. Reference crowns are lobed hemispheres shaded per-lobe, never striped.
2. **Wrong hue family.** Sampled current crowns: #1b3420 RGB(27,52,32) @(1050,300), #142917
   RGB(20,41,23) @(1250,400), #26431a RGB(38,67,26) @(950,500) — all G>=2xR, hue ~120-135.
   Reference lit canopy is olive (hue 60-90, R~=G). The comment in add_bounce_and_canopy.py
   already knows this ("OLIVE, not blue-green") but colA/colB (0.118,0.152,0.054 /
   0.070,0.118,0.066) still land cool after lighting, and vertex colour (0.24,0.40,0.19)
   multiplies more green in.
3. **No crown-scale shadow structure.** Every instance is lit the same; there are no black
   wedges between lobes, no under-crown shadow skirt, no dark crowns. Current canopy luma sd
   within a local patch is a fraction of the reference's (ref sd 0.09 with per-crown steps;
   ours is per-pixel stripe noise).
4. **Crowns too small and too uniform.** canopy.csv: 13,861 instances, radius median 2.48 m,
   p90 4.64 m, max 5.40 m -> diameters 2.3-10.8 m, median ~5 m. Reference typical 8-14 m
   with 20 m heroes. Result: a fine-grain moss texture instead of readable individuals.
   Also 10,790 of the instances are species "broadleaf" — the pine is not even the majority
   prototype being placed.
5. **Bare brown scalp ring.** A continuous smooth brown band separates canopy from cliff lip
   all the way around (ue02) — the exact opposite of the reference's interlocked rim where
   crowns overhang the edge and shrubs run down the first ledges. It reads as a wig sitting
   on the landform.
6. **No rim presence in the cove frame.** In ue01 the tree line never breaks the top of the
   wall. The reference cove shot is CROWNED by rim trees with sky between them — this is half
   the "hidden cove" read.
7. **No gaps, no floor light, no trunks.** The canopy is a closed carpet; no clearings with
   the 10:1 lit-sand/shadow swing, no visible trunks anywhere (trunk geometry exists but is
   hidden by crown coverage density).
8. **No rim flash / sun-side gradient.** Crowns show no yellow-green sun-side edge; foliage
   brightness does not depend on sun facing beyond default lambert on stripe geometry.
9. **No distance grading of the canopy itself** (minor here; fog exists but the near/far
   canopy contrast difference of the reference is not yet visible because there is no near
   contrast to lose).

## Implementation plan

Ordered by visual leverage per effort. Geometry items (L) ride one ~25 min Unity re-export
cycle together; material items (M/S) are ~10 min cycles in
C:\Users\User\Desktop\seaplane-vr-game\scripts\unity_bridge.

1. **Lobed crown prototype (kills the venetian blinds)** — L —
   C:\Users\User\Desktop\Seaplanes\Assets\Seaplanes\Runtime\World\TreeProto.cs `Pine()`:
   replace the 3-6 stacked `Disc` whorls with 3-6 squashed ellipsoid lobes (the `Blob` helper
   the palm already uses) placed on a ring of radius 0.35-0.6 around the axis at
   y = trunkH*(0.95..1.25), each lobe radius 0.35-0.55, squash 0.55-0.7, plus one top lobe;
   jitter per-lobe centre so wedge-shaped gaps open between them. Keep crown-radius-1.0
   normalisation. Bump CodeVersion; re-export.
   Verify: aerial crop (800,250)-(1500,600) of ue02 — no horizontal striping at any zoom;
   individual crowns show 2+ discrete lit tufts with dark creases.

2. **Olive base + per-crown identity from the CSV tint** — M —
   add_bounce_and_canopy.py `build_canopy()`: retarget the palette so the LIT result matches
   samples: aim final sRGB lit-top ~RGB(76,82,37) and dark-crown ~RGB(35,45,25). Concretely
   set colA=(0.14,0.145,0.045) linear olive, colB=(0.045,0.06,0.035) dark sage, and REPLACE
   the plain 2-way PerInstanceRandom lerp with a 3-step palette: use frac(PIR*3.7) to pick
   yellow-olive / olive / grey-sage, and keep the decorrelated brightness lerp but widen to
   0.55..1.35 so ~15% of crowns go properly dark. Drop the green vertex-colour multiply to
   neutral (or bake vertex colour grey in TreeProto) so it stops pushing G over R.
   Verify: sample 6 crowns in the new ue02: hues 55-95, R within 15% of G on lit tops; local
   patch luma sd >= 0.08; python shot_stats-style check on the canopy box.

3. **Crown size law + fewer instances** — L —
   The Unity scatter that writes exports/unity/scatter/canopy.csv (IslandConfig defaults):
   raise the crown radius distribution to log-uniform ~2.5-8 m radius (median ~4.5), thin the
   count to roughly half (target ~6-7k) so coverage stays similar with larger crowns, keep
   3-5 hero pines of radius 9-11 m near the rim, and fix the species mix so pine dominates the
   plateau (10,790/13,861 currently export as "broadleaf"). Same re-export cycle as item 1.
   Verify: measure crown blob widths in ue02 canopy crop: median 20-35 px at this framing,
   distinct countable individuals; canopy.csv radius stats (min/med/max ~2.5/4.5/11).

4. **Under-crown + inter-lobe darkening in the material** — M —
   add_bounce_and_canopy.py: two cheap analytic terms, both forward-safe.
   (a) Height-in-crown gradient: `saturate((LocalPosition.Z - trunkH)/crownH)` via a
   TransformPosition to local (or bake a 0..1 crown-height value into vertex colour R in
   TreeProto — cleaner, since vertex colour is currently wasted) multiplied into BaseColor,
   floor ~0.35: undersides and inner faces go to wedge-shadow values.
   (b) Normal-vs-up term `saturate(dot(N, up))` shaping the same darkening so lobe tops stay
   lit and lobe flanks fall off. Combined target: lit top vs crease luma ratio ~3:1.
   Verify: zoom crop of 3 crowns: creases between tufts read <= 1/3 the luma of tuft tops
   (sample both).

5. **Rim flash (sun-side yellow-green)** — M —
   add_bounce_and_canopy.py: add `pow(saturate(dot(N, -SunDir)), 3) * skyExposure` (sun dir is
   deterministic from build_level.py elevation 64 / bearing 148 — hardcode the vector from the
   same JSON, not a live lookup) lerping BaseColor toward (0.20,0.20,0.03) linear and adding a
   small matching emissive (~0.02) for transmission; gate by the CSV sky_vis riding in
   per-instance custom data so interior crowns do not flash. Requires place_foliage.py to
   write tint+sky_vis into PerInstanceCustomData (it stores them today but build_canopy never
   reads them).
   Verify: ue01/ue02 skyline crowns show a warm fringe sampling near hue 60, sat ~2x core, on
   the sun side only.

6. **Rim interlock: kill the scalp ring, crest the lip** — L —
   Unity scatter config: the coast/edge setback that currently leaves the smooth brown band
   must shrink to ~0-1 m at the plateau rim (keep the slope gate on the wall itself), and the
   edge-ramp should INCREASE rim tree size slightly rather than fade it; also allow shrub
   species on the first 5-10 m of wall ledges below the lip (ledgeplants.csv exists — extend
   its band). Optionally hide the band instead: blend the forest-floor material's albedo to
   duff/scrub texture under canopy (make_materials.py ground blend) so any exposed strip reads
   as understory, not smooth mud.
   Verify: ue02 — no continuous brown outline around the canopy; crowns overhang the cliff
   silhouette in at least a few places. ue01 — tree line visibly crests the wall top.

7. **Gaps with lit floor + trunks revealed** — M/L —
   Scatter side (same cycle as 3): add 6-12 clearing discs of radius 8-25 m, seeded by
   DeterministicRng, biased to outcrop/high-slope cells, where tree probability drops to ~0.1.
   With item 3's bigger-but-fewer crowns, trunks (already in the proto) become visible at gap
   edges — lengthen the bare trunk fraction (trunkH 1.55-2.15 -> keep, but raise crown base to
   trunkH*0.95 so more stick shows). Floor material already receives tree shadows
   (cast_shadow true) — the 10:1 swing comes free once floor albedo is bright; check the
   forest-floor bounce (0.20,0.19,0.13 @0.22) is not flattening it.
   Verify: aerial crop shows >= 4 clearings each split lit/shadow; sample lit floor >
   RGB(180,165,140) and its shadow < RGB(60,60,45).

8. **Foliage mottle texture (breaks per-pixel flatness)** — M —
   New generated texture via the proven EXR/LUT import path: 256x256 tiling clumped noise
   (PIL: sum of 2 octaves of blurred thresholded blue-noise blobs, values 0.7-1.3, grey),
   imported and sampled in M_Island_Canopy with world-XY UVs at ~1.5 m period, multiplied
   into BaseColor. Cheap (one sample, forward-safe), decouples needle-clump detail from
   geometry. Generation recipe lives beside make_materials.py; deterministic seed in the
   script, resolution/tiling in look_tunables.json.
   Verify: zoomed crown crop shows sub-lobe mottling with no visible tiling at frame scale;
   no single-frequency repeat along any 50 m run.

9. **Distance grading** — S —
   Already mostly owned by fog (make_sky.py, fog colour = distant sky). After items 2/4 land,
   re-check: far-plateau crowns in ue02 should drift toward the limestone/haze tone
   (~RGB 116,109,96) while near crowns hold black wedges. If the fog leaves far crowns too
   green, raise fog density slightly in look_tunables.json — one param.
   Verify: sample near vs far crowns in ue02: far luma > near by ~0.15-0.25 and far sat
   < 0.10, matching the (768,425) vs (1200,220) reference pair.

Recommended batching: one Unity cycle for 1+3+6+7-scatter (all TreeProto/IslandConfig), then
one material cycle for 2+4 together (they interact — retune 2's palette with 4's darkening in
place), then 5, 8, 9 as separate single-change render cycles. Gate to add with the fix (per
the house rule): extend shot_stats.py with a canopy-box check — hue mean 60-95, local luma
sd >= 0.07, and a stripe detector (FFT or row-autocorrelation) that fails on horizontal
banding at disc spacing.
