# The Look Bible (date: 2026-09-01)

## Current scope — 2026-09-05

GAME-PLAN and the seven-image style brief in ../seaplane-vr-game/docs/reference/style-2026-09-05/
govern the user's current art target: style/rough shape and high quality, not exact image
composition or island scale. These sampled colours, coordinates and old per-shot sun rules
are historical art diagnostics. Keep their measurements; never move the game sun per view.
Use GAME-RUNBOOK/GAME-STATE for all work order. The older breadth-first plan is background.

## How to use this (historical sampled look study)

Per-element deep files live beside this document (`water-deep.md`, `water-shallow.md`,
`water-pool.md`, `cliffs.md`, `canopy.md`, `veg-ledge.md`, `sky.md`, `beach-rocks.md`,
`seaplane.md`, `camp.md`, `light-grade.md`; critic pass in `REVIEW.md`). This doc is the canon
summary plus the build plan; the deep files hold the full sampled evidence. The execution method
is the breadth-first sweep loop in `docs/goals/breadth-first-plan.md`: max 3 render cycles per
item, park and move on, the picture governs over the metric. Critic-confirmed errors in the deep
files are corrected HERE — where this doc and a deep file disagree, this doc wins.

---

## The ten rules of this look

These are the global laws distilled from `light-grade.md` and the corpus, corrected per
`REVIEW.md`. Each is a gate: it must be checkable on a rendered PNG.

1. **One warm sun, and everything obeys it.** Every sunlit surface sits in a narrow warm band
   H25–45 (the red aircraft is the sole exception): lit limestone `#cfc1aa` near, `#9c9382` at
   700 m, lit sand `#f5ead5`, and none of it clips to white. *Gate: lit-rock samples hold
   R−G ≥ 10; no large surface exceeds V 0.9.*
