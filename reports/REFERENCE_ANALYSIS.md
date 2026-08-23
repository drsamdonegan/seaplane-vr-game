# REFERENCE_ANALYSIS.md

Six references supplied. Classified by **content**, not filename. Source files copied to
`references/original/` and converted to PNG. Grid overlays for landmark reading are in
`references/landmarks/*_grid.png`; numeric landmarks in `references/landmarks/landmarks.json`;
automated colour segmentation in `references/analysis/auto_segmentation.json` and
`references/masks/`.

| Logical name | Source file | Size | Aspect | Style |
|---|---|---|---|---|
| `REF_01_EXTERIOR_WIDE`  | image-1787455012433 | 1448x1086 | 1.333 | 3D render, near-photoreal |
| `REF_02_ARCH_APPROACH`  | image-1787455070250 | 1672x941  | 1.778 | painterly / anime BG art |
| `REF_03_INTERIOR_UPWARD`| image-1787455058916 | 640x1064  | 0.601 | painted BG art (portrait) |
| `REF_04_LAGOON_TOPDOWN` | image-1787455048875 | 1920x1038 | 1.849 | painted BG art |
| `REF_05_CAVE_PASSAGE`   | image-1787455043215 | 551x310   | 1.777 | painted BG art, low key |
| `REF_06_ISLAND_AERIAL`  | image-1787455021115 | 1448x1086 | 1.333 | painted BG art |

Five of six are hand-painted animated-film background art of the same hidden-cove island;
one (`REF_01`) is a near-photoreal 3D interpretation of it. The target look therefore sits
**between** the two — a stylised AAA game environment, as the brief specifies.

---

## Per-reference analysis

### REF_01_EXTERIOR_WIDE
* **Camera** — sea level (~3 m), level pitch, horizon at `y=0.633`. Estimated HFOV ~60°
  (~32 mm full-frame). Estimated stand-off ~200 m.
* **Island bbox** — `x 0.061 → 0.976`, top `y=0.315`, waterline `y≈0.685`.
* **Waterline** — `y 0.66–0.70` across the island footprint.
* **Arch opening** — `x 0.455 → 0.578`, apex `y=0.505`, base `y=0.600`. Reads as ~13 % of
  frame width at ~1.7× the island's front depth.
* **Rear peak** — `(0.660, 0.318)`; the single tallest point, rear-centre-**right**.
  Saddle over the arch at `y≈0.47`; left mass tops at `y≈0.398`.
* **Vegetation** — continuous palm-dominated canopy along the entire cliff top, individual
  palm crowns clearly readable as silhouette accents against sky.
* **Definitely visible** — full outer silhouette, arch opening, waterline rocks, outer cliff
  faces, canopy line, small foreground stacks.
* **Must be inferred** — everything behind the front cliff line, the lagoon floor, the rear
  face of the island.
* **Scale anchor** — the red seaplane is visible through the arch (~11.5 m wingspan).

### REF_02_ARCH_APPROACH
* **Camera** — ~2 m above water, level, HFOV ~59°, ~70 m from the arch.
* **Arch opening** — `x 0.360 → 0.760`, apex `y=0.280`, base `y=0.720`.
* **Derived dimensions** (seaplane at `x 0.517–0.585` = 11.5 m gives 169 m frame width at
  the lagoon; arch at ~0.47 of that depth): **clear span ≈ 32 m, clear height ≈ 19.5 m**.
  Both land inside the brief's stated ranges, which cross-validates the estimate.
* **Roof** — thick and visibly asymmetric; apex sits left of the opening's centre; the left
  haunch is much deeper than the right. Vines hang from the underside.
* **Through the arch** — open **sky** occupies `x 0.44–0.72, y 0.30–0.52`; below it the far
  interior rim (`y 0.52–0.665`), then the beach (`y≈0.68`) and the seaplane on the water.
  This is the single most important geometric constraint: the arch opening must frame the
  far interior wall *and* leave sky above it.
* **Piers** — left `x 0.285–0.400`, right `x 0.720–0.830`; both continue past frame top,
  so >30 m tall at the channel mouth.
