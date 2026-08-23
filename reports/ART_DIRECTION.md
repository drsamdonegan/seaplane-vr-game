# ART_DIRECTION.md

## Target look

A **stylised AAA game environment** sitting between the one photoreal reference
(`REF_01`) and the five hand-painted animated-film backgrounds. Concretely:

* Clean, readable **flat masses** — the silhouette of a headland, a canopy clump or a
  strata band must read as one shape before any detail registers.
* **Saturated but believable** colour. Turquoise lagoon, deep blue ocean, warm cream
  limestone, rich mid-green canopy.
* **Strong value separation** between sunlit and shadowed rock — the cave and passage
  shots depend on it entirely (measured dark:light ratio in `REF_05` is **0.16**).
* Detail hierarchy, never uniform noise: macro forms at 100 m+, shelves and fracture
  groups at 10–50 m, surface roughness inside 5 m.

Explicitly **not**: gritty, grey, desaturated, fogged, hyper-sharp, or photogrammetry-noisy.

## Colour key

Sampled directly from the reference art with a clustering estimator
(`scripts/lib/palette.py`), stored in `references/analysis/palette.json`, swatches in
`references/analysis/palette.png`. Linear values are what the Blender/Unreal shaders use.

| Role | sRGB | Linear | Source |
|---|---|---|---|
| `rock_sunlit` | #CAC5AD | `[0.5881, 0.5589, 0.4166]` | sampled from references |
| `rock_shadow` | #1A2D22 | `[0.0101, 0.026, 0.016]` | sampled from references |
| `rock_strata_dark` | #6C7764 | `[0.1498, 0.185, 0.1266]` | sampled from references |
| `rock_cliff_face` | #B4AD98 | `[0.451, 0.412, 0.31]` | derived: rock_sunlit shifted 12% toward rock_strata_dark - every candidate patch in the references is partly vegetated |
| `canopy_lit` | #82B15C | `[0.2229, 0.4401, 0.1071]` | sampled from references |
| `canopy_shadow` | #5F9548 | `[0.1133, 0.3012, 0.0649]` | sampled from references |
| `sand_dry` | #D2CBAF | `[0.645, 0.5985, 0.4295]` | sampled from references |
| `sand_wet` | #566158 | `[0.0937, 0.1196, 0.0969]` | sampled from references |
| `lagoon_shallow` | #42A4B1 | `[0.0548, 0.3703, 0.439]` | sampled from references |
| `lagoon_deep` | #07435B | `[0.0022, 0.056, 0.1049]` | sampled from references |
| `ocean_deep` | #044C84 | `[0.0012, 0.0732, 0.2299]` | sampled from references |
| `ocean_shelf` | #166D95 | `[0.0079, 0.1518, 0.299]` | sampled from references |
| `sky_horizon` | #B1C9DD | `[0.4376, 0.5814, 0.7215]` | sampled from references |
| `sky_zenith` | #276BAE | `[0.0203, 0.1483, 0.4235]` | sampled from references |
| `peak_bare_rock` | #C9C4B1 | `[0.583, 0.552, 0.443]` | derived: the bare summit reads slightly cooler and lighter than rock_sunlit; direct patches are contaminated by canopy |

## Material rules

**Limestone.** Base is `rock_sunlit` (#CAC5AD) — warm, pale, slightly desaturated.
Shadowed rock moves toward `rock_shadow`, getting **cooler and darker but never black**;
in-shadow albedo bottoms out around 0.10 linear so bounce light still reads. Horizontal
bedding planes alternate `rock_sunlit` with `rock_strata_dark` (#6C7764); the darker beds
are the recessed, undercut ones, which is why they read as shadow lines from a distance.

**Wet rock** (B mask): albedo multiplied by ~0.55, roughness dropped from 0.72 to ~0.28,
strongest within 1.5 m of the waterline and inside the cave. Adds the tidal band that
makes the shoreline read.

**Moss / vegetation hold** (G mask): `canopy_shadow` green, only on up-facing ledges and
in cracks, and only above the wash zone.

**Sand.** `sand_dry` (#D2CBAF) warm and pale; damp sand toward `sand_wet` with roughness
down and a slightly darker value, forming a band 1–3 m wide along the water.

**Water** (Blender preview only; Unreal reconstructs it). Shallow shelf
`lagoon_shallow` (#42A4B1) grading to `lagoon_deep` (#07435B), then `ocean_deep` (#044C84)
past the shelf break.

## Lighting

Bright tropical mid-morning: sun at ~52° elevation, ~38° east of the camera axis for
`REF_01`, slightly warm (1.0, 0.965, 0.90). Sky gradient from `sky_horizon` (#B1C9DD)
to `sky_zenith` (#276BAE). Filmic tonemap (AgX Punchy) with exposure held at 0, so the
sunlit limestone sits near 0.75 and the shadowed passage walls near 0.12 — reproducing
the reference value ratio rather than crushing to black.

## Detail budget

| Range | What must read | Where it comes from |
|---|---|---|
| 100 m + | island silhouette, canopy masses, arch opening, rear peak | SDF macro form |
| 10–50 m | strata shelves, fracture groups, undercuts, shoreline stacks | strata + meso noise in the field |
| 1–5 m | surface roughness, pitting, small cracks, moss pockets, wetness | micro noise + shader detail |
