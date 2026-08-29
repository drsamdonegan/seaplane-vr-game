# HANDOFF — photoreal island lagoon

You are taking over an in-progress attempt to make a procedurally generated island,
lagoon, cliffs, beach and vegetation match four photographic references **exactly**.
This document is the full state: what the pipeline is, what has been solved, what is
still wrong, and — most importantly — the traps that cost hours so you don't pay for
them twice.

Read §1, §2 and §9 before you touch anything.

---

## 0. The goal, stated honestly

The user's standing instruction:

> "don't stop until this island, the cliffs, water, beach and trees look exactly like
> these reference images. I mean IDENTICAL. do whatever you need to do to make them
> match."

**The goal is not met.** Mean absolute class delta is **23.2 levels (0–255)** across 16
colour measures, plus large *coverage* gaps (§3). Do not report this as finished. The
work has gone from "obviously CG" to "plausible but measurably off"; closing the last
20 levels is the job.

Two honesty constraints inherited from the session, both of which you should keep:

* **Never claim Unreal runtime validation.** Unreal is not installed on this machine.
  The export scripts exist and are untested at runtime. `ACCEPTANCE.json` →
  `UNREAL_RUNTIME_VALIDATION` must stay unset until someone actually runs it.
* **Never claim a render matches when the metric says it doesn't.** Every claim in this
  repo should be traceable to a number from `scripts/33_target_stats.py` or a probe.

---

## 1. Ground truth: the references and the metric

### 1.1 The reference set

`references/target_v2/` — four photographs, the *only* targets that matter:

| file | what it shows | matching camera |
|---|---|---|
| `T1_COVE_PHOTO.png` | inside the cove, from the water, looking up at the bowl | `CAM_REF_03_INTERIOR_UPWARD` |
| `T2_ARCH_EXTERIOR.png` | the arch from the open sea, near sea level | `CAM_REF_02_ARCH_APPROACH` |
| `T3_ISLAND_AERIAL.png` | the whole island from a low aerial | `CAM_REF_06_ISLAND_AERIAL` |
| `T4_LAGOON_AERIAL.png` | the lagoon and beach from near-vertical | `CAM_REF_04_LAGOON_TOPDOWN` |

`references/original/` is an **older, superseded** brief-image set. `NEXT_ACTION.md`,
`ACCEPTANCE.json` and `reports/` all predate `target_v2` and describe the *old* silhouette-
IoU workflow. **They are stale.** Treat `target_v2` + the colour-class metric as current.

> Provenance note: these four images were attached in chat and were never written to
> disk by the user. They were recovered by parsing the session transcript JSONL and
> base64-decoding the `image` content blocks. If they ever go missing again:
> `~/.claude/projects/-Users-samdonegan-Documents-Code-Seaplane-VR-Game/<session>.jsonl`,
> find `message.content[i]["type"]=="image"`, decode `["source"]["data"]`.

### 1.2 The metric — `scripts/33_target_stats.py`

Hand-drawn masks don't survive a camera move, so the metric classifies **every pixel by
colour** into water / sand / foam / rock / veg, then compares coverage %, mean RGB, median
RGB and luminance percentiles between reference and render. The same rules run on both
images, so the comparison is apples-to-apples and largely framing-independent.

```python
sat = (mx - mn) / max(mx, 1e-3);  lum = 0.2126r + 0.7152g + 0.0722b
water = (b > r + 0.06) & (g > r + 0.02) & (lum < 0.85)
veg   = (g > r + 0.02) & (g > b + 0.04)
sand  = (lum > 0.62) & (sat < 0.30) & (r >= g - 0.01) & (g >= b - 0.02)
rock  = (lum > 0.20) & (lum < 0.95) & (sat < 0.34) & ~water & ~veg & ~sand
foam  = (lum > 0.78) & (sat < 0.22)
```

Read it with `scripts/34_ab.py`:

```bash
python3 scripts/34_ab.py renders/final_v9
```

**Know the metric's blind spots** so you don't chase artefacts of it:

* The classes are not disjoint in intent — `foam` overlaps `sand` at high luminance, so a
  too-bright beach inflates foam.
* `veg` is any green-dominant pixel. Bright sunlit seagrass in shallow water and dark
  shrubs on a cliff both land in `veg` with wildly different RGB. **This caused a wrong
  conclusion once** (§8.1) — always check *where* the class pixels sit, not just their
  mean colour. There is a per-quadrant/centroid diagnostic pattern for that in §8.1.
* Coverage % is sensitive to framing. Colour medians are not. Weight accordingly, but
  don't ignore coverage — a 5.5%→0.7% sand gap is a real missing beach, not framing.