* **Must be inferred** — the lagoon floor, the arch's outer (seaward) face, side walls.

### REF_03_INTERIOR_UPWARD
* **Camera** — standing on the beach, ~1.7 m, pitched up ~34°, wide portrait framing
  (VFOV ~78°).
* **Bowl rim** — traced at `[(0.10,0.34) … (0.50,0.235) … (0.90,0.470)]`; sky gap
  `x 0.18–0.70, y 0.02–0.23`.
* **Critical geological fact** — the sunlit rear wall is **overhanging / concave**: a scooped
  bowl whose upper section leans out over the beach. It is not a vertical cylinder and not a
  cone. This drives the whole interior construction.
* **Strata** — 12–16 pale horizontal limestone bands, unevenly spaced, each with a shadowed
  undercut lip. Band spacing widens toward the base.
* **Framing** — dark, near-vertical side walls at `x<0.15` and `x>0.86` in shadow; trees fringe
  the rim and a few shrubs cling to mid-wall ledges.
* **Scale anchor** — seaplane spans `x 0.16–0.60` ⇒ ~26 m frame width at the plane.

### REF_04_LAGOON_TOPDOWN
* **Camera** — near-vertical (~82° pitch), ~120 m altitude.
* **Lagoon water** — `x 0.280 → 0.730`, `y 0.330 → 0.800`.
* **Beach** — crescent hugging the **rear-right** inner shore, `x 0.415 → 0.800`,
  `y 0.270 → 0.620`; inner (wet) edge traced in `landmarks.json`.
* **Water colour grading** — pale turquoise immediately off the beach grading to deep blue
  toward the rear-left; a large cliff-overhang **shadow** covers `x 0.23–0.56, y 0.15–0.48`.
  The shadow is direct evidence of the overhang seen in REF_03.
* **Canopy** — dense lumpy broadleaf ring filling every frame margin.
* This frame is a **crop** of the cove, not the whole island, so it constrains lagoon/beach
  *shape and proportion*, not absolute island size.

### REF_05_CAVE_PASSAGE
* **Camera** — ~1.5 m above water inside the entrance passage, looking in.
* **Passage walls** — left edge to `x=0.330`, right from `x=0.690`; rendered as near-black
  silhouettes. Measured mean value ratio dark-wall : sunlit-wall ≈ **0.16**.
* **Sunlit interior wall** — fills `x 0.330 → 0.690` from frame top to `y≈0.700`; shows the
  strongest strata banding of any reference, warm cream lit bands over grey-brown undercuts.
* **Beach band** — `y 0.690 → 0.760`; water below `y=0.760`; tent at `(0.47, 0.70)`.
* The shot's entire identity is **value separation**: silhouetted foreground, blown-out
  sunlit interior. Lighting and geometry must both deliver it.

### REF_06_ISLAND_AERIAL
* **Camera** — oblique aerial, pitch ~42°, altitude ~210 m, HFOV ~46°.
* **Footprint** — a **horseshoe / “C”** opening toward the viewer (front). Island bbox
  `x 0.086 → 0.963`, `y 0.059 → 0.900`.
* **Rear peak** — `(0.625, 0.062)`, with bare grey-white rock across
  `x 0.520–0.735, y 0.055–0.300`. This is the **only** large un-vegetated upper surface.
* **Channel** — mouth `x 0.500–0.575` at `y≈0.880`, narrowing to a throat
  `x 0.505–0.560` at `y≈0.600`, then opening into the lagoon.
* **Headlands** — left tip `(0.300, 0.830)`, right tip `(0.720, 0.845)`; extreme flanks at
  `x=0.086` and `x=0.963`.
* **Interior rear wall** — pale layered rock at `x 0.420–0.580, y 0.270–0.420`, sitting
  directly below the rear peak. Confirms peak-above-bowl stacking.
* **Shoreline** — ringed with small stacks and boulders in white surf on every side.
* **Must be inferred** — the rear (far) face of the island and the entire underwater form.

---

## Cross-reference reconciliation

