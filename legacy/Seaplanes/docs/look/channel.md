# Slot, entrance channel & the arch

Analyst element brief, closing REVIEW.md coverage gap 1. References:
`docs/reference/ideal/ideal-04-aerial-into-cove.png` (1672x941, "i4" — the winding channel in
the top-left quarter) and `docs/reference/ideal/ideal-01-island-from-sea.png` (1672x941, "i1" —
the surf-filled SW inlet, lower-left). One supporting sample from
`ideal-02-cove-from-water.png` ("i2"). Current renders:
`seaplane-vr-game/renders/unity_bridge/ue02-island-from-sea.png` (1920x1080 — the slot corridor
is visible in the gap at roughly (620–880, 480–760)) and `ue01-cove-from-water.png` (the slot is
behind this camera; nothing of this element is in that frame).

All colours are sampled pixels; **3x3 patch means unless marked single-pixel**, coordinates at
full resolution. Scale calibration: i4 runs ~0.05 m/px in the cove area (water-pool.md's
wingspan calibration); the channel sits at similar depth in frame, so band widths below use
0.05 m/px. i1 puts the ~500 m island across ~1300 px, so the inlet runs roughly 0.35–0.45 m/px.

Re-verification of REVIEW's two pre-sampled points (both are 3x3 means, and both hold exactly):
bright teal RGB(27,162,154) `#1ba29a` at i4 (150,120) — the single pixel there is (38,183,171),
so the stated value is the 3x3 — and emerald RGB(29,127,86) `#1d7e56` at i4 (300,60).
LOOK-BIBLE's `#8ac3c8` at (160,260) verifies within 1 level: 3x3 = (139,196,201) `#8bc4c9`.

## What the reference actually shows

The channel is a third water body, and neither the pool's ladder nor the open sea's palette
describes it. In i4 it winds out of the cove's NW corner between rock and overhanging trees:
a glassy, sun-struck reach whose core is a bright blue-green — teal `#1ba29a` (27,162,154) at
(150,120), brighter and greener than any pool pixel at comparable depth — flanked by an emerald
shallow bank `#1d7e56` (29,127,86) at (300,60) that pales to sand-green `#6da275` (109,162,117)
at (250,50) against a small rock-and-sand pocket (`#94765b` (148,118,91) at (215,30)). Down the
channel toward the pool the colour walks through cyan — `#198da2` (25,141,162) at (250,130),
`#2894a5` (40,148,165) at (170,170) — into channel blue `#02719e` (2,113,158) at (290,250). The
critical measurement: **G ≥ B holds through the emerald bank and the teal core and flips between
the core and the cyan mid-reach** ((150,120) has G−B = +8; (170,170) has B−G = +17). The
green-to-blue crossover happens INSIDE the channel, not at the pool boundary — a gate a render
can be measured against.

Then the shadow. Where the channel bends out of frame at top-left, the water under the wall
drops to near-black teal: `#092727` (9,39,39) at (130,50), `#0d3530` (13,53,48) at (90,90) —
luma 29–38 against the lit core's 114, a **0.25x ratio**. i1 repeats the number independently:
inlet shadow water `#001525` (0,21,37) at (410,720) against the lit teal shelf `#036570`
(3,101,112) at (420,800) is 19 luma against 72, **0.27x**. Two frames, one law: wall (and
therefore arch) shadow multiplies entrance-channel water to about a quarter of its lit luma and
keeps the hue family. Dark wall-and-tree masses frame the water — `#0d1d15` (13,29,21) at
(10,130), `#182924` (24,41,36) at (50,170) — so the bright core reads as a lit ribbon between
near-black banks. The channel is calm in this frame: luma>190 covers only 0.45% of the water
box (60,30)–(480,300), and those pixels are sparkle points, not foam.

