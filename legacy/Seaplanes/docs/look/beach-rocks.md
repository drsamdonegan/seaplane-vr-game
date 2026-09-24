# Beach sand & coast boulders

Analyst notes, 2026-09-01. All colours are median 5x5 samples of REAL pixels; coordinates are
given in each source image's own pixel space. Scale calibration used: aerial island span
~1250 px = ~500 m (0.40 m/px); cove-shot aircraft wingspan 250 px = 12 m (~5 cm/px at the
plane, ~8-10 cm/px at the beach behind it).

Sources:
- ref cove:  `docs/reference/ideal/ideal-02-cove-from-water.png` (1672x941)
- ref aerial: `docs/reference/ideal/ideal-01-island-from-sea.png` (1672x941)
- render cove:  `renders/unity_bridge/ue01-cove-from-water.png` (1920x1080)
- render aerial: `renders/unity_bridge/ue02-island-from-sea.png` (1920x1080)

## What the reference actually shows

The beach is not "a sand colour" — it is a stack of five horizontal bands, each a metre or
less deep, and the whole shoreline read comes from their sequence. From the cliff down:
first a golden, slightly trampled upper zone (#C6AE7E at (560,468)) littered with dark
olive-grey debris clumps and crossed by dappled tree shadow; then the broad dry field, a very
pale warm cream (#F1E2CB at (420,480), peaking #F6EDDD at (420,508)) that is visibly
SPECKLED — individual pebbles and shell fragments resolve at 1-2 px (~8-20 cm), so this is
coarse coral-rubble sand, not powder, and its value sits within a few points of the lit
limestone cliff. Then a wet band roughly 0.8-1.3 m wide: the same sand dropped ~25-35% in
value and warmed (#D7B998 -> #947D62 across (420,520)-(420,524)), its top edge marked by a
thin BRIGHT swash line 10-20 cm wide (#F1E3D2 at (660,520)) — the drying crust the last wave
left. The wet band's lower edge is not a line at all: it dissolves into a glassy film zone
where millimetres of water lie on the sand and the sand hue slides green and dull
(#C2C8A9 at (420,540), #A0BB9E at (660,504)) with mirror-streaks of the cliff in it. Only
after that does "water" begin, and even then the sand keeps ghosting through for metres:
#64A486 at (420,576), #56A78A at (420,588), reaching teal #1A8996 by (660,596).

The boulders are the cliff, fallen down — that is the entire tonal law. A lit boulder face at
(110,530) in the cove samples #EDE0C7, which is within noise of the dry sand and the lit
cliff; they are one limestone family bleached by the same sun. What separates a boulder from
the wall behind it is not colour but STAIN BANDS: a golden-olive algae/wave-wash stripe at the
waterline (#997839 at (55,600), #BBA879 higher at (60,450)) and a wet-dark foot right at
contact (#8D7750 at (40,590)). In shadow they go genuinely deep — #191A17 at (1400,447) —
but the shadow side of the island in the aerial shows the floor for open-sky shade: rocks at
(1090,760) still read #525656, a mid blue-grey, never black, because the sky fills them.

In the aerial the boulders stop being props and become a LANDFORM: talus aprons. At the base
of promontories, tumbled block-shelves run 8-25 m out from the cliff foot (left group spans
orig x 230-500, y 560-760). Lit tops are pale neutral grey (#D6D6D2 at (280,630), #D7DBDA at
(310,681)) — a touch cooler and greyer than the cove sand — wave-washed ledges carry an
olive-gold cap (#A39A53 at (325,647), #998870 at (340,664)), and half-submerged blocks go
wet-brown (#50402E at (430,749)). Every rock that touches surf wears a white foam collar
(#EAF0ED at (445,749); still visible in shade as #B9C2CA at (385,766)), and the submerged
part of the shelf turns the water a distinct milky green-teal (#03706F at (445,783)) that
is neither the deep blue (#012F4A at (295,749)) nor the cove turquoise. Critically, the
aprons are CLUSTERED: three or four dense groups at promontory feet and re-entrant corners,
with long stretches of clean cliff-into-water between them. Nothing about their spacing is
even.

## Constituent features

1. **Dry coral-rubble sand field** — the main beach body, pale warm cream, coarse speckle.
   `colour:` #F1E2CB (241,226,203) cove (420,480); #F6EDDD (246,237,221) (420,508);
   #F9EBD7 (249,235,215) (660,488); #EEE0CC (238,224,204) (390,486); dappled-shade floor
   #EBDDC5 (235,221,197) (490,470) — shade barely darkens it, the speckle carries the read.
   `pattern:` isotropic speckle, grain clusters 5-20 cm (1-2 px at ~10 cm/px), aperiodic,
   ~10-15% of pixels are darker flecks; plus metre-scale value undulation (footprint/ripple
   relief reads as soft 30-60 cm blotches, not lines).
   `pbr:` albedo 0.75-0.88, roughness ~0.85-0.95 (zero specular streaking anywhere on dry
   sand, completely diffuse), no SSS visible at this distance, opaque. Evidence: the dry field
   shows NO sun highlight gradient across its width — pure Lambertian falloff.
   `edges:` meets cliff foot in a soft sand-pile ramp with debris; meets wet band at the
   swash line (feature 3); meets boulders by burying their bottoms (no gap, no AO trench
   visible at this res, the burial does the grounding).
   `variation:` value varies +-6% at metre scale; hue drifts slightly golder near the
   vegetation line, slightly greyer near water.

2. **Upper-beach golden zone + debris clumps** — a 2-5 m strip below the cliff/vegetation.
   `colour:` zone #C6AE7E (198,174,126) cove (560,468); #C3AB78 (195,171,120) (560,476);
   debris clumps #434346 (67,67,70) at (1180,462) and near-olive #3E3329-family; dappled
   tree shadow over it #52483D (82,72,61) at (540,505).
   `pattern:` clumps 0.3-1.2 m, clustered near the cliff base and around vegetation,
   density falling to zero within ~5 m of the waterline; aperiodic, some clumps paired.
   `pbr:` clump albedo 0.05-0.12, rough matte; zone sand same PBR as feature 1, just a
   darker/warmer albedo.
   `edges:` clumps sit ON the sand with tiny dark contact; the golden zone fades into the
   cream field over ~1 m, no line.
   `variation:` the gold zone widens where paths/wear would be (below the tent, toward the
   jetty root) — reads as compaction/mixing with cliff fines.

3. **Wet band + swash line** — the waterline signature.
   `colour:` swash line #F1E3D2 (241,227,210) at (660,520); wet band top #D7B998
   (215,185,152) (420,520); wet band body #947D62 (148,125,98) (420,524); #C0A991
   (192,169,145) (660,524).
   `pattern:` band 0.8-1.3 m wide following the waterline exactly (8-14 px at beach
   distance); the swash line is 10-20 cm, brighter than BOTH neighbours; band edges gently
   scalloped at 2-5 m wavelength, not straight.
   `pbr:` wet sand albedo drops to ~0.5-0.6 of dry and warms; roughness drops hard — the
   wet band shows a faint vertical sheen where it faces the sky. Estimate roughness
   0.3-0.45, specular normal. Evidence: the band reads slightly lighter at grazing view
   near the jetty (sky sheen) while being darker face-on.
   `edges:` top edge = the bright swash line (a hard 1-px value pop); bottom edge dissolves
   into the glassy film with no boundary at all.
   `variation:` width varies with beach slope; darkest immediately below the swash line,
   recovering slightly toward the film zone.

4. **Glassy film zone (mm-deep water over sand)** — 1-3 m of mirror-skinned sand.
   `colour:` #C2C8A9 (194,200,169) at (420,540); #C2C3A7 (195,195,167) (420,536);
   #A0BB9E (160,187,158) (660,504); #A4C1A9 (164,193,169) (660,508); darker streaks
   #9BA282 (155,162,130) (420,548).
   `pattern:` sand texture still visible but softened; long horizontal mirror-streaks of
   the cliff and sky cross it; green shift +10-20 in G channel relative to wet sand,
   luma ~20% below dry sand.
   `pbr:` this is water optics, not a sand material: near-zero roughness film, Fresnel
   reflection of cliff/sky at grazing angle, sand albedo underneath at ~95% visibility.
   `edges:` shoreward it IS the wet band's lower edge; seaward it deepens into feature 5
   with no line — the reference has NO white contour at depth zero.
   `variation:` streak direction follows view-reflected geometry; patchiness follows
   micro-topography of the sand.

5. **Submerged sand ramp** — sand seen through 0.1-2 m of water.
   `colour:` #64A486 (100,164,134) at (420,576); #56A78A (86,167,138) (420,588);
   #4B8668 (75,134,104) (420,572); by ~2 m depth #1A8996 (26,137,150) (660,596);
   caustic-bright patches #75B9A6 (117,185,166) (420,596).
   `pattern:` hue walks cream -> sage green -> turquoise -> teal over roughly 5-10 m of
   plan distance; ripple-lensed caustic mottling 0.3-1 m all over it.
   `pbr:` water column does the work; the sand's own darkening should be mild (the
   project's GROUND_DEEP 1.9:1 rule agrees with the reference).
   `edges:` continuous with feature 4; interrupted by boulder feet which darken it locally.
   `variation:` greener where sand, bluer over the rock shelf; brightness follows depth.

6. **Cove cliff-foot boulders** — tumbled blocks where the wall meets sand and pool.
   `colour:` lit face #EDE0C7 (237,224,199) at (110,530) — matches dry sand/cliff; neutral
   lit #A09785 (160,151,133) at (1610,410); tan-gold wash #BBA879 (187,168,121) (60,450);
   deep shade #191A17 (25,26,23) (1400,447).
   `pattern:` sizes 0.5-3 m, rounded-blocky (rounded edges, flat cleavage facets still
   legible — NOT spheres, NOT sharp talus); clustered 2-6 at wall re-entrants, half-buried
   in sand at the beach ends, standing in water at the cove mouth corners; larger blocks
   lower, smaller rubble filling gaps.
   `pbr:` albedo 0.55-0.85 by stain state, roughness 0.8-0.95, low specular; no sheen on
   any lit face. Evidence: boulders show plain diffuse gradients, no rim highlights.
   `edges:` against sand — buried bottoms, sand piles up-slope of each; against water —
   the stain-band stack of feature 7; against cliff — visually continuous, same material.
   `variation:` roundness increases toward the water; tone runs bleached (top) ->
   cliff-cream (faces) -> stained (foot).

7. **Boulder waterline stain stack** — the three-stripe signature at rock/water contact.
   `colour:` gold-olive algae band #997839 (153,120,57) at (55,600); wet foot #8D7750
   (141,119,80) (40,590); aerial equivalents: olive cap #A39A53 (163,154,83) (325,647),
   wet dark #50402E (80,64,46) (430,749), #584C3D (88,76,61) (445,732).
   `pattern:` horizontal bands hugging sea level: bleached above ~1 m, gold-olive from
   ~0.8 m down to ~0.15 m, wet-dark below that into the water; band edges broken at
   10-30 cm scale, never a clean line.
   `pbr:` algae band roughness ~0.6 with slight darkening when splashed; wet zone
   roughness ~0.25-0.4, visibly darker (~45% of lit face) and faintly reflective.
   `edges:` the wet-dark zone continues under the surface and is what visually "plants"
   every rock in the water.
   `variation:` band height tracks exposure — wider on the seaward faces, thinner inside
   the cove.

8. **Aerial talus aprons + submerged shelf** — boulder fields as landform.
   `colour:` lit tops #D6D6D2 (214,214,210) (280,630), #D4CDC1 (212,205,193) (310,630),
   #D7DBDA (215,219,218) (310,681); shadow-side rocks #525656 (82,86,86) (1090,760);
   shelf water #03706F (3,112,111) (445,783), #026A75 (2,106,117) (430,800) vs open deep
   #012F4A (1,47,74) (295,749).
   `pattern:` aprons 8-25 m wide, at 3-4 promontory feet and re-entrant corners only;
   blocks 3-12 m; big-blocks-outward grading; long clean cliff-water stretches between
   groups. Aperiodic and CLUSTERED — the anti-pattern is even spacing.
   `pbr:` as feature 6; the shelf-green water is depth + sand/rock substrate, not a
   material change.
   `edges:` apron merges up into the cliff base scree; outward edge is where foam lives.
   `variation:` sun side pale grey-white; shade side mid blue-grey (NEVER black — sky
   fill floor ~#525656).

9. **Foam collars & surf around rocks** — white lace wherever rock meets moving water.
   `colour:` lit foam #EAF0ED (234,240,237) at (445,749); aging foam #ADB1B0 (173,177,176)
   (355,698); shaded foam #B9C2CA (185,194,202) (385,766); streaky mix #81949E (415,766).
   `pattern:` collars hug each emergent rock (0.5-2 m wide), then trail off-shore as
   broken arcs 5-15 m long; 2-3 concentric fading rings around apron toes; patchy, follows
   the rocks not the contour.
   `pbr:` pure unlit-looking scatter, albedo ~0.9, roughness 1; in shade it takes the sky
   colour (blue-grey) — it is lit, not emissive.
   `edges:` sharp against dark wet rock (max local contrast in the whole aerial), soft
   dissolving outer edge into shelf-green.
   `variation:` density scales with exposure — heavy on the open coast, a single quiet
   swash line inside the cove. The cove has NO foam collars, only the beach swash.

10. **Grounding accessories** — burial, sand tails, contact darkening.
    `colour:` sand piled at rock feet stays feature-1 cream; the contact shows as a 5-15 cm
    darker seam (sampled within the #8D7750 foot tones).
    `pattern:` every beach rock is 15-40% buried; up-drift sand tails; no rock in the
    reference sits ON the surface tangentially.
    `pbr:` n/a (geometry/placement feature).
    `edges:` this IS the edge feature: rock-sand contact is always either burial or shadow.
    `variation:` burial fraction increases with distance from the cliff (older falls).

## Signature cues (ranked)

1. **The five-band shoreline sequence** (dry cream -> bright swash line -> dark wet band ->
   green glassy film -> submerged ramp). This single gradient IS "beach" from any distance.
   Our render has none of it — dry sand cuts straight to deep-blue water.
2. **Boulders are cliff-coloured** (#EDE0C7 lit / #D6D6D2 aerial), separated from the wall
   only by waterline stain bands, and NEVER black in open shade (floor #525656). Our render's
   rocks are smooth charcoal eggs — the single worst tonal error in either shot.
3. **Foam collars on every surf-washed rock** with sharp inner edge against wet-dark rock —
   the highest-contrast event in the aerial. Ours have zero interaction with the water.
4. **Clustered talus aprons at promontory feet**, blocks 3-12 m, big gaps of clean cliff
   between groups, over a milky green shelf. Ours are evenly-strewn solitary pairs.
5. **Coarse pebble speckle in the dry sand** (5-20 cm, visible at cove-camera range). Our
   sand is a flat untextured ramp.

## Delta vs current render (worst first)

Render samples: ue01 scanline x=120: dry strip #4F4B43..#554D42 (y 548-575), then an abrupt
3-px jump into slate #3A3F4C and navy #0C2541. ue02: rock lit face #2A2E30-#B2B8AC (one
lucky top), rock body/shade #030F22 at (1330,770), #132234 at (455,650).

1. **Coast rocks read as black rubber eggs.** Perfectly smooth squashed spheres (zoom crop of
   ue02 (1250,600)-(1550,850) shows unbroken specular-gradient blobs), tone #122536-#030F22
   against a #D-range cream cliff. Reference law: rock == cliff family, shade floor #525656.
   Three simultaneous failures: silhouette (no facets), material (constant dark-reading
   colour, no stain bands), lighting (shadow side crushes to black — no sky fill reaching
   them or AO crushing).
2. **No wet band, no swash line, no glassy film.** The dry-sand-to-water transition happens
   in under 3 px. This deletes the beach's identity even at ue01's low camera.
3. **No foam interaction with rocks.** ue02's surf ring runs under the eggs unperturbed;
   rocks look composited on top of the water.
4. **Rock placement is even and solitary.** Regular necklace spacing around the island — the
   exact one-frequency tell CLAUDE.md rule 1 warns about. Reference clusters 3-10 at
   promontories with long clean stretches.
5. **Sand has zero texture.** No speckle, no metre-scale undulation; ue01's beach is a flat
   two-tone ramp (#4F4B43 / #3E4752 bands). Also its value is far too dark even granting
   cliff shadow — reference dappled-shade sand holds #EBDDC5.
6. **No debris clumps / upper-beach zone.** The beach is one material to the cliff foot.
7. **No talus aprons in the aerial** — cliffs drop into water with no fallen-block shelves,
   so no shelf-green water either (present teal ring is depth-only and follows the contour
   evenly — another one-frequency read).

## Implementation plan (ordered by visual leverage per effort)

All file paths below are under `C:\Users\User\Desktop\seaplane-vr-game\scripts\unity_bridge\`
unless marked Unity. Every new literal goes through the cfg/JSON table per project rules.

1. **Rebuild M_Coast_Rock as a real graph** (features 6, 7, 8 tone) — **M**, highest leverage.
   File: `place_foliage.py` (the material is built inline there, lines ~200-224) — better,
   MOVE it into `make_materials.py` beside `build_ground` so it shares `tonal_noise` and the
   wet-band pattern already proven on the limestone (lines 845-853).
   Graph: base colour lerp(LIME_GREY, LIME_CREAM, tonal_noise(wp_m, ~0.25/m, 3 lvls)) so it
   lands in the #C8BCA4 family; multiply a slope term (saturate(N.Z) -> +10% toward
   #D6D6D2 pale on tops, aerial evidence); stain stack keyed on world Z exactly like the
   limestone wet band: z in [0.15, 0.9] m lerp toward gold-olive (0.31, 0.24, 0.10)
   [#997839/#A39A53 family] with a 2-octave breakup mask; z < 0.15 m lerp toward wet-dark
   (0.10, 0.08, 0.06) [#50402E family] AND drop roughness to 0.35 there (constant 0.95
   elsewhere). Params: `rock.stainTop`, `rock.stainBot`, `rock.wetZ`, colours — all in cfg.
   Verify: re-render ue02, crop (1250,600)-(1550,850): lit rock top must sample within
   ±12/255 of #C8C4B4; NO pixel on an open-shade rock below (60,60,60); the waterline
   stripe must be visible as a distinct darker band on every emergent rock.

2. **Ground wet band + swash line in M_Island_Ground** (feature 3) — **S/M**.
   File: `make_materials.py`, `build_ground()` (lines 874-912). Mirror the limestone wet
   band: mask = 1-smoothstep(z, wetZ0, wetZ1) with wetZ0=0.05, wetZ1=0.45 m; inside it
   multiply colour by (0.62, 0.58, 0.52) — takes GROUND_SAND to the #947D62/#C0A991 family —
   and lerp roughness 0.9 -> 0.38. Swash line: a band-pass on z (smoothstep(0.40,0.46) *
   (1-smoothstep(0.46,0.55))) ADDS +0.05 brightness — one bright 10-20 cm contour. Break
   both edges with the existing GROUND_NOISE mottle so no straight line survives.
   Cfg keys: `ground.wetZ0/wetZ1/wetMul/wetRough/swashZ/swashGain`.
   Verify: ue01 vertical scanline through the shoreline (x~120): must show dry plateau,
   a single-pixel-bright swash pop, a ~25-35% darker band 8-14 px wide, THEN water. Compare
   against ref scanline x=420 y 476-548 shape.

3. **Generated sand speckle albedo + normal** (features 1, 2) — **M**, the untapped-lever
   item. New script or a `make_textures.py` section: PIL, DeterministicRng-style seeded,
   1024x1024 tiling over 2.0 m: (a) albedo: base #EFE1CC, 12% of area darker flecks
   (#C9B896..#8F8266) as 1-6 px stamps (5-15 cm), 2% near-white shell pops #FBF3E4; (b) a
   second octave of 30-60 cm soft value blotches ±5% for footprint-scale relief; (c) normal
   map derived from the same height field (fleck bumps ~5 mm, blotches ~3 cm), amplitude
   modest — the reference reads relief mainly as value, not shading. Export PNG (albedo) +
   PNG normal to the same import path the seabed EXR uses; sample in `build_ground` by
   world XY / 2.0 m, gated by VertexColor.R (sand mask) so the seabed/reef end stays clean.
   Verify: ue01 crop of the beach strip at 3x must show resolvable speckle where the ref
   does; `shot_stats.py` banding metric on the beach region should rise from ~0.
   Also verify no visible 2 m tile repeat along the beach (rule-1 check).

4. **Boulder prototype meshes replace engine spheres** (features 6, 8 shape) — **L**
   (Unity geometry cycle, ~25 min). Unity file:
   `C:\Users\User\Desktop\Seaplanes\Assets\Seaplanes\Runtime\World\TreeProto.cs` pattern — add
   a `BoulderProto`: icosphere ~320 tris, per-vertex radial displacement from DeterministicRng
   (±18%, 2 octaves), 3-4 flat cleavage facets cut by plane-snap, bottom flattened; 3 variants
   from 3 seeds. Bump CodeVersion, re-export glTF; `place_foliage.py` swaps SPHERE for the
   proto in the `coastrocks` build() call, keeps lift=-0.30, DROPS squash (the proto owns its
   proportions), adds per-instance yaw + scale jitter 0.6-1.6 from the scatter CSV row id.
   Verify: ue02 rock zoom — silhouettes must show facet breaks, no two adjacent rocks with
   identical outline; ue01 right-corner mound must read blocky.

5. **Cluster the coast-rock placement** (features 8, 10) — **M** (placement logic or Unity
   scatter regen). Whichever side owns the coastrocks CSV: resample into 3-5 cluster sites at
   promontory convexities (plan-curvature maxima of the coastline), 4-10 rocks each with
   radius falling off from a big anchor block (3-12 m aerial scale), plus a small
   half-buried population (0.5-1.5 m) on the cove beach near the wall feet; DELETE the
   evenly-spaced necklace. Also add a beach-debris scatter: 20-40 clumps 0.3-1.2 m, dark
   matte olive-grey (#3E3A32 constant material), confined to within ~5 m of the cove cliff
   base (feature 2).
   Verify: ue02 — count rock groups (want 3-5, not a ring); nearest-neighbour distances must
   be visibly non-uniform. ue01 — small dark clumps visible on the upper beach only.

6. **Foam collars: paint on the rock + stamp the seabed** (feature 9) — **M**.
   Two halves. (a) On-rock collar in the new M_Coast_Rock: band-pass on z around sea level
   (z in [-0.05, 0.30]) lerping base colour toward (0.88, 0.92, 0.90) [#EAF0ED], broken by
   the same 2-octave mask style `make_water_simple.py` uses for surf breakup (lines 298-325)
   so the collar is lace, not a ring. It must be LIT colour, not emissive — shaded-side foam
   reads #B9C2CA in the reference. (b) Water-side: a Python pass that stamps Gaussian shallow
   bumps (raise seabed to ~-0.4 m over each rock's footprint radius) into the seabed height
   data before `T_Island_SeabedHeight` import — the existing depth-gated surf
   (`make_water_simple.py` lines 249-325) then breaks around every rock for free, with its
   breakup noise already in place.
   Verify: ue02 crop at a cluster: white lace touching each emergent rock, sharp against the
   rock's wet-dark band, dissolving outward; surf no longer passes under rocks untouched.

7. **Glassy film zone tint** (feature 4) — **S**. File: `make_water_simple.py`. At near-zero
   depth the water colour/opacity ramp should head toward desaturated sand-green
   (0.58, 0.60, 0.47 -> #C2C8A9 family) rather than white or navy, keeping opacity near
   WATER_OPACITY_MIN so the (soon textured) sand shows through; ensure the surf term stays
   gated OFF at depth~0 inside the cove (it already is — keep it that way, the cove's only
   white is the beach swash line on the SAND side).
   Verify: ue01 shoreline scanline: between wet band and teal there must be a >=6 px zone
   whose G channel exceeds R (green shift) with luma between the two — compare ref x=420
   y 532-548.

8. **Shelf-green water over talus aprons** (feature 8 water) — **S**, mostly free after 6b:
   the stamped shallow shelf drives the existing depth ramp toward turquoise. Check the ramp
   hue at 1-3 m depth against #03706F/#026A75; adjust the depth-ramp mid colour cfg if it
   overshoots toward cove-cyan.
   Verify: ue02 — a distinct milky green halo around each rock cluster, clearly different
   from both the deep navy and the even contour ring.

9. **Rock shade floor / sky fill audit** (cue 2) — **S** diagnostic, param fix in
   `build_level.py` (skylight/fill) only if step 1's material rebuild still leaves open-shade
   rocks below (60,60,60). Do this AFTER step 1 — today's black eggs conflate material and
   light, and per project rules causality needs one change per cycle.
   Verify: sample the shadow-side cluster in ue02: median must land in the #4A5058 band,
   ±15, matching ref (1090,760) #525656.

Suggested cycle order given the one-change-per-cycle rule: 1 -> 2 -> 3 -> 6 -> 4 -> 5 -> 7/8
(params can share a cycle) -> 9. Steps 1+2 alone should flip both signature cues 1 and 2.