2. **The sun is frame-LEFT in the aerials** (pixel-verified: frac(luma>160) in ideal-01 water is
   8.25% left third vs 0.25% right; sky at y=30 is (175,202,229) at x=50 vs (116,173,225) at
   x=1600 — `light-grade.md`'s "upper-right" claim is wrong). Every sun-dependent term — glitter
   corridor, rim flash, lateral sky glow, reflection plume — reads ONE sun vector from
   `look_tunables.json`. No baked sun constants anywhere (canopy.md's 64/148 is wrong; use the
   tunables). *Gate: glitter/glow asymmetry matches the light rig's actual lit faces.*
3. **Shade is never desaturated grey.** Near shade multiplies value, RAISES saturation, and keeps
   the local hue (sand shadow `#534637` H32, rock bed-shade `#685c52` H27, red-plane shade
   `#490001` H359); only at range (150–300 m+) does shade go cool steel-blue (`#454950` H218,
   crevice navy `#031325` S0.92). *Gate: no shaded-rock sample at S < 0.08; far shade H190–220.*
4. **Clipping is a privilege of small areas.** Only sea sparkle, foam, the swash line, the
   brightest sand grains, cloud cores, and the cowl bloom may exceed V 0.9 — together 1–9% of
   frame. Cloud whites never reach 255 (max 243–245); cliffs top out ~V 0.82; the red never
   clips — its highlight desaturates to salmon `#f09689`, not white. *Gate: V>0.9 share in
   [1%, 9%]; max cloud value ≤ 245; max-V fuselage pixel keeps S ≥ 0.35.*
5. **Saturation lives in the water; its ladder bows through GREEN.** Deep water saturates as it
   deepens (jade `#539076` → teal `#0d7775` → navy `#001728`), and in the first two ladder stops
   G ≥ B — never a straight sand-to-navy lerp. Rock, sand, sky are all held at S ≤ 0.25; the red
   plane is the single saturated accent. *Gate: cove render contains pixels where G > B;
   S > 0.75 pixels are water + plane only.*
6. **Distance lerps value and saturation toward the horizon-sky colour and kills texture
   contrast — never hue.** Sea hue pinned 206–211 while luma std decays 0.19 → 0.026; the island
   at 700 m is still V 0.61 and warm — the haze works beyond ~1 km, not at 350 m. *Gate: 6-band
   sea-column V profile within ±0.06 of the reference (0.39/0.46/0.51/0.65/0.76/0.85).*
7. **Bright things are lit; emissive things are shadow-gated.** Foam routes through BaseColor so
   cliff shadow dims it (shadow-side surf reads `#08253d` on `#001634`); any emissive glitter
   term is multiplied by the sky-openness/shadow mask — in the pool AND the open sea. *Gate:
   foam or glitter inside cliff shadow ≤ 40% of its sunlit value, never glowing.*
8. **No outlines — every material boundary is a value event.** Wet-sand band `#91b59c`, bright
   swash line, foam collar, golden splash collar, crevice/contact darks, the dark reflection
   pool under the plane. *Gate: a waterline scanline shows the banded sequence
   (dry → swash → wet → film → submerged), never one hard step.*
9. **Two scales minimum, varied expression (TRAPS D1).** Every procedural field carries at least
   two frequencies (glitter 1–1.5 m points in 25–30 m lanes; ripple 0.3–0.7 m bands under 3–6 m
   swell; thin beds in massive bundles; clustered cloud clumps of differing style) AND varies
   how strongly each instance expresses. *Gate: FFT of any field shows a broad/dual spectrum;
   most instances faint, a few emphatic.*
10. **The sky is the quiet zone and the blue channel is constant.** B pinned 215–235 top to
    horizon while R/G climb (desaturation toward white, never a hue drift, never yellow); luma
    std ≤ 0.07; the geometric horizon does not exist — a haze band peaking ~1° above it ramps
    2.5° down into the sea at ≤ 2–3 levels/px. *Gate: per-row B flatness within ~12 levels; max
    row-to-row luma delta < 3 through the horizon region.*

---

## Element canon

### Open & deep water — [water-deep.md](water-deep.md)

The open sea is genuinely dark: median `#00234f` RGB(0,35,79), R pinned at 0, luma median 31 —
and directionally dark: zero sparkle east of frame centre, while a sun-glitter corridor on the
frame-left carries 8–15% white pinpoint coverage (`#c7c7d0` glints, peaks 241) clustered into
25–30 m diagonal lanes. Vertically: thin pale sheen `#dae2e7` at the horizon (~35 px), then the
frame's most saturated azure belt `#015aa5`, then monotonic darkening to cobalt `#002556`. The
shelf drop-off is a drawn line — indigo `#002249` to teal `#014357` in ~15 px (5–8 m). Water in
cliff shadow goes below the open sea's 5th percentile (`#001028`) because it loses its sky.
Cove darks stay teal-leaning (G ≥ 1.5×R), never navy-ink; pool ripples are colour modulation
(`#002436` trough vs `#0b5676` face), almost no glint.
**Signature cues:** zero-R dark side with 0.00% sparkle; the confined two-scale glitter corridor;
azure belt under a thin sheen; the hard shelf line; near-black shadow inlets.
**Highest-leverage deltas:** fog wash destroys the far sea (render luma 203 vs ref 92); no
glitter corridor at all; uniform one-frequency bright mottle where the dark side should be.

### Shallows, shelf & surf — [water-shallow.md](water-shallow.md)

The turquoise collar is a three-stage ladder whose middle is GREEN: sand-through-skin `#7fb390`,
emerald `#49a67f` at ~1.5 m and `#088260` at 2 m, teal `#027572` at 3 m, steel `#044153` at 6 m,
navy `#00355c` at 10 m — R dies within 2 m, G holds past 4 m; a two-stop lerp cannot draw the
RGB bow. The seabed transmits for 15–25 m: caustic net (cells 0.3–0.7 m, peaks `#d0fdd7`) over
soft seagrass mottle (`#285335` vs `#3c7f59`, only ~2:1). Surf is two different phenomena:
exposed cliff feet wear a 20–45 m streaky-swirled collar peaking pure `#ffffff` (brighter than
the sky `#bccfe5`), clustered at headlands and lit — in shadow it drops to `#484748`;
sheltered shores get at most a thin contact line.
**Cove-waterline canon (resolves REVIEW contradiction 3):** the two references disagree; the
ideal-02 read WINS in the cove — the pool is dead calm, ZERO white pixels on pool sand; the
only white at the waterline is the beach-side swash-line pop on the sand material. ideal-04's
scalloped lace is demoted to exposed open-sea beaches only. Record in `DECISIONS.md` (own commit).
**Signature cues:** the green stage; visible seabed with caustics; foam brighter than sky and
streaky; sheltered/exposed asymmetry; the dry→swash→wet→film→submerged beach handoff.
**Highest-leverage deltas:** no green stage (render is cyan-to-navy); seabed invisible with
black holes; foam is uniform speckle in a constant ring.

### Cove pool — [water-pool.md](water-pool.md)

A five-stop ladder walked in thirty metres — sand `#eadeca` continuing underwater as
`#8b9c78`, jade `#539076`, teal `#0d7775` (G ≥ B through here), blue `#023349`, near-black
trough `#001a2c` — warped by interlocking SINUOUS ripple bands, 0.3–0.7 m spacing under a
3–6 m swell grouping. A band is lighter AND less saturated than its trough (`#0b5779` vs
`#002d41`): it shows pale sky, it never paints grey or white. True-white 2 px sparkles cluster
down-sun on band junctions (116 blobs, median 2 px). Reflections are stylised: the red plane
enters the water only as a soft dark plume (10–20% darker, two plane-lengths down-sun), shredded
horizontal slivers, and one razor-thin red glint `#f95e58` at the hull contact; the wall enters
as vertical khaki-green streaks `#316a62` within 10–15 m of its base plus an emerald rim
`#126760`. Beach edge: sand mottling legible 3–8 m out, wet swash line only, no foam.
**Signature cues:** green-middled ladder; sinuous lighter-desaturated bands; sand visible
through the shallows; clustered down-sun sparkle points; the plane sits IN the water.
**Highest-leverage deltas:** every render pixel is B>G blue-grey; posterised one-scale grey
polygons instead of bands; hard beach-to-navy cut; zero sparkle; no plume/glint.

### Slot, entrance channel & arch — *(new; REVIEW gap 1 — no deep file, samples below are canon)*

The winding exit channel in ideal-04's top-left is its own water story, distinct from pool and
sea: a bright teal core `#1ba29a` RGB(27,162,154) at (150,120), emerald `#1d7e55` at shallow
bends (300,60), cyan-blue mid-channel `#1592b4`/`#1f83aa`, paling to `#8ac3c8` where sun hits
shallows at (160,260). The channel narrows between limestone walls that carry the full cliff
treatment (bedding, karst, splash collar); wall shadow drops the water to steel
`#025581`/`#0d5c87` on the shaded side — the colour ladder AND the sky-openness darkening must
both reach the corridor. Dark wall masses `#0d2827`/`#112d22` frame the water. ideal-01 shows
the corresponding surf-filled SW inlet (`#035463` water, `#aeb0b7` foam wisps). The tapered
arch (already built in geometry) must cast a readable shadow band across the channel water and
self-shade underneath (sky-visibility, TRAPS D2). This is the seaplane's way in — it must read
as navigable water, not a crack.
**Signature cues:** channel colour distinct from pool and sea; asymmetric wall shadow on the
water; the arch's shadow crossing the channel.
**Highest-leverage deltas:** untested — verify the corridor inherits items 23/20/39–42 and add
nothing bespoke until a render proves the shared systems miss it.

### Limestone cliffs — [cliffs.md](cliffs.md)

The wall is masonry, not rock-noise: 0.5–3 m courses (rare 4–7 m massive units) in 8–15 m
bundles, chopped every 1.5–5 m by near-vertical joints into flat facets with hard tonal steps —
100 luma inside 12 px, then 20–40 px plateaus (`#e4d7be` → `#856c44` → `#d0ba8d` → `#5c472e`).
Adjacent beds differ 5–25 luma and drift grey↔warm (`#6f6052` vs `#745c44`); partings dip to
`#222222`; karst pitting gives a single sunlit face luma sd ~50. Lit rock averages warm cream
`#c7b89d` (R>G>B by ~15/25) peaking `#e3c9a5`/`#f7e4c7`; cove shade is bounce-warmed neutral
`#31322f`, open-coast shade blue-grey `#313437`–`#646263`. The base: a pale-clay bleached band
(`#ccb896` runs), then a golden splash collar (`#debe9c` → `#c29969` → wet `#9d774c`), black
undercut notches `#32230f`, and talus that is the BRIGHTEST rock in frame (`#eedbcb`).
**Signature cues:** hard tonal steps between flat facets; layers upon layers, each a different
shade; karst grain sd ~50; warm-cream lit / grey shade at 4:1+; splash collar + notches.
**Highest-leverage deltas:** no visible bedding at cove range (one taupe field, sd 23); zero
facets or fine texture ("melted wax"); lit peak `#afae9f` greenish-grey instead of cream.

### Pine canopy — [canopy.md](canopy.md)

The forest is INDIVIDUALS: flattened umbrella crowns of 3–6 lobes, 8–14 m typical (heroes to
20 m), lit lobe tops OLIVE — hue 60–90 with R≈G (`#4c5225`, `#5c6223`) — separated by near-black
wedge shadows (`#152111`, a 3–10× drop). Each crown holds one identity; neighbours step ×3 in
luma and 40° in hue, and ~15% of crowns are properly dark (`#0e1510`). Gaps (15–25% of plateau)
show cream pavement blazing at `#dec9b0` RGB(222,201,176) — sampled at (638,601) in ideal-01,
NOT (617,585) as canopy.md claims (that pixel is dark canopy; REVIEW-verified correction) —
against `#161f10` cast shadow: a 10:1 swing, with pale trunks `#685b4f` visible. The rim is
tufty and open (35–50% sky through the top band), crowns cresting and overhanging the lip, with
a sun-side yellow-green flash `#7e822c` confined to exposed edges. The rim-flash sun vector
comes from the tunables — canopy.md's "elevation 64 / bearing 148" is wrong (REVIEW).
**Signature cues:** lobed umbrellas with black wedges; olive not green; per-crown identity
steps; tufty overhanging rim with sky-through; 10:1 gap floors with trunks.
**Highest-leverage deltas:** venetian-blind disc stripes at one frequency; hue ~120–135 cool
green (G≥2×R); a bare brown scalp ring where the reference interlocks forest and cliff lip.

### Ledge & undergrowth vegetation — [veg-ledge.md](veg-ledge.md)

Wall vegetation rides the wall's HORIZONTAL structure: pines standing on bedding treads,
dark tuft mats fused into under-lip shadow seams (`#162018`), in colonies of 3–8 within 5–10 m
then 15–30 m bare. Density law by wall-height tenth (rim→water): 26/21/7/6/6.5/4/4/5/3/12% —
top-heavy rim spill, sparse mid-wall, near-bare spray zone, basal uptick. Two disjoint palettes:
shade side blue-grey-green `#27312a` (B tracks G, darker than the rock behind); sun side dry
khaki-sage `#726b37`–`#938a46`. One chartreuse accent per frame where sun grazes leaf tips
(`#b7b13a` — translucency, more saturated than the lit core). Wall-base wispy shrubs
(40–60% see-through) and a broken beach-fringe line with dry grass heads `#d0d2be` on sand
`#e0cead`. Joint lines low on the wall carry green-grey stains (`#4c462b`, darkest `#0d1b13`).
**Signature cues:** veg rides the bedding lines; two sun/shade palettes; top-heavy density with
rim spill; every tuft seated by shadow; ragged transparent silhouettes.
**Highest-leverage deltas:** flat identical green stickers floating on a smooth wall; no density
gradient or rim spill; bare wall-base and beach contacts.

### Sky, clouds & haze — [sky.md](sky.md)

The blue channel is constant across the entire sky: (93,162,225) top → (145,181,222) haze —
R climbs +52, B moves 3. Zenith proper extrapolates to ~(85–100,155–170,215–222); the cove
sliver shows real cerulean `#6eaad7`. There is NO horizon line: a milky band ~1.3° tall whose
luma peaks ABOVE the geometric horizon ramps 2.5° down into the sea (max 2 levels/px); the sea
regains `#2b7bc2` saturation only ~70 px below. The sky whitens toward the sun azimuth
(frame-left; R+68 sweep at flat B) but never yellows — warmest haze (220,228,230). A cumulus
street rides the haze top: coverage 6% overhead → 58% at the band, cauliflower tops crisp in
4 px, bases dissolving 10–20 px into the veil, cores never above (243,244,243), shading by
desaturation toward the backdrop blue (gravity-aligned — no sun vector needed inside clouds).
**Signature cues:** cumulus street at the haze line; the swallowed horizon; constant-blue
gradient with real cerulean; sun-side whitening; never-white clouds.
**Highest-leverage deltas:** cove frame shows no sky at all; zero clouds survive to pixels;
the whole sky sits inside the haze gamut (blue gone).

### Beach sand & coast boulders — [beach-rocks.md](beach-rocks.md)

The shoreline is five bands: golden upper zone `#C6AE7E` with dark debris clumps; pale speckled
coral-rubble field `#F1E2CB`–`#F6EDDD` (grains resolve at 5–20 cm); a bright 10–20 cm swash line
`#F1E3D2`; a wet band 25–35% darker and warmer (`#D7B998` → `#947D62`); then a green glassy film
`#C2C8A9` with mirror streaks, dissolving into the submerged ramp (`#64A486` → `#1A8996`).
Boulders ARE the cliff fallen down: lit faces `#EDE0C7` within noise of sand and wall, separated
only by the waterline stain stack (gold-olive `#997839`, wet foot `#8D7750`); open shade bottoms
out at `#525656` sky-fill — NEVER black. Aerial talus aprons are clustered landforms at 3–4
promontory feet (blocks 3–12 m, lit tops `#D6D6D2`), over milky shelf-green water `#03706F`,
each surf-washed rock wearing a foam collar `#EAF0ED` (shaded foam `#B9C2CA` — lit, not
emissive). Every rock is 15–40% buried. (Pixel (280,630) is claimed by both this file and
water-shallow.md — the value `#D6D6D2`/`#babab8`-family is real; don't gate two plans off it.)
**Signature cues:** the five-band sequence; boulders cliff-coloured with a `#525656` shade
floor; foam collars vs wet-dark rock; clustered aprons; coarse sand speckle.
**Highest-leverage deltas:** rocks read as black rubber eggs; sand cuts to water in 3 px; even
necklace rock spacing (the one-frequency tell).

### The red flying boat — [seaplane.md](seaplane.md)

In the cove frame the plane is one paint played from near-white to near-black: cowl bloom
`#fff7f1` → salmon `#f9a08d` → lit red `#e14c42` → crimson `#9c2121` → shade `#370605` →
crevice `#0f0202` (red-biased, never neutral) — gloss paint, roughness ~0.3, saturation inverse
to brightness. **Scope correction (REVIEW gap 3): the blown cream wing-tops are a grazing-angle
effect of THIS shot only. In the aerial (ideal-04) the wing tops read fully saturated red —
`#fb3638` single-pixel at (750,433), the `#f82d31` family — so an aerial render must show
saturated red planform, wing shadow on the water, and the down-sun plume, not cream.** Floats
are warm off-white aluminum (`#f9f9ef` crown / `#d6ccba` flank; the bloom/float-crown swatches
verify as single pixels, not 3×3). Belly shadows over water take teal bounce `#1f4548`. Contact:
no foam collar — a dark teal waterline `#0a4242`, faint streaks `#649090`, and a broken
desaturated reflection smudge (`#364046` with faint red hearts `#745b58`) ~0.8 m deep.
**Signature cues:** the gloss-red tonal ladder; cream floats with dark waterline; the shredded
reflection smudge; teal belly bounce; (cove only) blown wing tops.
**Highest-leverage deltas:** the aircraft renders unlit (every sample under luma 20) — owned by
the sun re-aim + cove fill, NOT by a HeroKey spotlight (REVIEW contradiction 1: light-grade's
diagnosis wins; HeroKey is fallback only); a quarter of reference size in frame; floats black.

### Jetty & tent (camp) — [camp.md](camp.md)

A 23 m plank walk, deck 1.1–1.3 m over the water: pale horizontal over near-black vertical.
In ideal-02 the deck is bleached cream-tan `#e0c19a`–`#f4e5cd` with per-plank wobble; **in
ideal-04 the same deck reads distinctly warmer/darker amber-brown ~RGB(200,140,95) `#c88c5f`
family with R−G ≈ 60 (REVIEW gap 2 — re-verified by mask: the deck band runs (950,450)→(1400,850)
at `#c88a5f`±10). Verify targets must be per-frame: cove-shot median luma 190–245; aerial deck
warm amber, not cream — one wood albedo, two lighting/grade contexts.** Understructure: stringer
band `#060200`–`#2c1a0d`, wet umber piles `#2b1a0c`, bollard-head pairs breaking the silhouette,
strong seams every 1.0–1.3 m. Grounding: dark band → BRIGHT bounce-lit sand slot `#ebe2d0` →
warm penumbra → shadow core `#55533e` changing colour across dry/wet/water; the water darkens
~50% under the deck end and piles continue as blurred teal columns `#0b483f`, with pile shadows
cast onto the seabed through the clear water (ideal-04). Tent: open-gable A-frame ~4 m, lit
khaki slope `#bfa77d` dead flat; shaded interior `#5a4928` MORE saturated than the lit face;
cream bedroll `#ccb386`; ground-shadow pool `#342921` at ~0.21 of lit sand; 1 px guy lines.
**Signature cues:** pale deck over near-black understructure; the lit slot + colour-changing
shadow; open gable with saturated-dark interior and one cream accent; water darkening + pile
columns; loose seam rhythm with bollards.
**Highest-leverage deltas:** the camp is invisible in every render; wood palette mid-dark brown;
tent closed, small, single-colour.

### Global light & painterly grade — [light-grade.md](light-grade.md)

One warm sun, elevation ~55–65, **frame-LEFT in the aerials** (corrected per REVIEW: the file's
"upper-right" claim is contradicted by its own frames), lighting the cove wall almost frontally.
Lit = cream H25–45, never white; shade = the distance law of Rule 3. Contrast is budgeted per
zone (sky std 0.07 << cove water 0.117 < rock 0.137–0.151 < near open sea 0.191) and texture
contrast decays with distance faster than colour does. Saturation is rationed (Rule 5); the red
`#f82d31` is the accent and never clips. Edges are value events, not outlines (Rule 8). Current
settings that contradict all this: `cove_fill_intensity 0.0` (code default 90000), sun elevation
46 / bearing 65 (lights the outside of an amphitheatre opening on ~20 — re-aim to bearing 25–35,
elevation 55–58, one axis per cycle), global sat 1.2 / contrast 1.38 (saturation must come from
source colours), fog_start 350 (hazes the island itself; push to 600–900 — water-deep's ~900 and
light-grade's 600–800 reconcile: bracket upward within 600–900). The sun re-aim invalidates every
baked sun vector and every authored unlit dark (contact pads, shadow discs) — re-verify all after.
**Signature cues:** warm light / hue-preserving near shade / blue far shade; water owns
saturation; aerial perspective at pinned hue; small-area clip policy; no outlines.
**Highest-leverage deltas:** the cove frame contains no sunlight (0.0% V>0.9); shade is
desaturated grey everywhere; aerial sea texture-flat at all distances.

---

## The build plan

Every implementation item from all eleven deep files, deduplicated and corrected. Merges are
noted in *(source)*. Pipeline constraints hold throughout: forward shading (no SSR/GI/planar —
analytic or texture-authored substitutes only), everything script-authored (no hand-edited
scenes), deterministic (seeds and every new literal via config / `look_tunables.json`; any
panning/animated term pinned per shot). Effort S/M = tunable/material cycle, L = geometry or
Unity re-export cycle. Leverage H/M/L = expected visual movement per the deep files' rankings.

| # | Element | Feature | Technique (file to touch) | Effort | Leverage | Verify |
|---|---------|---------|---------------------------|--------|----------|--------|
| 1 | light | Sun into the cove | bearing 65→25–35, elev 46→55–58, one axis/cycle (`look_tunables.json`) | S | H | ue01 >1.5% px V>0.9; wall patch H30–45 V>0.65 |
| 2 | light | Cove bounce restored | `cove_fill_intensity` 0→90000 (`look_tunables.json`) | S | H | red-classified px mean luma 60–120 |
| 3 | light | Shade hue law | raise warm fill until near shade H25–45 V0.2–0.3; far shade blue via sky (`look_tunables.json`) | S | H | ue01 shade warm umber; ue02 far shade H190–220 |
| 4 | light | Grade re-centre | sat 1.2→~1.05, contrast→~1.1 after 1–3 (`render_shots.py`) | S | M | cove p5–p95 luma 0.11–0.45; wall std ~0.13 |
| 5 | light | Fog retune | fog_start 350→600–900, density ~0.0030, max opacity →0.35–0.55, one knob/cycle (`look_tunables.json`) | S | H | far-sea band luma 203→90–120; island V~0.61 warm at 700 m |
| 6 | light | Zone/shade gates | per-zone std + V>0.9 share + shade-grey guard (`tools/shot_stats.py`, same commit as 4) | S | M | gate fails today, passes after 1–5 |
| 7 | light | Red accent discipline | spec desaturates to salmon `#f09689`, never white; hue-true shade (`place_seaplane.py`) | S | M | max-V fuselage px S≥0.35; shade H355–5 |
| 8 | sky | Restore the blue gradient | bisect: fog_density 0 test, then atmosphere/grade (`look_tunables.json`) | S | H | sky top within 10 of (99,165,223); B 220–240 |
| 9 | sky | Authored cloud texture | equirect PIL cumulus street, R=coverage G=shading, seeded (`make_sky.py` + generator) | M | H | row coverage <10% top → 40–60% at band; max ≤245 |
| 10 | sky | Sun-side lateral glow | directional inscattering + dome whitening, azimuth from tunables (`build_level.py`, `make_sky.py`) | S/M | M | monotonic R sweep 40–70, B flat within 12 |
| 11 | sky | Cloud aerial perspective | lerp cloud to gradient by (1−elev)² (`make_sky.py`) | S | M | low cloud core 30–50 luma below high |
| 12 | sky | Cove sky sliver | raise cove camera pitch: sky = top 10–14% (`render_shots.py`) | S | H | ≥15% of top-centre crop is sky-blue |
| 13 | sky | Zenith retune both frames | dome stops to config (`make_sky.py`) | S | M | (110,170,215) at ue01 sliver top |
| 14 | sky | Cloud sun-side brightening | G-lerp × glow term (`make_sky.py`) | S | L | sun-side core 20–45 luma brighter |
| 15 | water-deep | Dark side dark / kill mottle | narrow swell octave + distance-faded roughness noise (`make_water_simple.py`) | S/M | H | btm-right window luma p95 207→<70 |
| 16 | water-deep | Sun-glitter corridor | align^k × two-scale mask, emissive ×2–4 GATED by sky-openness (#20) (`make_water_simple.py`) | M | H | frac(luma>160) 5–15% sun side, 0.00% opposite |
| 17 | water-deep | Deep teal G restore | deep constant G→0.075–0.085, R→~0.012 (`make_water_simple.py`) | S | H | G/B 0.5–0.65 sRGB; cove darks G≥1.5R |
| 18 | water-deep | Shelf drop-off drawn line | smoothstep depth 8→14 m on ramp alpha (`make_water_simple.py`) | S/M | M | G steps ≥25 within ≤20 px on SW transect |
| 19 | water-deep | Chop normal + group mask | PIL Gerstner-sum normal, world-mapped, distance-faded (generator + graph) | M | M | FFT anisotropy ≥2×; 8–10 m striations |
| 20 | water-deep | Sky-openness water texture | 256² azimuth-fan bake; multiplies sky reflection AND every glitter term (generator + graph) | M | H | NE inlet 15–25 luma below open sea at equal depth |
| 21 | water-deep | Horizon sheen + azure belt | Fresnel exponent + skyzen saturation (`make_water_simple.py`) | S | M | sat max 20–30% down the sea; pale ≤40 px of horizon |
| 22 | water-deep | Sun-side base lift | +0.02 linear × align^4 (`make_water_simple.py`) | S | L | sun-side dark median +15–25 luma vs far side |
| 23 | water-shallow | Single depth-ramp LUT (merged: ws1+wp1/3+wd5+lg3) | 256×4 PIL Catmull-Rom through `#b8ac88`0m→`#7fb390`0.5→`#49a67f`1.5→`#088260`2→`#027572`3→`#0a4a5e`5→`#044153`6→`#00355c`10→deep; U=depth/30, ripple perturbs U; stops in tunables | M | H | G>B at inner 3 stops; monotone B/G crossover before navy |
| 24 | water-shallow | Transmission/opacity law (merged) | alpha=saturate(depth/8), floor 0.10 bracket toward 0.04 (`make_water_simple.py`) | S | H | sand mottling ≥3 m past waterline; black blobs gone |
| 25 | water-shallow | Caustic net (merged ws4+wp6) | Voronoi-EDGE texture, green-white `#d0fdd7` peaks, 0.3–0.7 m cells, dead by 4–5 m | M | H | cells 10–20 px; peaks ≥3× surround; gone at shelf edge |
| 26 | water-shallow | Seabed mottle (merged ws3+wp7) | world-noise seagrass blobs 2–5 m, ≤2:1 vs sand (`make_materials.py`) | M | M | soft green patches, never < half surrounding value |
| 27 | water-shallow | Foam: streaks not speckle | anisotropic 4:1 noise + soft knee + 1 px contact line (`make_water_simple.py`) | M | H | filaments 1–4 m; foam peak > horizon sky |
| 28 | water-shallow | Exposure mask | swell-march texture scales surf width/amplitude (generator + graph) | M | H | collar 2–3× wider on swell side; cove = thin line only |
| 29 | water-shallow | Wet sand band + swash line (merged ws7+br2+lg8) | z-banded ×0.82 darkening, rough 0.6, + swash pop, noise-broken (`make_materials.py`) | S/M | H | scanline: dry → 1 px swash → 25–35% darker band → water |
| 30 | water-shallow | Second foam line | low-amp streak copy, 4–6 m depth × exposure² (`make_water_simple.py`) | S | L | broken streaks seaward, none in cove |
| 31 | water-shallow | Foam lit, never emissive | route foam through BaseColor (`make_water_simple.py`) | S | M | shadow foam <40% of sunlit foam luma |
| 32 | water-shallow | Lace on exposed beaches ONLY (canon: zero white on pool sand) | tiling arc texture, pan phase PINNED per shot (generator + graph) | M | L | arcs on exposed shore; 0 white px on pool sand |
| 33 | pool | Ripple-band texture (merged wp2+wd4) | domain-warped 0.5 m bands × 3–6 m swell; drives ladder-U AND sky-colour lerp (generator + graph) | M | H | band lighter AND less saturated than trough; two-scaled; edges ≥2 px |
| 34 | pool | Pool sparkle | sun-disc^~1200 × mask × depth gate × sky-openness (#20) (`make_water_simple.py`) | M | M | 50–150 white blobs median ≤3 px, down-sun only |
| 35 | pool | Plane plume + smudge + red glint (merged wp5+sp4; fixes moor-point literal) | extend mooring-wake block; moor/yaw from `config_echo.json` | M | M | plume 10–20% darker; slivers; red only at contact |
| 36 | pool | Near-wall reflection band + emerald rim | distance-to-wall mask × khaki lerp + rim (`make_water_simple.py`; SDF export = L) | M/L | M | streaks within 10 m of wall; mid-pool untouched |
| 37 | pool | Pool waterline: damp line, no foam | tune wet band; surf noise floor zero in cove (`make_materials.py`, water graph) | S | M | zero white px along pool sand |
| 38 | pool | Glitter-path grading check | aerial re-measure after 16/33 (`shot_stats`) | S | L | glitter side ~2 stops lighter than off-axis |
| 39 | cliffs | Karst grain texture (merged cl1+lg11) | Worley F2−F1 3-octave albedo mult + normal, dual planar projection (generator + `make_materials.py`) | M | H | lit-patch luma sd <10 → 30+ |
| 40 | cliffs | Joint/facet quantization | vertical-stretched Voronoi flat tones 0.82–1.18 + seam mask (generator + `make_materials.py`) | M | H | ≥5 steps of ≥25 luma per 300 px; plateaus 15 px+ |
| 41 | cliffs | Warm palette + lit range | LIME_CREAM → pale clay; ceiling 0.82 only AFTER 39 (`make_materials.py`) | S | H | lit wall R−G ≥ 10 at #c0–#e0 |
| 42 | cliffs | Golden splash collar + wet contact | two z-smoothsteps: gold then wet-brown, rough 0.45 (`make_materials.py`) | S | H | column shows #d→#b→#8 progression |
| 43 | cliffs | Coast rocks = limestone family (merged cl5+br1+lg7) | rebuild M_Coast_Rock: bone/cream + karst + stain stack + wet band; confirm actually lit (`make_materials.py`) | S/M | H | lit top ±12 of `#C8C4B4`; no open-shade px <(60,60,60) |
| 44 | cliffs | Per-bed hue channel in LUT | bake hue swing + outlier/olive beds in B (`BeddingTable.cs` + `make_materials.py`) | M | M | ≥6 distinguishable band shades per 30 m |
| 45 | cliffs | Parting strength + AO | partingDarkness → 0.25× face; skyVisPower up, one at a time (config) | S | M | parting minima ≤45 luma between lit beds |
| 46 | cliffs | Bedding geometry expression | prominenceMax ~3.0, partingDepthMax ~1.5 AFTER materials land (`IslandConfig.cs`) | L | M | stepped silhouette; raking shadow lines |
| 47 | cliffs | Undercut waterline notches | CoveGeometry inward bite 0.5–2.5 m in modulated arcs (`CoveGeometry.cs`) | L | L | discrete black pockets between collar stretches |
| 48 | cliffs | Rim brow / bed-top brightening | saturate(N.Z)^p toward bone (`make_materials.py`) | S | M | thin bright #d0–#e5 lines over #90 faces |
| 49 | canopy | Lobed crown prototype | 3–6 squashed ellipsoid lobes replace discs (`TreeProto.cs`) | L | H | no striping; 2+ discrete lit tufts per crown |
| 50 | canopy | Olive base + per-crown identity (merged ca2+lg9) | 3-step PIR palette, brightness 0.55–1.35, neutral vertex colour (`add_bounce_and_canopy.py`) | M | H | hues 55–95, R within 15% of G; patch luma sd ≥0.08 |
| 51 | canopy | Crown size law + count + species | log-uniform r 2.5–8 m, ~half count, pine-dominant, rim heroes (scatter config) | L | H | median blob 20–35 px; countable individuals |
| 52 | canopy | Under-crown / inter-lobe darkening | crown-height vertex value + N·up shaping, floor 0.35 (`add_bounce_and_canopy.py`) | M | H | crease ≤1/3 luma of tuft top |
| 53 | canopy | Rim flash | pow(dot(N,−sun),3) × skyExposure; sun vector FROM TUNABLES (never 64/148) | M | M | skyline fringe hue ~60, sun side only |
| 54 | canopy | Rim interlock, kill scalp ring (merged ca6+vl3) | rim setback →0–1 m, edge trees larger, shrubs over lip (scatter config) | L | H | no brown outline; crowns overhang silhouette |
| 55 | canopy | Gaps + lit floor + trunks | 6–12 seeded clearing discs; raise crown base (scatter + proto) | M/L | M | ≥4 clearings split lit/shadow; lit floor >(180,165,140) |
| 56 | canopy | Foliage mottle texture | 256² clumped noise, world-XY ~1.5 m (generator + material) | M | M | sub-lobe mottle, no visible tiling |
| 57 | canopy | Distance grading check | fog re-check after 50/52 (`look_tunables.json`) | S | L | far crowns +0.15–0.25 luma, sat <0.10 |
| 58 | veg-ledge | Species/size split | radius ≥1.8 → pine proto (`place_foliage.py`) | S | H | trunked verticals among rounded mats |
| 59 | veg-ledge | M_LedgeFoliage sky_vis palette split | shade `#27312a` ↔ sun `#726b37` by per-instance data (`add_bounce_and_canopy.py` + `place_foliage.py`) | M | H | ≥20 RGB pts spread; shade blobs darker than rock |
| 60 | veg-ledge | Tuft opacity-break mask | 256² thresholded noise as masked opacity (generator + material) | M | M | ragged edges, rock reads through gaps |
| 61 | veg-ledge | Contact-shadow pads | squashed dark sphere per plant; REBUILD/re-verify after #1 sun move (`place_foliage.py`) | M | M | every tuft has a dark base line |
| 62 | veg-ledge | Density gradient + rim fringe + basal band | colony mixture 45/35/20 by height + fringe scatter (`IslandConfig.cs` + `ScatterBuilder.cs`) | L | H | band densities: top >15%, bottom >8%, mid <8% |
| 63 | veg-ledge | Rim spill outward pitch | 8–18° lean for canopy rows within ~6 m of edge (`place_foliage.py`) | S | M | green overhangs the top rock course |
| 64 | veg-ledge | Joint stain streaks | LUT-keyed green-dark below lips, broken by noise (`make_materials.py`) | M | M | intermittent washes, not stripes (D1) |
| 65 | veg-ledge | Chartreuse grazed tips | rim term toward `#b7b13a` at thin edges (M_LedgeFoliage) | M | L | tips yellow-green, never white |
| 66 | veg-ledge | Dry grass at wall contact | tuft mask in ground material near contact (`make_materials.py`) | M | L | pale flecks at wall base only |
| 67 | beach | Sand speckle albedo + normal | 1024² PIL, 2 m tile, flecks + metre blotches (generator + `make_materials.py`) | M | M | resolvable speckle; no tile repeat |
| 68 | beach | Boulder proto meshes | displaced icosphere + cleavage facets, 3 seeds (Unity proto) | L | M | faceted silhouettes, no clones |
| 69 | beach | Clustered rock placement + debris | 3–5 promontory clusters w/ size falloff; beach debris clumps (scatter) | M | M | 3–5 groups; non-uniform NN distances |
| 70 | beach | Foam collars on rocks | z-band lace on rock + Gaussian seabed bump stamps (`make_materials.py` + seabed data) | M | M | lace touches each emergent rock; surf breaks around |
| 71 | beach | Glassy film zone | near-zero-depth colour toward `#C2C8A9` (`make_water_simple.py`) | S | M | ≥6 px G>R zone between wet band and teal |
| 72 | beach | Shelf-green over talus | ramp check vs `#03706F` after 70 (config) | S | L | milky green halo around clusters |
| 73 | beach | Rock shade-floor audit | skylight fill check AFTER 43 (`build_level.py`) | S | M | shadow rocks median `#4A5058` ±15 |
| 74 | seaplane | Relight the hero (owner: items 1–2) | sun re-aim + cove fill FIRST; HeroKey spotlight only as measured fallback (`build_level.py`) | S | H | red px mean luma 60–120; cowl max-channel >200 |
| 75 | seaplane | Reframe ue01 | camera closer along aim: plane 12–14% frame width (`render_shots.py`) | S | H | red bbox width/1920 in [0.11, 0.15] |
| 76 | seaplane | Audit + clamp 22 native materials | audit script; hull (0.41,0.043,0.035) r0.30, floats (0.72,0.70,0.62) r0.50 (`place_seaplane.py`) | M | H | float crown >(180,180,165); flank #9c2121–#e14c42 |
| 77 | seaplane | Wake → streaks, kill white collar | ring 0.45→0.10, disc 0.40→0.15; route to roughness+desat (`make_water_simple.py`) | S/M | M | no white ring; streaks luma 100–150, sat below ambient |
| 78 | seaplane | Float waterline band | world-Z mask ×0.3 toward `#0a4242` (float material) | M | M | dark band 2–3 px at the water cut |
| 79 | seaplane | Teal underside bounce | upward point light; re-judge need AFTER #1 (`build_level.py`) | M | L | belly sample G,B > R |
| 80 | seaplane | Verify secondaries | struts see-through, prop, fin patch, glint (checklist crop) | S | L | all four present at 8× zoom |
| 81 | camp | Camp into the hero frame | JETTY_LEN 23, deck 1.1 m, camera aim (`place_camp.py` + `render_shots.py`) | S | H | pale line w/ dark underside, ≥15 px length |
| 82 | camp | Bleached deck + dark piles | 6 tones (0.30,0.24,0.16)–(0.55,0.47,0.36); piles near-black; per-frame targets (i02 cream / i04 amber `#c88a5f`) (`place_camp.py`) | S | H | cove deck median luma 190–245 ±10%; piles <60 |
| 83 | camp | Stringers + bollards + fascia | geometry loop additions (`place_camp.py`) | M | M | continuous dark band ≥2 px; ≥2 silhouette blocks |
| 84 | camp | Prove/shape the sand shadow | verify cycle; then light_source_angle if needed (`build_level.py`) | S | M | deck→dark→LIT slot→penumbra→core (~0.3 ratio) |
| 85 | camp | Open-gable tent rebuild | 4 m/2.35 m, inset dark interior panels, bedroll, guy lines (`place_camp.py`) | L | M | interior darker AND more saturated than lit slope |
| 86 | camp | Water darkening under deck + pile columns | segment-distance mask ×0.5, config-driven; check free pile columns first (`make_water_simple.py`) | M | M | under/ambient ratio 0.45–0.6, soft edge, no foam |
| 87 | camp | Seam rhythm + rare dark planks | wider gap each 4–6 planks; 1-in-10 dark (`place_camp.py`) | S | M | dips >25% at 0.9–1.4 m spacing, never equal |
| 88 | camp | Wood grain + canvas weave textures | PIL, after 81–87 (`make_camp_textures.py`) | M | L | streaking at zoom; no tiling |
| 89 | camp | Tent shadow pool | verify; ground blob only if CSM gives >0.25; RE-VERIFY after #1 (`place_camp.py`) | S/M | M | ratio 0.2–0.25, warm hue |
| 90 | slot | Channel water ladder + shadow | confirm depth LUT (#23) + sky-openness (#20) reach the corridor; core `#1ba29a`, bend emerald `#1d7e55`, shaded `#025581` (water graph) | M | M | channel distinct from pool AND sea; wall side darker |
| 91 | slot | Channel walls + arch read | verify limestone stack (39–42) + sky-vis AO on slot walls; arch shadow on water (verification crop) | S | M | arch casts a readable shadow band; walls show bedding |

### Sweep grouping (breadth first — every element rises together)

**Sweep A — all H-leverage, S/M-effort items (32):**
1, 2, 3, 5, 8, 9, 12, 15, 16, 17, 20, 23, 24, 25, 27, 28, 29, 33, 39, 40, 41, 42, 43, 50, 52,
58, 59, 74, 75, 76, 81, 82.
Order within A: light first (1→2→3→5 — they gate everything's verification), then one item per
element round-robin (8, 15, 23, 33, 39, 50, 58, 29/43, 74, 81 …) per the breadth-first loop.
Note #16 and #34 both depend on #20's openness mask (build #20 in the same pass as #16);
#41's ceiling raise waits for #39.

**Sweep B — next tier (M-leverage S/M items, then the L-leverage tail):**
4, 6, 7, 10, 11, 13, 18, 19, 21, 26, 31, 34, 35, 36, 37, 44, 45, 48, 53, 55, 56, 60, 61, 63,
64, 67, 69, 70, 71, 73, 77, 78, 83, 84, 86, 87, 89, 90, 91 — then 14, 22, 30, 32, 38, 57, 65,
66, 72, 79, 80, 88.

**Sweep C — L-effort geometry / re-export items, batched into as few Unity cycles as possible:**
49, 51, 54, 62 (one TreeProto/IslandConfig/scatter cycle — highest priority in C, all
H-leverage), then 46, 68, 85, 47, 36-SDF-export. Land C's material dependents (50, 52, 59) in
Sweep A/B first so the geometry cycle is judged with its materials already right.

Sun-dependence flag: items 16, 22, 34, 35, 53, and every authored unlit dark (61, 89, camp
shadow work) bake or fake the sun — all must be built or re-verified AFTER item 1 settles, and
all read the sun from `look_tunables.json`, never a literal.

---

## Standing cautions

The most relevant paid-for rules from `docs/TRAPS.md` (read the whole file before touching the
world — these are the ones this plan will collide with first):

- **D1:** "Vary the SPACING *and* the EXPRESSION. Draw both from a log-uniform distribution and store them in a table."
- **D2:** "Bake sky visibility per vertex and multiply ambient by it. Do not reach for lightmaps."
- **Materials:** "Build materials FIRST in the scene builder. Scene-as-code includes materials."
- **Placement:** "Log-uniform for sizes. Colonies for placement. Jittered grids, not polar draws. Nothing in nature is uniformly distributed."
- **Gates:** "When you fix a class of defect, add the gate that would have caught it, in the same commit."
- **Lighting:** "If one object is stubbornly the wrong brightness while its albedo looks right, check whether it is being lit at all."
- **Albedo peaks:** "Cap the product at a physical ceiling (0.78 for bleached limestone) rather than trimming each octave."
- **Grading:** "The picture is the deliverable and the gates are instruments, not judges. Open every PNG, every time."
