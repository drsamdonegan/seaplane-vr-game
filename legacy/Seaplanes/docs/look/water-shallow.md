# Lagoon shelf, shallows & surf

Analyst read of `docs/reference/ideal/ideal-01-island-from-sea.png` and
`ideal-04-aerial-into-cove.png` (both 1672x941). All colours below are real pixel samples
(3x3 or 5x5 box means) at the stated coordinates. Scale calibration: in ideal-04 the
aircraft wingspan (12 m) spans ~344 px, so ~29 px/m in the cove mid-ground; in ideal-01 the
island (~500 m) spans ~1385 px, so ~0.36 m/px at island distance.

## What the reference actually shows

The turquoise collar is not one colour and not one lerp. It is a three-stage ladder whose
middle stage is GREEN, not cyan. Read the transect in ideal-04 from the beach out: dry sand
`#f1d5b5`, then a wet-darkened band `#ceb38f`, then sand seen *through* a skin of water at
`#7fb390` — a pale sage where the sand albedo still dominates — then the water takes over
and the colour dives through emerald `#49a67f` at ~1.5 m and `#088260` at ~2 m. Red is
extinguished almost immediately (R goes 127 → 8 within about two metres), but green holds
above 100 until roughly 4 m. Only past the shelf edge does blue win: `#027572` teal at 3 m,
`#013b53`/`#044153` steel at 5-6 m, `#00355c` navy at 10 m+. A single shallow→deep lerp
cannot produce this: the path in RGB space bows hard through the green corner. That bow IS
the "tropical water" read, and it is the first thing a colourist would flag.

The second thing the frame shouts is transmission. Over the whole shelf — a band roughly
15-25 m wide in the cove — the seabed is plainly visible. It shows as two superimposed
patterns: a bright caustic net (cells ~0.3-0.7 m, peaks sampled at `#d0fdd7`, i.e.
near-white with a green cast, mean of the field `#3f916f`) and a soft dark mottle of
seagrass/rock patches 2-5 m across, sampled at `#285335` against inter-patch sand at
`#3c7f59`. Crucially the dark patches are only ~2x darker than their surroundings — the
water column mixes toward them, it does not punch black holes. The caustic net dies with
depth and is effectively gone past ~4-5 m, which is what makes the shelf edge legible.

Surf is two entirely different phenomena on the two frames. Inside the sheltered cove
(ideal-04) there is almost none: a scalloped foam *lace* 3.5-5 m wide riding up the sand at
the waterline (mean of the lace zone `#d1ba97`, peaks a true `#fffff9`), and at the cliff
feet only a thin 1-2 px bright contact line (`#cbb78d` at 1125,240). On the exposed
open-sea side (ideal-01) the cliff feet wear a heavy agitated collar: a turbulent zone
~20-45 m wide of swirled white filaments over emerald pockets, with the dense white core
some 15-25 m wide. The foam's bright streaks peak at pure `#ffffff` — brighter than the
horizon sky, which samples `#bccfe5` — while foam strands curving into cliff shadow drop to
`#484748`. Beyond the collar, detached streaky wisps (`#babab8` at 280,630) form a broken,
partial second line roughly parallel to shore. On the island's shadow side the same surf
exists but reads as dim grey-blue streaks (`#08253d`) on near-black navy (`#001634`) — the
foam is lit by sky only, and it still reads because it is *streaky*, not because it is
bright.

## Constituent features

1. **Depth colour ladder (the turquoise collar proper)** — the water colour as a function
   of depth, from awash sand to open navy.
   `colour:` sampled ladder in ideal-04 —
   `#7fb390` RGB(127,179,144) @ (1450,725) ~0.3-0.5 m;
   `#49a67f` RGB(73,166,127) @ (1400,400) ~1.5 m;
   `#088260` RGB(8,130,96) @ (900,240) ~2 m;
   `#027572` RGB(2,117,114) @ (1150,500) ~3 m;
   `#048483` RGB(4,132,131) @ (900,300) ~3-4 m;
   `#044153` RGB(4,65,83) @ (800,600) ~6 m;
   `#00355c` RGB(0,53,92) @ (650,600) ~10 m.
   `pattern:` monotone in depth but NOT linear in RGB; the G-dominant emerald stage occupies
   roughly 1-4 m; shelf band 15-25 m wide in the cove, up to ~60 m on the aerial's west
   apron. Aperiodic plan shape — it follows bathymetry exactly.
   `pbr:` this is transmitted light, not surface albedo: treat as opacity+colour of the
   water volume. Evidence: sand texture is legible through stage 1-2, so opacity there is
   low (~0.1-0.4); by 6 m nothing transmits (opacity ~1). Surface roughness stays glassy
   (~0.02) — glints are sharp points, not smeared.
   `edges:` inner edge dissolves into the waterline lace; outer edge is a fairly quick
   1-2 m colour rollover at the shelf break, softened by ripple.
   `variation:` ripple perturbs the apparent depth by ±1-2 m in ~1-3 m bands (visible as
   colour wander on the shelf); no hue variation beyond the depth law itself.