i1 shows the other end of the same passage and disagrees about the sea state — this corpus
records disagreements, so: **the seaward mouth is surf-filled while the coveward reach is
glassy.** In the SW inlet, swirled foam laces the water: peak (251,254,251) single-pixel at
(262,604), swirl bodies `#c7cdd1` (199,205,209) at (250,600), thin wisps `#a6b5b9` (166,181,185)
single-pixel at (272,572), and luma>200 covers 1.8% of the inlet region (x 260–660, y 560–940).
The inlet water itself is a darker, bluer cousin of i4's channel: teal shelf `#036570` at
(420,800) and `#0f6b77` (15,107,119) at (450,840), navy core `#002544` (0,37,68) at (330,800).
**Nowhere in i1's inlet does G reach B** (the shelf's best is G/B ≈ 0.90), while i4's inner
channel holds G ≥ B — second recorded disagreement, best read as one ladder sampled at two
stations: the green middle belongs to the sheltered coveward half, the seaward mouth is already
into the blue stops. The inlet's frame is the cliff stack itself: lit talus `#d3c2ad`
(211,194,173) at (650,880), wet rock foot `#b9a690` (185,166,144) at (530,680).

No reference frame on disk shows the arch. `ArchSettings` in `IslandConfig.cs` records that a
reference frame was taken from open water looking straight through it — that frame is one of
the missing ones (`docs/reference/README.md`), so the arch's look is prescribed here by
extension from measured law, not sampled directly: limestone treatment from cliffs.md, soffit
self-shade by sky visibility, and a cast shadow band on the water obeying the 0.25x ratio both
frames agree on. Its geometry is already canon in config (alongFraction 0.30, depth 36 m,
crownThinning 0.46, embed 14 m, thickness 20 m, springHeight 19 m, rise 33 m).

## Constituent features

1. **Channel depth ladder (bank-green → emerald → bright teal → cyan → channel blue)** — the
   channel's own compressed ladder, greener and brighter than the pool's at every stop.
   `colour:` `#6da275` (109,162,117) bank (250,50 i4); `#1d7e56` (29,127,86) emerald (300,60);
   `#44aa96` (68,170,150) upper core (150,100); `#1ba29a` (27,162,154) teal core (150,120);
   `#198da2` (25,141,162) cyan (250,130); `#2894a5` (40,148,165) cyan (170,170); `#02719e`
   (2,113,158) channel blue (290,250); one dark bed-patch interrupts the core: `#084b67`
   (8,75,103) at (150,140). Sunlit shallow fan at the pool end pales to `#8bc4c9` (139,196,201)
   at (160,260).
   `pattern:` the ladder is walked ACROSS the channel (bank to thalweg) in 3–8 m and ALONG it
   over ~15–20 m; the navigable ribbon is ~5 m wide at the shaded exit bend, fanning to ~15 m
   where it enters the pool (0.05 m/px). Depth stops correspond by colour to the pool ladder's
   law (water-pool.md feature 1): emerald ≈ 1–1.5 m, teal core ≈ 1.5–3 m, cyan ≈ 3–6 m,
   channel blue ≈ 6–10 m — inferred by colour correspondence, not measured bathymetry.
   `pbr:` same water body as the pool — the difference is bathymetry (shallow sill) and a
   bright bottom; surface roughness as low as the pool's (sparkle points resolve).
   `edges:` toward the bank, the ladder starts at the bank pocket's own sand colour; toward the
   pool, see feature 3.
   `variation:` G−B swings from +45 (bank) through +8 (core) to −17 (cyan) — the crossover is
   inside the channel.
   `verify:` a corridor transect in a render must contain ≥2 stops with G ≥ B before the
   crossover, monotone value fall bank→thalweg, and a core sample within ±15 RGB of `#1ba29a`.