Secondary metric used for texture: **high-pass luminance** (image minus a 3-px Gaussian
blur, take the std). Detects "my rock is smooth mush compared to the photo" independent
of overall brightness.

### 1.3 Scale

The seaplane proxy (11.5 m wingspan, `assets/Seaplane_S21.blend`) is the scale bar. It was
used to convert reference pixel measurements to metres — that's where the lagoon's
measured 1,160 m² of water and 606 m² of beach in T4 came from, and where the 0.99 m
limestone bed ruling came from. If you need to size something from a photo, put a known
dimension in frame and measure in pixels.

---

## 2. How to run the thing

Blender 5.2 LTS at `/Applications/Blender.app/Contents/MacOS/Blender`. Renderer is Cycles
(CPU/GPU as configured), master file `blender/Island_Master.blend`. Everything is
deterministic from `seed = 74219` and `scripts/lib/params.py`.

### Full rebuild — the canonical entry point

```bash
scripts/39_rebuild.sh --geo
```

`--geo` runs the SDF field build + marching cubes + bootstrap + cameras + materials +
vegetation + shoreline + lighting (~4 min). Without `--geo` it runs **materials +
lighting only** (~10 s) — use that for any shader/colour/grade change. `--geo` is only
needed when you change geometry: `island_field.py`, `seabed.py`, `params.py` shape
values, or the scatter.

The calibrated grade lives in one place, inside that script:

```
--sun 11.0 --world 1.15 --elev 52 --azim 55 --exposure -0.40
--view Standard --cloud-cover 0.62 --cloud-strength 1.25
```

If you change the grade, change it in **both** `scripts/39_rebuild.sh` and
`scripts/36_showcase2.py` (they each hold a copy — a known wart worth fixing).

### The measure loop

```bash
python3 scripts/36_showcase2.py --samples 256     # renders all cameras + prints class deltas
python3 scripts/34_ab.py renders/final_v9         # re-measure without re-rendering
python3 scripts/38_sheets.py                      # reference-beside-render contact sheets
```

### The fast loop (use this 95% of the time)

```bash
/Applications/Blender.app/Contents/MacOS/Blender -b blender/Island_Master.blend \
  --python scripts/21_cliff_iter.py -- \
  --cam CAM_REF_03_INTERIOR_UPWARD --out renders/iterations/tagNNN --samples 48
```

One camera, 48 samples, ~30 s. A six-camera sheet at 256 spp is minutes. Iterate on one
frame, confirm on the sheet.

```bash
python3 scripts/35_water_iter.py <tag> --samples 64          # shader-only water loop, ~2 min
python3 scripts/35_water_iter.py <tag> --samples 64 --geo    # + bathymetry rebuild
```

### Offline probes — free, and they answer questions renders can't

```bash
python3 scripts/22_bed_probe.py 6.0 34.0    # bedding displacement up a vertical wall line
python3 scripts/37_frame_solve.py ...       # solve a camera's pitch/lens against composition
```

`22_bed_probe.py` is the pattern to copy: **evaluate the SDF/field directly in numpy** to
answer "is the feature there and how big is it" without rendering. A render tells you what
something looks like; a probe tells you whether it exists. Most of the real progress in
this project came from probes, not screenshots.

---

## 3. Where it stands, measured

`renders/final_v9/`, 256 spp. `ref | render`.

```
=== T1 COVE (T1_COVE_PHOTO vs CAM_REF_03_INTERIOR_UPWARD) ===
class    cov%          p50 RGB  ref | render          verdict
water  23.0/ 26.0    15  66  66 |  22  79  83        close (+12 lum, slightly too pale)
sand    6.5/  3.7   239 224 198 | 244 230 203        good
foam    6.0/  3.4   241 234 218 | 246 233 205        good colour, HALF the coverage
rock   12.4/ 15.2   116 109  89 | 120 109  89        excellent (delta 1.3)
veg     5.3/  7.0   106 136 114 |  25  34  15        BROKEN - see 8.1

=== T2 ARCH (T2_ARCH_EXTERIOR vs CAM_REF_02_ARCH_APPROACH) ===
water  52.1/ 37.8    28  89 118 |  17  73  83        too dark + too little blue
sand    5.5/  0.7   236 208 174 | 186 170 138        beach nearly ABSENT and too dark
foam    2.4/  0.2   228 226 228 | 246 233 211        surf line nearly absent
rock   21.7/ 21.0    93  94  89 | 123 112  89        30 levels too bright/warm
veg     6.2/  8.2    65  79  41 |  32  45  24        too dark

=== T3 ISLAND AERIAL (T3_ISLAND_AERIAL vs CAM_REF_06_ISLAND_AERIAL) ===
water  62.0/ 52.8    16  87 124 |  27  93 123        good (delta 6)
sand    3.7/  0.9   218 201 172 | 186 170 136        beach nearly absent, too dark
foam    2.5/  0.2   217 212 215 | 223 223 210        surf line nearly absent
rock    9.0/  9.4    92  93  89 | 132 122  98        40 levels too bright/warm
veg    20.7/ 21.3    92 108  50 |  53  70  41        coverage right, 39 levels too dark

=== T4 LAGOON (T4_LAGOON_AERIAL vs CAM_REF_04_LAGOON_TOPDOWN) ===
water  15.1/  9.0     5  67  72 |   3  53  70        good
sand    4.8/  2.1   221 205 184 | 236 222 196        slightly too bright, half coverage
foam    2.9/  1.6   228 212 193 | 247 233 205        too bright
rock   15.9/ 12.6    98 101  94 | 135 123 100        37 levels too bright/warm
veg    24.1/ 45.0    41  51  19 |  52  69  40        NEARLY DOUBLE the coverage
```