2. **Caustic sun-net on the seabed** — bright cellular network focused on the sand.
   `colour:` peaks `#d0fdd7` RGB(208,253,215) (brightest of box 1300,330-1550,470); field
   mean `#3f916f` RGB(63,145,111); darkest cell interior `#0f210b`.
   `pattern:` cellular/Voronoi-like net, cell size 0.3-0.7 m (8-20 px at 29 px/m),
   aperiodic, isotropic, densest at 0.5-2 m depth, extinct past ~4-5 m.
   `pbr:` additive light on the seabed, not a surface property. Peaks approach diffuse
   white — evidence: they are brighter than dry sand in the same frame yet carry a green
   cast from the water column.
   `edges:` individual cells are crisp (1-2 px) but the net as a population fades smoothly
   with depth.
   `variation:` cell brightness varies ~4x across the field; net contrast falls with depth
   before density does.

3. **Seagrass / rock seabed mottle** — soft dark patches under the shelf water.
   `colour:` patch `#285335` RGB(40,83,53) @ (1380,365); inter-patch sand-through-water
   `#3c7f59` RGB(60,127,89) @ (1500,380); near-cliff seabed rock `#302c20` @ (1330,150).
   `pattern:` blobby patches 2-5 m across (60-150 px), clustered toward the cliff feet and
   the shelf edge, sparser on open sand; aperiodic, unoriented.
   `pbr:` seabed albedo difference of only ~2:1 vs sand (matches the paid-for lesson at
   `make_materials.py` GROUND_DEEP: submerged rock beside sand is not 4.5 stops apart).
   Zero specular of its own — everything glossy belongs to the surface above.
   `edges:` soft, 0.3-1 m feather — the water column blurs them; never a hard silhouette.
   `variation:` patch density increases toward rock; patch hue drifts olive→dark green.

4. **Waterline foam lace (sheltered shore)** — scalloped arcs of thin foam riding the sand.
   `colour:` zone mean `#d1ba97` RGB(209,184,151) (box 1050,750-1250,880), peaks `#fffff9`;
   individual lace `#dcc3a1` @ (1075,850).
   `pattern:` nested scalloped arcs parallel to the waterline, band 3.5-5 m wide
   (100-140 px), arc spacing 0.5-1.5 m, aperiodic and locally curved; also traces a thin
   1-2 px contact line at sheltered cliff feet (`#cbb78d` @ (1125,240)).
   `pbr:` thin translucent foam: albedo ~0.75-0.95, roughness ~1 (no glints on the lace
   itself), opacity of each arc ~0.3-0.8 — sand shows through between filaments.
   `edges:` seaward edge feathers out over ~1 m; landward edge is the wet-sand line.
   `variation:` arc completeness varies — some arcs are broken chains of dashes.

5. **Wet sand band** — the darkened strip between dry sand and the water.
   `colour:` dry `#f1d5b5` RGB(241,213,181) @ (1180,840) → wet `#ceb38f` RGB(206,179,143)
   @ (1120,820): a uniform ~15-20% darkening with blue dropping most (B x0.79, R x0.85),
   so the wet band is slightly warmer/more saturated, not grey.
   `pattern:` band 1-3 m wide following the waterline; smooth, unbroken.
   `pbr:` darkened albedo plus a slight specular lift (a faint sheen along the lace edge);
   roughness drops modestly (~0.9 → ~0.6). Evidence: the band is darker yet carries thin
   bright reflections of the lace.
   `edges:` upper (dry) edge soft over ~0.5 m; lower edge merges into awash sand.
   `variation:` width breathes along the beach with local slope.