2. **Wall-shadow band on the channel water** — the shaded bend where the water drops to
   near-black teal under its wall; the template the arch's shadow must follow.
   `colour:` `#092727` (9,39,39) (130,50 i4); `#0d3530` (13,53,48) (90,90 i4); i1 equivalent
   `#001525` (0,21,37) (410,720).
   `pattern:` hugs the wall at the outer bend for the full channel width where the walls
   narrow; boundary with lit water is soft over ~2–4 px (0.1–0.2 m in i4).
   `pbr:` occlusion of both sun and sky — the shadowed water loses its sparkle entirely (zero
   luma>190 pixels inside the i4 shadow pocket) and darkens 4x while staying teal-family
   (G ≥ 2×R in all three samples).
   `edges:` reads against the even darker wall masses (`#0d1d15`, `#182924`) only by hue —
   water keeps a G−R ≥ +25 separation; the rock does not.
   `variation:` which wall shades the water follows the light rig — read the sun from
   `look_tunables.json` (`sun_bearing_override` / `sun_elevation_override`, and note
   `per_shot_sun` overrides per shot); no compass direction from this frame may be baked.
   `verify:` shadow-band water luma = 0.25x ± 0.08 of adjacent lit channel water at equal
   depth (both references land 0.25–0.27); band hue stays teal (G ≥ 1.5×R), never neutral.

3. **Colour boundary against the pool (i4)** — the channel enters the pool as a cyan fan that
   dies in two steps, not a line.
   `colour:` transect at y=290, i4: `#339fbb` (170) → `#0388ac` (210) → `#01678c` (250) →
   `#167ea7` (290) → `#085178` (330) → `#024874` (410).
   `pattern:` G falls 159→81 over 160 px (~8 m); the largest single step is ΔG 45 inside 40 px
   (~2 m) between (290,290) and (330,290). The fan stays legibly cyan well inside the pool's
   NW corner before the pool blue wins.
   `pbr:` pure bathymetry — the sill shelving off into the pool basin; no material change.
   `edges:` ripple bands warp the boundary; it is never straight.
   `variation:` the fan is widest down-sun of the mouth (the `#8bc4c9` sunlit shallow at
   (160,260) is part of it).
   `verify:` render transect from corridor mouth into the pool shows total ΔG ≥ 60 over
   ~8 m with at least one step of ΔG ≥ 40 within 2 m — never a single hard cut, never a
   uniform blend.

4. **Colour boundary against the open sea (i1)** — navy to teal across the mouth, with a dark
   trough just seaward of it.
   `colour:` transect at y=800, i1: open sea `#023059` (2,48,89) (240,800); trough `#02284b`
   (320,800)–`#002a46` (340,800); rise `#023c52` (380,800) → `#015464` (400,800) → `#036570`
   (420,800); foam-laced `#538283` (83,130,131) (460,800).
   `pattern:` the G rise from 60 to 101 happens inside ~40 px (~14–18 m at 0.35–0.45 m/px);
   the trough (the drop-off outside the sill) sits immediately seaward and is darker than the
   open sea around it.
   `pbr:` shelf bathymetry plus foam scatter brightening the inlet side.
   `edges:` surf stitches across the boundary — foam wisps ride both sides of it.
   `variation:` boundary softens where foam density is highest (near the mouth rocks).
   `verify:` a sea→mouth transect in a render shows G rising ≥ 40 levels within ~15 m, with a
   local G/B minimum (the trough) seaward of the rise.