**Read the pattern, not the individual rows.** Three signals dominate:

1. **Rock is 26–40 levels too bright and too warm in all three exterior views, but is
   within 1–2 levels in the cove.** So it isn't the albedo — it's how much sky the
   exterior surfaces see. The bowl was widened and the summit lowered late in the
   session; that admits more skylight. Suspect ambient/skylight on convex exterior faces.
2. **Sand and foam coverage collapses in the exterior wides** (5.5→0.7, 2.4→0.2). Not a
   colour problem — the beach and surf line are physically too small / too low-contrast
   at distance.
3. **Vegetation is wrong in two opposite directions**: too much and too bright from
   above (T4), too little and far too dark at eye level (T1). §8.1 explains why.

---

## 4. Architecture

Nothing is modelled by hand. The island is a signed distance field in numpy →
`skimage.measure.marching_cubes` → OBJ/NPZ → Blender. Everything else is procedural
shading and scattering driven off baked vertex attributes.

```
scripts/lib/params.py       ALL tunable numbers, one dict `P`, plus SEED = 74219
scripts/lib/noise.py        fbm2/fbm3, ridged2, blocky2/blocky3, smoothstep
scripts/lib/island_field.py the SDF: plan shape, bowl, arch, spurs, strata, blocks, joints
scripts/lib/seabed.py       bathymetry: shelf, lagoon basin, beach ramp, rubble
scripts/lib/water.py        the water surface MESH + the water SHADER
scripts/lib/foliage.py      procedural tree/shrub/fern geometry
scripts/lib/scatter.py      where plants go: weights from slope/height/wetness/exposure
scripts/lib/palette.py      named colours
scripts/lib/blender_common.py  units, collections, cameras, proxies
scripts/lib/meshio.py, state.py, sectors.py, solver.py, compare.py, imgutil.py

scripts/03_macro_blockout.py  build the field -> blender/export/*.npz   (voxel_final 0.45)
scripts/00_bootstrap.py       build Island_Master.blend from the npz
scripts/19_cameras.py         camera definitions -> scene
scripts/07_materials.py       ALL shaders (rock, sand, leaf, bark, shore rock)
scripts/08_vegetation.py      run the scatter, instance the foliage
scripts/16_shoreline.py       shoreline rock instances
scripts/12_lighting.py        sun, sky, clouds, grade, AND builds the water rig
```

`scripts/lib/*_backup_*.py` are point-in-time snapshots from risky refactors. They are
not imported. Delete them if they bother you, but they've been useful twice.

### The baked vertex attributes

`03_macro_blockout.py` bakes per-vertex masks that the shaders key off: `R` (rock), `B`
(lagoon), `A` (sand/beach), `G` (moss), cavity (ambient-occlusion-like), bed phase (which
stratum a vertex is in), sun (a cheap directional exposure term), and **water depth** for
the Beer–Lambert absorption.

**Consequence you will hit:** an *instanced* object (shore rock, tree) has none of these
attributes. A material that reads them renders as garbage on instances. That's exactly why
`MAT_Rock_Shore` exists separately from `MAT_Limestone_Layered` (§9.8).

---

## 5. What was solved, and the physics behind it

### 5.1 Water

The single most-worked system. `scripts/lib/water.py`.

**Absorption.** Beer–Lambert over baked per-vertex depth.

```python
P_ABSORB = (0.55, 0.107, 0.098)      # per-metre extinction, was (0.220, 0.058, 0.026)
```

The red coefficient was more than doubled. Symptom before: a red pedestal in the water —
render red 49–87 where the photographs read 3–29. Real seawater kills red within a couple
of metres; if your water's red channel doesn't fall off fast, nothing else will look right.