6. **White surf collar at exposed cliff feet** — the heavy agitated ring of ideal-01.
   `colour:` sunlit foam peaks `#ffffff` (box 230,590-520,880 brightest); typical bright
   wisp `#babab8` RGB(186,186,184) @ (280,630); streak `#a29493` @ (305,670); foam in cliff
   shadow `#484748` @ (620,860); emerald pockets inside the collar `#045766` @ (430,830)
   and `#2b6a6a` @ (500,880); horizon sky for comparison `#bccfe5` @ (1200,80) — foam
   peaks EXCEED sky brightness.
   `pattern:` turbulent zone 20-45 m wide (measured ~120 px normal to shore at ~0.36 m/px),
   dense white core 15-25 m; structure is STREAKY-SWIRLED, filaments 1-4 m long that curl
   around boulders — not cellular static, and at no point a constant-width ring. Foam
   clusters where cliff plan is convex (headlands) and thins in re-entrants.
   `pbr:` foam albedo 0.7-1.0, roughness ~1, fully opaque at the core, filament opacity
   falling to ~0.2 at the fringes. Evidence: no glints on foam; it goes matte grey in
   shadow instead of going dark like water.
   `edges:` contact with rock is bright and hard (1 px); outer edge dissolves over
   10-20 m into detached filaments; between filaments the emerald pockets show through.
   `variation:` collar width and whiteness scale with exposure — massive on the SW swell
   side, nearly absent inside the cove; brightness modulated by cliff shadow.

7. **Outer foam wisps / second line** — detached streaks seaward of the collar.
   `colour:` `#babab8` @ (280,630) sunlit; fades toward water `#0f406d` (open navy beyond,
   @ 210,840).
   `pattern:` broken, streaky filaments roughly shore-parallel, 5-20 m seaward of the
   collar's outer edge; a partial line, maybe 30% coverage, never continuous.
   `pbr:` as feature 6 but opacity 0.1-0.5 — the sea colour reads through every wisp.
   `edges:` all edges soft/feathered; filaments taper to nothing at both ends.
   `variation:` present only off exposed headlands; absent inside the cove entirely.

8. **Shadow-side surf** — same collar where the island blocks the sun (ideal-01 east).
   `colour:` foam streak `#08253d` RGB(8,37,61) @ (1525,585) on navy `#001634` @ (1560,640)
   — the streak is only ~2-3x the luminance of the water around it.
   `pattern:` same streaky filament structure as feature 6 at ~40% the width.
   `pbr:` sky-lit only; reads by structure and slight brightness, never by whiteness.
   `edges:` low-contrast throughout; still visibly attached to the cliff toe.
   `variation:` this is the proof that surf must be lit geometry-aware — a constant-colour
   foam term would glow incorrectly here.

9. **Shelf-edge transition** — where the collar hands over to open sea.
   `colour:` `#048483` → `#013b53` @ (900,300)→(900,550) over ~7 m; open navy `#01365f`
   @ (400,600); deep shadowed `#01446f` @ (250,500).
   `pattern:` follows the bathymetric contour; rollover completes within 1-2 m of depth
   change but several metres of plan distance; softly ragged from surface ripple.
   `pbr:` opacity reaches ~1; from here out the surface is all reflection + glints.
   `edges:` no hard line anywhere — the ladder simply exhausts its green.
   `variation:` on the aerial, the collar's plan width varies ~3:1 around the island
   (widest over the west apron); a constant-width ring is the giveaway of a fake.

## Signature cues (ranked)

1. **The green stage.** Between ~1 and ~4 m the water is G-dominant emerald
   (`#49a67f`, `#088260`), not cyan and not blue. Our render skips it entirely — the ue02
   collar samples `#56a1a9` / `#026d85`, cyan-blue straight to navy. Missing.
2. **Seabed transmission.** Sand + caustic net + soft seagrass mottle visible through the
   first 3-4 m of water. Our renders show zero seabed anywhere. Missing.
3. **Foam brighter than the sky, and streaky.** The exposed collar peaks at `#ffffff`
   > horizon sky `#bccfe5`, built of curling filaments, width varying 3:1 with exposure.
   Ours is uniform white speckle-static in a constant ring. Wrong structure.
4. **Sheltered vs exposed asymmetry.** Heavy collar on the swell side, a 1-2 px contact
   line inside the cove. Ours treats every shoreline identically. Missing.