1. **Peak / bowl stacking.** REF_06 puts the bare peak directly behind and above the interior
   rear wall; REF_01 puts the peak at `x=0.66` while the arch is at `x≈0.52`. So the peak is
   **offset to the right of the channel axis**, not on it. Both are satisfied by placing the
   summit at roughly `(+35 m, +75 m)` with the channel on the `x≈0` axis.
2. **Arch vs. channel.** REF_06 shows an open channel with no arch; REF_01/02 show a broad
   arch. Resolution: the arch spans the channel near its **seaward mouth**, at the very
   bottom edge of REF_06's framing where it is not legible. No contradiction.
3. **Cliff height.** REF_01 shows moderate outer cliffs; REF_03/05 show a towering interior.
   Resolution: the interior bowl is **taller than the outer rim** because the bowl is carved
   below the rear massif, and REF_03/05 use low, wide, upward-pitched cameras which
   exaggerate it. The exterior must stay moderate — the user has explicitly rejected
   over-tall front cliffs.
4. **Style.** REF_01 is the only photoreal frame; the other five define the colour key and
   the clean, flat-massed stylisation. Where they conflict, the painted references win on
   colour and shape language, REF_01 wins on 3D plausibility.

## Definitely visible vs. inferred (summary)

| Region | Evidence |
|---|---|
| Outer silhouette, front/left/right cliffs | REF_01, REF_06 — direct |
| Arch inner + outer form | REF_01, REF_02 — direct |
| Entrance passage walls | REF_02, REF_05 — direct |
| Interior bowl, strata, overhang | REF_03, REF_04, REF_05, REF_06 — direct |
| Lagoon + beach plan shape | REF_04, REF_06 — direct |
| Canopy massing | REF_01, REF_06 — direct |
| **Rear (far) face of island** | **inferred** — extend outer cliff logic, no second cove |
| **Lagoon floor / seabed** | **inferred** — shelf from beach, deepening to the rear-left per REF_04's colour |
| **Arch seaward face detail** | **inferred** — continue REF_02's strata around the pier |


---

## Addendum: where the references disagree with each other

Recorded during the matching loop, because these conflicts cap how closely any single
coherent 3D island can match all six frames.

**1. REF_01 is a long-lens shot, not a wide one.**
Solving the camera from three landmarks simultaneously — island width `0.959` of frame,
peak top at `y=0.334`, waterline at `y=0.688`, horizon at `y=0.633` — gives a unique
answer: **≈154 mm on a 36 mm sensor, ~1 km stand-off, 9.5 m camera height**. The first
estimate of ~60° HFOV was wrong and produced an island that could not simultaneously
match width and height. Cross-check: at that solution the arch spans `0.134` of frame
against `0.123` measured — agreement to about one percent of frame width.

**2. Absolute scale is inconsistent between frames.**
Read against the 11.5 m seaplane:

| Frame | Implied lagoon width |
|---|---|
| `REF_04` | ~30 m |
| `REF_06` | ~78 m (as a fraction of island width) |
| brief | 75–95 m |

`REF_04` also shows **no ocean at any frame edge**, which is impossible for a 222 m
island if its frame were wide enough to make the lagoon only 22 % of frame width. The
frame and the seaplane cannot both be right. Resolution: the lagoon is built at 94 m
(consistent with `REF_06` and the brief) and `REF_04`'s camera sits at 196 m, which
reproduces the cove's *proportion* while letting a little ocean into the corners.

**3. REF_03's bowl is deeper than the island's plan allows.**
`REF_03` reads as a ~60–80 m wall around a ~40 m lagoon — a well. `REF_04` and `REF_06`
show a wide cove in a 222 m island: an ~88 m lagoon inside a ~45 m rim. Both cannot hold
in one geometry. The build follows `REF_04`/`REF_06`, because two frames agree against
one and because the aerial views carry the island's identity. `REF_03` is consequently
the weakest-matching view, and it is a deliberate, recorded choice rather than an
oversight.

**4. The painted frames are high key; the photoreal frame is not.**
`REF_06` has a 10th-percentile luminance of **0.51** — essentially no deep shadow.
`REF_05` runs the opposite way, at a measured dark:light ratio of **0.16**. No single
lighting rig satisfies both, so the rig targets the mid-point and `REF_05` is accepted
as brighter than its reference.