**Surface BSDF.** Use **Transparent BSDF**, not Refraction. Cycles cannot direct-light-
sample through a specular refractive interface, so a Refraction BSDF makes the whole
seabed lit by indirect only — dark and noisy. Transparent + a separate Glossy lobe gives
you a correctly lit bottom and a controllable specular.

```
Glossy:  Color (0.42, 0.78, 1.00)   Roughness 0.008
```

**In-scatter.** Use a **Diffuse** BSDF for the volumetric glow, not Translucent —
Translucent transmits light from *behind* the surface, which is backwards.

```python
P_MID_SCATTER  = (0.00020, 0.0240, 0.0530, 1.0)
P_DEEP_SCATTER = (0.00002, 0.0205, 0.1350, 1.0)
```

**Fresnel-gated in-scatter** — this is the trick that makes the water read as water at
grazing angles. Water-leaving radiance refracts *out* through the surface and is mostly
turned back down near grazing incidence, so the in-scatter must be attenuated by
`(1 - fresnel)^1.6`:

```python
fginv = SUBTRACT(1.0, fres)
fgpow = POWER(fginv, 1.6)
gmul  = MULTIPLY(smul.Color, CombineColor(fgpow)) -> glow.Color
```

Node-order gotcha: the `fres` node must be created **above** the surface-lobes block or
you get a dependency-order bug.

**The surface mesh.** Polar grid, radius law rebuilt so near-camera cells are ~0.7 m:

```python
r = np.concatenate([np.arange(0.0, 200.0, near_step),      # near_step = 0.7
                    200.0 * 1.05**np.arange(1, 74)])       # geometric out to 7 km
# 646,200 verts / 1,288,800 tris
```

**Depth ramp.** `A4 = np.clip(dd/70.0, 0, 1)`. It was `/40`, which clamped every pixel
past 40 m to a single colour — the ocean was one flat blue. Ramp stops sit at
0.07 / 0.20 / 0.37 / 1.00.

### 5.2 Lighting and sky

`scripts/12_lighting.py`.

The sky is a **hand-authored gradient in linear radiance**, measured off the references,
not a Nishita sky:

```
horizon  (0.132, 0.479, 0.780)
@0.10    (0.115, 0.455, 0.800)
@0.40    (0.060, 0.385, 0.820)
zenith   (0.009, 0.310, 0.838)
```

Why: the previous palette's `sky_horizon` was a **pale teal**, and every water surface
in the scene faithfully reflected green. If your water is green and you can't find the
cause in the water shader, look at what the water is *reflecting*.

**The Light Path ray split.** This one cost hours. The sky uses a Light Path node to give
a saturated sky to some rays and a neutral bounce sky to others. It was split on
`Is Camera Ray`, which meant **glossy rays got the neutral grey dome** — the sea mirrored
flat grey. The correct factor is:

```
Factor = Is Diffuse Ray
inputs[6] = saturated sky      inputs[7] = neutral bounce (Saturation 0.55, Value 0.80)
```

Diagnosis method worth reusing: render two isolation frames (sky-only, water-only) and
compare. It localised the bug in one pass where staring at the beauty render had failed
for several iterations.

**Clouds.** At `cover 0.40 / strength 1.6` the clouds were responsible for most of the
remaining red pedestal in the water — removing them entirely moved water red 47→17.
Currently `0.62 / 1.25`. Anything reflective is a *sampler of the whole upper hemisphere*;
budget for that.

Sun: `azim 55, elev 52`, colour `(1.0, 0.880, 0.720)`.

### 5.3 Rock — `scripts/07_materials.py` + `island_field.py`

Limestone with **true displacement**, not bump. Cycles adaptive subdivision, dicing rate
2.0 px.

> A bump map can shade a groove but it cannot cast a shadow into it. At the scale of
> stacked limestone beds, the shadow *is* the read. Displacement was the difference
> between "textured wall" and "bedded rock".

Also: **Blender's Bump node uses screen-space derivatives**, so bump detail aliases to
nothing at distance and at grazing angles — exactly the angles the cliffs are seen at
here. Anything that must survive to the horizon has to be geometry.

Layers, in order of contribution:

* **Plate layer** (stacked-bed lips): sawtooth on world Z via `FRACT`, shaped by a
  MapRange "shelf-with-riser" profile (`From 0.70..0.94 → 0..-1`), per-course amplitude
  hash `pamp 0.45..1.20`, fed into Displacement as `dplf = plate * (disp_plate/disp_scale)`.
  `plate_period = 1.10` — measured: the reference's bed ruling is 0.99 m, the render's
  1.06 m. Amplitude is deliberately capped under one voxel.