5. **Surf-filled SW inlet (i1)** — the seaward mouth wears the surf; the coveward reach does
   not. This is the recorded i1-vs-i4 disagreement, resolved by station, not averaged.
   `colour:` foam peak (251,254,251) single-pixel (262,604); swirl body `#c7cdd1` (199,205,209)
   (250,600); wisp `#a6b5b9` (166,181,185) single-pixel (272,572); half-drowned swirl over
   deep water `#7093ad` (112,147,173) (250,560); water between wisps `#0c5f6e` (12,95,110)
   (270,680).
   `pattern:` swirled laces and arcs, not a collar ring: luma>200 = 1.8% and luma>160 = 5.6%
   of the inlet region (x 260–660, y 560–940); densest at the mouth rocks, thinning to wisps
   up-channel; individual wisps 1–3 px wide, tens of px long.
   `pbr:` foam is lit surface material (BaseColor route per LOOK-BIBLE rule 7) — the wisps in
   cliff shadow read grey-blue (`#7093ad` family), not white, and nothing glows.
   `edges:` wisps feather 1–2 px; the brightest foam exceeds every sky value in the frame.
   `variation:` i4 shows the opposite state at the other station: 0.45% luma>190 in the
   channel box, all of it point sparkle. Surf belongs seaward of the narrows/arch; glass
   belongs coveward. Both must hold at once.
   `verify:` seaward-mouth water: luma>200 fraction in [1%, 2.5%] with peaks ≥ (245,245,245);
   coveward channel water: luma>190 fraction ≤ 0.5% and only in ≤3 px blobs (sparkle).

6. **Channel walls** — the corridor walls are cliffs and inherit the entire cliffs.md stack:
   bedding courses, joints/facets, karst grain, warm-cream lit faces, splash collar. Nothing
   bespoke; samples here only anchor the frame.
   `colour:` lit rock point `#947b6a` (148,123,106) (330,10 i4); bank pocket `#94765b`
   (148,118,91) (215,30 i4); dark wall/veg masses `#0d1d15` (13,29,21) (10,130) and `#182924`
   (24,41,36) (50,170); i1 inlet flank: lit talus `#d3c2ad` (211,194,173) (650,880), wet foot
   `#b9a690` (185,166,144) (530,680).
   `pattern/pbr/edges/variation:` see cliffs.md features 1–12; the splash collar and undercut
   notches apply to the corridor walls at the waterline exactly as on the open coast.
   `verify:` cliffs.md gates measured ON a corridor-wall crop: bedding legible, lit face
   R−G ≥ 10, waterline shows the collar progression.

7. **The tapered arch and its soffit** — geometry canon (`IslandConfig.cs::ArchSettings`:
   alongFraction 0.30, depth 36 m at the haunches, crownThinning 0.46, embed 14 m, thickness
   20 m, springHeight 19 m, rise 33 m); look prescribed by extension since no on-disk frame
   shows it.
   `colour:` outer faces: full limestone palette (cliffs.md feature 6 — lit cream `#c7b89d`
   family). Soffit/underside: toward the cove-shade neutral family — cliffs.md measures cove
   shade `#31322f`; the nearest on-disk analogue for a deep under-rock read is i2's wall
   recess `#3f3d36` (63,61,54) at (1400,200) — never blue (blue shade is the open-coast/far
   law).
   `pattern:` a band of stone, not a slab: the 20 m thickness carries the bedding courses
   THROUGH the span, so the arch reads as continuous masonry with the wall it springs from.
   `pbr:` same matte limestone; the soffit's darkening is occlusion, not albedo — per-vertex
   sky visibility (`SkyVisibility.cs`, TRAPS D2) collapses under the span and must drive it.
   `edges:` hard brow line where soffit meets lit face; the springing shares the wall's ledge
   language.
   `variation:` soffit darkness deepest at the crown (least sky), opening toward both portals.
   `verify:` in a through-arch or aerial crop: soffit ≤ 0.35x the luma of the adjacent lit
   face; soffit hue neutral-warm (|R−B| ≤ 12), not blue; bedding bands continue across the
   span with no material seam at the springing.