5. **Wet sand line + scalloped lace.** The 3-stage beach handoff (dry / wet / lace / awash).
   Ours has a hard polygon waterline. Missing.

## Delta vs current render

Sampled from `ue01-cove-from-water.png` and `ue02-island-from-sea.png` (1920x1080).

1. **No green stage in the ladder (worst).** ue02 collar: `#56a1a9` RGB(86,161,169)
   @ (420,660), `#026d85` RGB(2,109,133) @ (700,760). Both are B>G cyan. The reference
   shelf at equivalent depth is `#49a67f` — G exceeds B by ~40 points. The single
   shallow→deep lerp in `make_water_simple.py` (shallow constant 0.20,0.76,0.70 → deep
   0.028,0.062,0.112) is geometrically incapable of the RGB bow through green.
2. **Seabed invisible; shallows contain black holes.** Inside the ue02 collar there are
   near-black blobs `#000d26` RGB(0,13,38) @ (900,880) where the reference shows soft
   green mottle `#285335` at ~2:1 contrast. No sand, no caustic net reads anywhere in
   either render (the caustic band exists in the material but does not survive to pixels
   at these exposures).
3. **Cove shot has no shallows at all.** ue01: water at the far shoreline samples
   `#5d7b89` and the waterline strip `#20354d` — no depth gradient approaching the beach,
   no lace, no wet band; the beach/water boundary is a hard straight edge. The entire
   element is absent from the closest shot.
4. **Foam is speckle, not structure.** ue02's white dots are uniformly distributed
   point-noise inside the collar — no filaments, no clustering at headlands, no contact
   line at the cliff toe, constant ring width around the island (signature cue 3 and 4
   both fail).
5. **No wet sand line, no lace, no second foam line.** Beach in ue02 meets water at a
   single hard contour.
6. **Collar outer edge too abrupt AND too uniform.** The `#56a1a9` → navy rollover happens
   at constant radius, reading as a bathtub ring rather than bathymetry.

## Implementation plan

Ordered by visual leverage per unit effort. All node work is in
`C:\Users\User\Desktop\seaplane-vr-game\scripts\unity_bridge\make_water_simple.py`
(the live water graph) and `make_materials.py` (M_Island_Ground = seabed/plateau);
generated textures follow the seabed-EXR import path that already exists.

1. **Depth-ramp LUT texture** (feature 1, cue 1) — **M**. Replace the
   shallow/deep `LinearInterpolate` with a `TextureSample` of a generated 256x4 RGB ramp,
   UV = (saturate(depth/30), 0.5), nearest-clamp, no mips (same rule as the seabed EXR).
   Generate with PIL from the sampled stops: 0 m `#b8ac88` (awash) → 0.5 m `#7fb390` →
   1.5 m `#49a67f` → 2 m `#088260` → 3 m `#027572` → 5 m `#0a4a5e` → 6 m `#044153` →
   10 m `#00355c` → 30 m `#01365f`, piecewise-smooth (Catmull-Rom in linear RGB). Keep the
   existing ripple perturbation on the LUT's U instead of the lerp alpha. Stops live in
   `look_tunables.json`, not literals. *Verify:* crop ue02 collar (x 380-760, y 640-800);
   sample 6 points across the band; require G > B at the inner three and a monotonic B/G
   crossover before navy.
2. **Opacity floor + brighter submerged sand** (feature 1+2, cue 2) — **S**. In
   `make_water_simple.py` drop `oplo` 0.22 → ~0.10 and make the opacity alpha use
   depth/8 rather than depth/30 (transmission dies by ~6 m in the reference, far faster
   than the colour ramp saturates). In `make_materials.py` confirm GROUND_SAND reads
   ~0.8 albedo under the shelf. *Verify:* in a re-render of ue02, the shallows between
   collar and beach must show the ground material's sand tone through the water
   (sample > 90 in G at the 0-1 m band); the black blobs `#000d26` must be gone.
3. **Seabed mottle patches** (feature 3, cue 2) — **M**. M_Island_Ground: add a world-XY
   noise (scale ~0.4/m, levels 3, thresholded to blobs 2-5 m) lerping sand albedo toward
   a seagrass green (0.10, 0.20, 0.12) *only* where seabedZ < -0.3 m (the height texture
   is already sampled there for the wet logic; if not, wire it). Clamp contrast at 2:1
   vs sand — the reference never exceeds it. *Verify:* crop the ue02 shelf; patches must
   read `#2x5x3x`-ish green, soft-edged, never darker than half the surrounding water
   value.