* **Block relief** — `N.blocky3(X, Y, Z, block_cell_xy, block_cell_z, seed, warp=0.35)`,
  in the SDF, not the shader.
* **Z-warped joints** — the fracture ridges are warped by a low-frequency 3D fbm so the
  joints wander instead of running dead straight:

```python
jwa = 2.2*N.fbm3(X, Y, Z*0.55, 0.035, 2, seed=s+63)
jwb = 2.2*N.fbm3(X, Y, Z*0.55, 0.035, 2, seed=s+64)
frz = N.ridged2(X + jwa, Y + jwb, p["fracture_freq"], 3, seed=s+54)
```

* **Flutes / pits / rugosity** in the shader. Note `_rock_detail` returns 5 sockets:
  `(cneg, fine, rug, gmax, plate)`. The flute term `cf` now feeds the **albedo** groove
  max as well as the normal — it used to feed only the normal, so grooves were shaded but
  not darkened.
* **Coastal blocking** — `outer_plan` gains
  `R += coast_block_amp * N.blocky2(X, Y, coast_block_cell, seed+13, warp=0.35)` so the
  coastline is faceted rather than a smooth blob.

### 5.4 Beach and bathymetry — `scripts/lib/seabed.py`

The lagoon floor, shelf and beach ramp are composited in a specific order, and the order
matters:

```python
t = clip(max(d_coast,0)/shelf_reach, 0, 1)
z_near = surf_shore_z + (shelf_z - surf_shore_z) * t**shelf_pow
w = (1-t)**shelf_blend;  z = z*(1-w) + z_near*w        # blend the shelf in
...
z = z*(1-cres) + np.maximum(z, zb)*cres                # beach: MAXIMUM, not blend
```

**`np.maximum`, not a blend.** Blending the beach ramp over the basin floor produced a
submerged sill across the whole bay — the beach's mid-height averaged with the deep floor
and left a ridge underwater. Taking the max means the beach only ever *raises* the bed.

The beach ramp itself is monotonic by construction:

```python
tt = clip((dd_in - beach_ramp_d0)/(beach_ramp_d1 - beach_ramp_d0), 0, 1)
zb = beach_back_z*(1 - smoothstep(0.50,0.92,u)) - beach_ramp_z * tt**beach_ramp_pow
```

Plus rubble in the lagoon (`ridged2 ** 1.6`, gated to deeper water) so the floor isn't a
smooth bowl.

### 5.5 Surf and foam

Two components: a **surf band** hugging the waterline and a **seaward-biased ring**.

```python
surf = clip(1.0 - abs(dd - 0.09)/0.09, 0, 1)**1.5
ring = clip(1 - d_out/surf_ring_w, 0, 1)**1.6 * clip(1 + d_out/3.0, 0, 1)
inside = smoothstep(-6.0, -20.0, d_out)
G = clip((surf*0.95 + edge*0.15)*(1 - surf_lagoon_k*inside) + ring*surf_ring_gain, 0, 1)
```

Gating detail: the lagoon suppression is keyed on the **outer coastline** `d_out`, not on
the lagoon mask `B` — `B` reads 0.000 across the entire beach, so gating on it did nothing.

Foam noise `Scale 2.2`. It was `95`, i.e. a 1 cm period — far below a pixel — so the surf
rendered as uniform fog. Foam colour `(0.45, 0.47, 0.49)`.

### 5.6 Vegetation — `foliage.py` + `scatter.py` + `07_materials.py`

* Crowns are **volumes**, not surfaces: rejection-sample points inside an ellipsoid
  (`0.25 < |u| <= 1.0`), place `clumps*3.2` lumpy spheres, subdivide the outer ones more,
  choose material by depth so the crown interior is dark. Sprays only on outer clumps.
* **Per-instance tone without speckling**: drive Hue/Value from **Object Info → Random**.
  It is constant per geometry-nodes instance, so each tree gets its own tone but the
  leaves within a tree stay coherent. Using a noise texture instead gives you confetti.
* Non-palm species have 4 material slots `(lt, MAT_Bark, dk, dk2)`. **Slot 1 is BARK.**
  Assigning `mid = 1` put bark on leaf clumps for a while.