8. **The arch's cast shadow on the water** — the one shadow this element owns.
   `colour/ratio:` no direct sample exists (see feature 7); prescribed from the twice-measured
   wall-shadow law: shadow-band water = 0.25x–0.27x adjacent lit channel water, teal-family
   hue preserved (feature 2's samples are the template).
   `pattern:` a band crossing the full channel width, edges softened by ripple; its direction
   and length are functions of the sun ONLY — computed from `look_tunables.json`
   (`sun_bearing_override`, `sun_elevation_override`, `per_shot_sun`), never baked (sky.md /
   LOOK-BIBLE rule 2; canopy.md's baked 64/148 is the cautionary tale). With springHeight 19 m
   and the current ue02 per-shot elevation 56, the span's shadow reaches order-of-10 m across
   the water — re-derive, don't hardcode, whenever the rig moves.
   `pbr:` real occlusion: sparkle and sky reflection must die inside it (rule 7 — every
   emissive/glitter term shadow-gated), matching feature 2's zero-sparkle shadow pocket.
   `edges:` soft 0.1–0.2 m feather like the wall shadow's 2–4 px at i4 scale.
   `variation:` per-shot sun overrides (`per_shot_sun` currently differs between ue01 and
   ue02) mean the shadow must be verified in EACH shot, not once.
   `verify:` in the verification crop, a dark band crosses the channel at the arch station
   with luma ratio 0.25x ± 0.08 and zero sparkle pixels inside it; band azimuth agrees with
   the rig's lit faces.

## Signature cues (ranked)

1. **The channel is a third colour, brighter and greener than pool or sea.** Teal core
   `#1ba29a` with G ≥ B, against pool blue `#024874` and open-sea navy `#023059`. Currently the
   corridor water is indistinguishable from the lagoon (ΔG ≤ 8).
2. **The 0.25x wall/arch shadow band on the water** — measured 0.25 (i4) and 0.27 (i1) from
   two independent frames; teal-hued, sparkle-free.
3. **Surf seaward, glass coveward** — 1.8% white at the i1 mouth vs 0.45% sparkle-only in the
   i4 reach; the arch/narrows is the dividing station.
4. **Both boundaries are ramps with one big step** — ΔG 45 in ~2 m against the pool; ΔG 40 in
   ~15 m against the sea with a dark trough outside the sill.
5. **The arch is masonry that continues its walls** — bedding through the span, soffit
   self-shaded neutral-warm, never a grey slab or a floating ring.

## Delta vs current render

Sampled `ue02-island-from-sea.png` slot gap (620–880, 480–760) and mouth rows below it.
Worst first:

1. **The channel has no colour of its own.** Corridor water `#026490` (2,100,144) at (698,704)
   and `#087198` (8,113,152) at (724,676) against open lagoon `#025e8b` (2,94,139) at
   (646,732): ΔG ≤ 19, ΔB ≤ 13, and G < B everywhere. No teal core, no emerald bank, no
   ladder, no crossover — signature cue 1 entirely absent.
2. **The radial cove-occlusion mask cannot reach the corridor.** `make_water_simple.py`'s
   cove reflection occlusion is radial (COVE_R_INNER 58 m → COVE_R_OUTER 132 m from origin):
   past 132 m the corridor water is treated as open ocean and mirrors full analytic sky, yet
   it runs between two cliff walls the whole way. The wall-shadow/steel read the references
   show cannot be produced by a radius — the mask needs a corridor lobe or the sky-openness
   bake (LOOK-BIBLE item 20 / 36).
3. **One shadow wedge exists, too weak.** `#0b2948` (11,41,72) at (750,648), luma 41, against
   the adjacent corridor water `#087198` (8,113,152), luma 91, is a 0.45x ratio — present (good: something casts onto the water) but well short
   of the 0.25x law, and it is the only shadow event in the corridor.
4. **Corridor walls are grey and stripe-banded.** `#3f3e3e` (724,564), `#47484c` (750,592) —
   luma ~65–73, R−G ≈ 0 against the required warm cream, with bedding reading as even
   venetian stripes (cliffs.md deltas 1–4 apply in full inside the slot).
5. **No surf state at either station.** Mouth rows y 732–760 hold flat `#015e8b`–`#01628e`
   with no foam values and no sparkle; the coveward reach is equally flat. Neither the i1
   surf nor the i4 glass-with-sparkles reads.
6. **The arch cannot be verified at all.** It is not legible in ue02's framing, ue01 faces
   away from it, and no shot list entry frames the through-arch view `ArchSettings`' own
   tooltip describes. Until a camera or crop exists, every arch feature above is ungraded —
   this is the element's process gap, not just an art gap.

## Implementation plan

Same constraints as every element file: forward-safe, script-authored, deterministic, every
new literal to `look_tunables.json` / config. Rows 1–2 refine LOOK-BIBLE items 90–91; the
rest are new. Files live in `C:\Users\User\Desktop\seaplane-vr-game\scripts\unity_bridge\`
unless flagged Unity.

| # | Element | Feature | Technique (file to touch) | Effort | Leverage | Verify |
|---|---------|---------|---------------------------|--------|----------|--------|
| 1 | slot | Channel ladder reaches the corridor (→ bible 90) | confirm the five-stop ladder + LADDER_CLARITY (2.5) land teal over the sill bathymetry; if the sill sits deeper than ~3 m of ladder-space, tune stops via `look_tunables.json`, not new literals (`make_water_simple.py`) | M | H | corridor core within ±15 RGB of `#1ba29a`; ≥2 transect stops G≥B; corridor vs lagoon ΔG ≥ 25 |
| 2 | slot | Corridor occlusion lobe (→ bible 91) | extend the radial cove reflection occlusion (COVE_R_INNER/OUTER 58/132) with a distance-to-slot-axis term from the MeshKit slot corridor line, or supersede both with the sky-openness bake (bible 20/36) (`make_water_simple.py`) | M | H | corridor sky-reflection dimmed vs open sea at equal depth; shaded-side water 15–25 luma below lit side |
| 3 | slot | Wall/arch shadow band on the water | verify cast shadow crosses the corridor water; deepen via the openness term if CSM alone stalls at 0.45x; sun read from `sun_bearing_override`/`per_shot_sun`, no literals (`build_level.py`, `make_water_simple.py`) | S | H | band luma 0.25x ± 0.08 of adjacent lit channel water; zero sparkle inside band; direction matches lit faces |
| 4 | slot | Corridor walls inherit the limestone stack | no bespoke work — confirm karst/joints/warm palette/splash collar (bible 39–42) apply to slot-wall geometry in `make_materials.py`; grade a corridor-wall crop | S | M | crop passes cliffs.md gates: lit R−G ≥ 10, luma sd ≥ 30 per face, collar at waterline |
| 5 | arch | Arch = masonry + soffit self-shade | arch mesh shares the limestone material; per-vertex sky visibility must collapse under the span (Unity: `SkyVisibility.cs`, config `ArchSettings`; Unreal: `make_materials.py` AO input) | S/M | M | soffit ≤ 0.35x adjacent lit face; soffit \|R−B\| ≤ 12; bedding continues across the span |
| 6 | slot | Surf seaward, glass coveward | gate the surf chain by the exposure/swell mask (bible 28) so foam reaches the SW mouth and zeroes coveward of the arch station (`make_water_simple.py`) | M | M | mouth luma>200 in [1%, 2.5%], peaks ≥ (245,245,245); coveward reach ≤ 0.5% and sparkle-only |
| 7 | slot | Boundary transect gates | add the two transect checks (pool side: ΔG ≥ 60/8 m with a ≥ 40 step; sea side: ΔG ≥ 40/15 m + outer trough) to the stats harness (`tools/shot_stats.py`, same commit as the water change it guards) | S | L | both transects pass on the render pair; fails today |
| 8 | slot | A camera that can grade this element | add a through-arch / slot verification shot or named crop list to `render_shots.py` (the framing `ArchSettings`' tooltip records); pin it in the shot table | S | H | the crop exists and features 1–8 above are gradeable every sweep |

Order: 8 first (nothing here can be graded without it), then 1 → 2 → 3 as one-change-per-render
water cycles, 4–5 ride the cliffs sweep items already in flight, 6 after the exposure mask
exists, 7 lands with whichever water change it first guards. The picture governs over the
metric: open the corridor crop at 100% every cycle.