4. **Caustic net recolour + rescale** (feature 2, cue 2) — **S**. The caustic band
   (0.5-7 m gate) exists; change its colour from pale cyan to green-white
   (1.1, 1.35, 1.15 pre-exposure, targeting `#d0fdd7` peaks), raise the noise scale so
   cells land at 0.3-0.7 m, and multiply amplitude by the same depth/8 transmission so it
   dies by ~4-5 m instead of 7. *Verify:* zoom crop of shelf at 4x; cell size 10-20 px at
   ue02's framing; peaks must exceed the surrounding water by >= 3x luma and be gone at
   the shelf edge.
5. **Foam restructure: streaks not speckle** (feature 6, cue 3) — **M**. Replace the
   isotropic 2-octave foam-breakup noise with anisotropy: sample the first noise with
   world XY stretched 4:1 (filaments), the second unstretched as a coverage mask, and
   threshold with a soft knee (smoothstep 0.35-0.65) so filaments have taper. Keep the
   depth gate exactly as is (it is a paid-for lesson). Foam colour (1.35,1.40,1.42) is
   already above sky — keep. Add the 1 px contact line: a second term
   `saturate(1 - depth/0.6)` at full white, which also gives the cove its thin lace at
   cliff feet. *Verify:* zoom the ue02 collar 4x — elongated filaments 1-4 m long, not
   dots; measure foam peak luma > horizon sky luma at (960,80).
6. **Exposure mask: sheltered vs exposed surf** (features 6+4, cue 4) — **M**. Generate a
   world-XY exposure texture with PIL (256x256 over the same -400..+400 m box as the
   seabed EXR): for each texel, exposure = how open the up-swell fan is (march the seabed
   height texture 100 m in the prevailing-swell direction ± 60 deg; land hit = sheltered).
   Import alongside the seabed EXR; multiply the surf band *width* (shorec, currently
   12.0) and foam amplitude by lerp(0.15, 1.0, exposure). Swell direction goes in
   `look_tunables.json`. Deterministic — pure function of the height map. *Verify:*
   in ue02 the collar must be visibly 2-3x wider/whiter on the swell side than in the
   cove mouth; in ue01 the cove interior shows only a thin lace line.
7. **Wet sand band** (feature 5, cue 5) — **S/M**. M_Island_Ground: multiply albedo by
   0.82 (B by 0.79) in the band -0.4 m < seabedZ < +0.5 m, soft 0.3 m feather both
   sides, and drop roughness to ~0.6 there. The height texture UV wiring from
   `make_water_simple.py` lines 89-145 is the pattern to copy. *Verify:* crop the ue01
   beach strip: three visible tones (dry / wet / awash), wet ≈ 0.8x dry, no hard edge.
8. **Waterline lace texture** (feature 4, cue 5) — **M**. Generate a tiling 512x512
   grayscale lace texture with PIL (nested broken arcs: threshold ridged noise along one
   axis, tile 6 m). In the water graph, add it as a foam contribution gated to depth
   0-0.8 m, panned slowly (0.05 m/s) along the shore-normal via world-space UV; opacity
   0.3-0.8 per arc. This rides on top of item 5's contact line. *Verify:* ue01-style
   close shot: scalloped arcs 0.5-1.5 m apart in the last 4 m before the sand, sand
   visible between arcs.
9. **Second foam line** (feature 7) — **S** once items 5+6 exist. Add a low-amplitude
   copy of the streak foam gated to a 4-6 m depth window multiplied by exposure²,
   coverage capped ~30%. *Verify:* ue02 swell side shows broken white streaks seaward of
   the collar; the cove shows none.
10. **Shadow-side foam correctness** (feature 8) — **S**. Ensure foam colour is *lit*
    (BaseColor path, not Emissive) so cliff shadow dims it toward `#48-#08` blues as in
    the reference. If foam currently routes through emissive, move it. *Verify:* sample
    foam inside a cliff shadow region of ue02: it must fall below 40% of sunlit foam
    luma while staying above the adjacent water.

Renumbering note for the harness: each item is one render-cycle change; items 1, 2 and 4
together transform cue 1+2 and are the first week's work. Items 6 and 8 are the only ones
introducing new generated textures; both follow the existing seabed-EXR import path and
must be seeded/derived deterministically from config.