* Palms were removed entirely (they read as stock-asset CG and aren't in the references).
* Density went 7,387 → ~2,100 trees. Understory was taken off the plateau.

---

## 6. The cameras

Solved by projection and composition, not by eye. All four are in `scripts/lib/params.py`:

```
CAM_REF_02_ARCH_APPROACH:   loc=(1.90,-160.00,6.00)    rot=(95.56,0,-2.26)   lens=40.00  res=(1448,1086)
CAM_REF_03_INTERIOR_UPWARD: loc=(-8.90,14.20,1.40)     rot=(112.00,0,-37.00) lens=18.00  res=(1448,1086)
CAM_REF_04_LAGOON_TOPDOWN:  loc=(0.00,19.00,112.0)     rot=(9.00,0,2.00)     lens=30.90  res=(1536,961)
CAM_REF_06_ISLAND_AERIAL:   loc=(-17.52,-198.00,96.00) rot=(67.82,0,-3.00)   lens=29.50  res=(1448,1086)
```

`scripts/37_frame_solve.py` solves pitch and lens against **frame composition** — what
fraction of frame is sky / water / rock and where each sits vertically — rendered small
and noisy, because composition survives noise. That's much more robust than matching
colours at low sample counts.

**Camera position is a legitimate fix.** The cove foreground water was far too bright and
I spent two iterations on the scatter ramp and the Fresnel gate, moving it by one level.
A bed probe along the view ray showed the water was only 1–5 m deep for the first 6 m —
the camera was standing in the shallows. Moving the camera moved the number 87 → 62. A
photographer chooses where to stand; so should you.

Related: a camera at the centre of a 48 m pool is 24 m from the far wall, and the cove
read as a flat wall rather than a bowl. Moving it to the rim, then 10 m further in, fixed
the read.

---

## 7. Tips and tricks — the general lessons

These are the transferable ones. If you internalise nothing else, internalise **7.1**.

### 7.1 Nyquist, everywhere

*A feature narrower than about two samples is not rendered small — it is destroyed.* This
same bug appeared in **five** unrelated guises in this project:

| where | wrong value | what it looked like |
|---|---|---|
| seabed bed steps | steps under one voxel | smooth mush, no bedding |
| water wave noise | Scales 0.35 / 2.60 / 11.0 (= 2.9 m / 38 cm / 9 cm) | pale Fresnel pedestal on the open sea |
| foam texture | Scale 95 (1 cm period) | surf rendered as uniform fog |
| water mesh chop | full-amplitude ripple on 0.7 m polar cells | visible flat metre-scale tiles |
| displacement | dicing rate too fine, then too coarse | 2.5 h/frame, then lost lips |

Before you author any procedural detail, compute its **period in metres** and compare it
to your voxel size (0.45 m), your mesh cell size (0.7 m near, geometric beyond), and your
pixel footprint at the distance it'll be seen. Wave scales are now `0.12 / 0.40 / 1.20` (periods 8.3 m / 2.5 m / 0.83 m), all above
the 0.4-4 m pixel footprint the exterior cameras have on the sea. Note the failure mode
there: the aliased octaves did not merely fail to add texture, they **biased the Fresnel
term upward**, which is where the open sea's pale pedestal came from. Sub-pixel noise
doesn't vanish quietly; it becomes a DC offset in whatever nonlinear term consumes it.

### 7.2 Blender-specific numeric traps

* **`N.fbm2` is not unit-normalised.** Measured std at 4 octaves is **0.186**. Every
  amplitude parameter was silently delivering ~1/5 of its nominal value. Measure your
  noise's actual std before you trust an amplitude number.
* **Blender's noise `Fac` is gaussian about 0.5**, spanning roughly 0.36–0.64 — not
  uniform 0–1. If you feed it straight into a mix factor you get a permanent mid-grey.
  Re-expand with MapRange.
* **Voronoi `Color` gives per-cell tone; `Distance` gives cell EDGES.** Keying a cobble
  colour off `Distance` renders as dark pepper, because you're colouring the thin lines
  between cells rather than the cells.
* **Object Info → Random** is constant per instance — the right source for per-object
  variation.
* **Order of operations around a gate.** Adding a colour offset *after* a submerged-mask
  gate darkened the entire dry beach by the offset. Centre a signal on zero **before** you
  gate it.

### 7.3 Diagnose by isolation and by probe, not by staring

* Render **isolation frames** (one element only) to localise a colour bug.
* **Probe the field in numpy** to answer existence-and-size questions for free
  (`22_bed_probe.py`).
* When a class metric looks wrong, check **where** those pixels are before concluding
  what's wrong (§8.1).
* Measure **high-pass luminance std** to compare texture, independent of exposure.

### 7.4 Cost discipline

Adaptive-subdivision dicing at 1.0 px cost **2.5 hours per close frame**. At 2.0 px it's
about a minute and the bed lips survive. Before starting any long render, sanity-check the
dicing rate and sample count. Iterate at 48 spp on one camera.

---

## 8. What's left — prioritised, with concrete starting points

### 8.1 Cove vegetation, Δ94 — the biggest single gap, and it's a *placement* error

I initially claimed the references disagreed with each other about vegetation. **That was
wrong**, and a diagnostic refuted it. Here is the diagnostic and its result — run the same
thing before you touch this:

```
T1 ref: veg cover 8.7%   centroid row 0.79       (LOW in frame)
   top quarter (rim vs sky)     7% of veg   p50 [ 86 102  61]
   upper wall                   4% of veg   p50 [102 107  46]
   lower wall                  22% of veg   p50 [ 44  79  71]
   waterline                   67% of veg   p50 [ 90 125 106]   <-- bright, at the water

R03   : veg cover 16.6%  centroid row 0.30       (HIGH in frame)
   top quarter (rim vs sky)    47% of veg   p50 [ 13  20   6]
   upper wall                  46% of veg   p50 [ 16  22   7]   <-- dark, on the cliffs
   lower wall                   1% of veg   p50 [ 13  19   7]
   waterline                    6% of veg   p50 [100 167 158]
```

The two "veg" classes are measuring different objects. **The reference's cove vegetation
is a bright band of trees at the water's edge at the far end of the cove** (67% of its veg
pixels, centroid row 0.79). **Mine is dark shrubs plastered over the shaded cliff faces
and rim** (93%, centroid row 0.30). The reference's cliff faces are bare rock.

This is not a sun-direction conflict and not a shader problem. The fix is in
`scripts/lib/scatter.py`:

1. Cut `w["shrub"]` and `w["fern"]` on steep faces — tighten or remove the `cliff_ok`
   and crack terms so shrubs stop growing on vertical shaded rock.
2. Add a **shoreline tree band** at the cove's far waterline — a weight keyed on low
   height above water + near the inner coastline, carrying broadleaf canopy, not shrubs.

Current relevant lines:

```python
w["shrub"] = ledge*dry*(0.45+0.8*G)*(0.5+0.7*fine)*(0.42+0.10*plateau+0.9*spill)*cliff_ok
w["fern"]  = ...*(0.38+0.12*plateau)*cliff_ok
lip      = smoothstep(2.0,10.0,below) * smoothstep(60.0,34.0,slope) * high
spill    = smoothstep(8.0,1.0,below) * clip(patch*1.9 - 0.62, 0, 1)
cliff_ok = clip(cliff_ok + 0.25*spill, 0.05, 1.0)
```

This should also help T4, where veg coverage is 45.0% against the reference's 24.1% —
removing cliff-face understory takes area out of the aerial too.

### 8.2 Exterior rock 26–40 levels too bright and too warm

Rock is within 1.3 levels in the cove and 26–40 levels out in the open. Same material,
same grade — so it's **incident light, not albedo**. Do not simply darken
`limestone_lit`; that will break the cove.

Hypothesis worth testing first: widening the bowl and lowering the summit (both done late)
increased sky visibility on exterior faces. Check the baked cavity/sun vertex attributes on
exterior vs interior geometry, and consider whether the sky's `Is Diffuse Ray` neutral
branch is too bright (`Saturation 0.55, Value 0.80`).

Cheap test: render `CAM_REF_06_ISLAND_AERIAL` with the world strength stepped
(1.15 / 0.85 / 0.60) at 48 spp and measure the rock median each time. If rock tracks world
strength and the cove doesn't move much, it's skylight.

A prior sweep on the cove showed the direction of that trade-off:

```
world 1.15 sun 11.0 exp -0.40: shaded [102 100 82] back [148 141 110] water [62 109 112]
world 0.75 sun 12.5 exp -0.40: shaded [107 104 85] back [153 144 111] water [65 113 114]
world 0.32 sun 15.0 exp -0.30: shaded [118 114 93] back [168 157 120] water [72 125 124]
target                       : shaded [ 41  36 19] back [ 89  75  45]
```

Note the shaded target is *far* darker than anything the current rig produces — the
references have much deeper shadow contrast than the render. That is a real, unclosed gap
and may need a shadow-side lift reduction (`paint_shadow_*` in `params.py`) rather than a
global change.

### 8.3 The beach and surf line vanish in the exterior wides

Sand coverage 5.5→0.7 (T2) and 3.7→0.9 (T3); foam 2.4→0.2 and 2.5→0.2. Colour is also
~40 levels too dark there while the *close* beach reads correctly. Two candidates:

* The beach is genuinely too narrow when seen from 160–200 m (`beach_width = 11.0`,
  `beach_arc_deg = 30`). Measure the reference's beach in metres using the seaplane scale
  bar before changing it.
* The surf ring is too thin to survive at that distance (`surf_ring_w = 8.0`) — the
  Nyquist problem again, but in screen space this time.

### 8.4 T2 grazing sea: 17/73/83 vs 28/89/118

Too dark and not blue enough at grazing incidence. Near-grazing water is almost all
reflection, so this is mostly a **sky** question, not an absorption one. Check what the
horizon band of the sky gradient reads at the reflection angle for that camera.

### 8.5 Not done at all

* **Unreal runtime validation.** Blocked — Unreal is not installed here. Scripts:
  `scripts/10_unreal_export.py`, `exports/import_island_unreal.py`,
  `reports/UNREAL_IMPORT_GUIDE.md` §11. Do not mark it passed without running it.
* **`NEXT_ACTION.md`, `ACCEPTANCE.json`, `reports/` are stale** — they describe the
  pre-`target_v2` silhouette-IoU workflow. Either update them to the colour-class metric
  or delete them; leaving them is a trap for the next reader.
* The grade string is duplicated in `39_rebuild.sh` and `36_showcase2.py`.

---

## 9. Traps that will cost you a day (read this before you debug anything)

**9.1 — The silent rebuild failure.** This is the worst bug in the project's history and
it invalidated several iterations' worth of conclusions.

`39_rebuild.sh` used to pipe the field build into `grep`. A shell pipeline returns
**grep's** exit code, so when the Python field build raised a `NameError`, the script
reported success and **kept the previous mesh**. Params changed, geometry didn't, and I
spent iterations "tuning" a stale asset. Fixed:

```bash
python3 scripts/03_macro_blockout.py final > /tmp/field.log 2>&1 || { tail -30 /tmp/field.log; exit 1; }
grep -E "marching|->" /tmp/field.log || true
```

The remaining `... 2>&1 | grep -E "DONE|Error"` lines in that script have the **same
latent flaw**. If a Blender step ever fails silently, that's why. Consider fixing them the
same way. **Always verify a geometry change actually landed** — check the marching-cubes
vert count in the log, or probe the field.

**9.2 — Emptying a dict moved palms everywhere.** `surface_only = keys - CANOPY - PALMS`.
Setting `PALMS = {}` didn't remove palms; it moved them into the *surface* scatter and
they appeared across the whole island. Removing a species means removing it from
`SPECIES`, `VARIANTS` **and** the scatter weights.

**9.3 — An un-indented comment block** caused a `SyntaxError` in `08_vegetation.py` that
the grep-filtered output hid, so the vegetation step silently did nothing. See 9.1.

**9.4 — Material slot 1 is BARK** on non-palm species.

**9.5 — Instances have no baked vertex attributes.** A material that keys off `R`/`B`/`A`/
cavity will render as garbage on an instanced object. `MAT_Rock_Shore` exists for this
reason; the shore rocks were dark brown lumps until it did.

**9.6 — `plate_period` cannot be set from a single measurement.** An audit set it to 1.35;
the verifier showed the reference ruling is 0.99 m and the render's 1.06 m. It is now 1.10
(matching `joint_row_h`). Measure both sides before you set a period.

**9.7 — Beach over basin: use `np.maximum`, not a blend** (§5.4).

**9.8 — Gate before you offset**, not after (§7.2).

**9.9 — `UnboundLocalError: frac3` / `NameError: Z`.** The block-relief and joint-warp
terms must be defined inside `_slab` **before**
`st = st_bed*outer_strata_k + frac3*flute_fade`. If you move code in `island_field.py`,
respect that ordering.

**9.10 — Don't trust a single class delta.** Check where the pixels are (§8.1). I drew a
confident wrong conclusion from a class mean once and it cost an iteration.

---

## 10. Suggested order of attack

1. `python3 scripts/34_ab.py renders/final_v9` — confirm you reproduce the table in §3
   before changing anything. If you don't, something in the tree has moved.
2. **Cove vegetation placement** (§8.1). Biggest single delta, clearly diagnosed, and it
   also pulls T4's veg coverage down. Geometry change → needs `--geo`.
3. **Exterior rock brightness** (§8.2). Run the world-strength ladder first to confirm
   it's skylight before editing any albedo.
4. **Beach width and surf ring at distance** (§8.3). Measure against the scale bar first.
5. **T2 grazing sea** (§8.4).
6. Re-run `scripts/36_showcase2.py --samples 256` and `scripts/38_sheets.py`; commit with
   the measured mean delta in the message (the existing history does this — see
   `git log`).
7. Update or delete the stale `NEXT_ACTION.md` / `ACCEPTANCE.json` / `reports/`.

Current tree is clean at `8430ada` ("Rebuild the environment against the photographic
reference set"). Note that commit carries ~820 MB of iteration renders; consider
gitignoring `renders/iterations/` — the user was offered this and hasn't decided.
