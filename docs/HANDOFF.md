# Seaplane VR — island art-match handoff

Paste-ready brief for another agent picking this up. Everything below is verified against
the repo at commit `aeb5566` on `main`.

---

## 1. The goal

Make the island environment in the Unreal project match five reference images the user
supplied. The references live in `references/art_target/`:

| file | what it shows |
|---|---|
| `REF_A_aerial_high.png` | whole island from high aerial, ocean + horizon all round |
| `REF_B_aerial_low.png` | lower aerial, island fills more of frame |
| `REF_C_lagoon_wide.png` | inside the bowl at water level, beach + jetty + seaplane |
| `REF_D_seaplane_close.png` | close on the seaplane on the water |
| `REF_E_lagoon_topdown.png` | looking down at the lagoon and beach |

**Critical fact about the references:** the user painted them *over frames of this
project's own flythrough*. So the island's plan shape and silhouette are the target **by
construction** — do not reshape the island's footprint. Only its profile, materials,
vegetation and lighting are in scope.

The user's standing instruction: *"implement all of those steps, check your work where
appropriate. Make the game world identical to reference images."*

## 2. Hard constraint — do not violate

Ships on **PSVR2 at 90 Hz**: forward shading, MSAA 4×, **Nanite off, Lumen off, no
virtual shadow maps, D3D11/SM5**. Config is in `unreal/SeaplaneVR/Config/DefaultEngine.ini`.

**Do not turn any of that on to make the picture prettier.** Flag any material above
~6 texture samples.

Measured budget headroom (see §6) is real but not generous.

## 3. Environment

- Repo: `C:\Users\User\Desktop\seaplane-vr-game`, branch `main`, remote
  `github.com/drsamdonegan/seaplane-vr-game` (uses **Git LFS**).
- Unreal **5.8.2**, driven headless via `UnrealEditor-Cmd.exe -ExecutePythonScript`.
- Blender **5.2**, headless (`blender -b --python`). **Blender ships numpy but NOT scipy.**
- Shell is Git Bash on Windows. `tools/unreal_art/env.sh` exports the paths and, crucially,
  the MSYS guards — without `MSYS_NO_PATHCONV=1` and `MSYS2_ARG_CONV_EXCL='*'`, a
  `/Game/Foo` argument silently becomes `C:/Program Files/Git/Game/Foo` and captures
  render nothing.
- Level: `/Game/SeaplaneVR/Maps/L_Island`.

There are **uncommitted C++ changes** in `unreal/SeaplaneVR/Source/` (flight model,
game mode). Those are the user's, unrelated to the art work — leave them alone.

## 4. Toolchain

Everything is scripted under `tools/unreal_art/`. Run Unreal Python via
`bash tools/unreal_art/run_py.sh <script.py>` after `source tools/unreal_art/env.sh`.

**Terrain**
- `steepen_island.py <src.npz> <dst.npz> <Zref> <p> <band>` — remaps Z on the outer coast
  so the island meets the sea as a cliff. Lagoon excluded via a morphologically-closed,
  hole-filled land mask. Lagoon-floor carve exists behind `SEAPLANE_LAGOON_CARVE=1` but is
  **off by default and should stay off** (see §7).
- `gen_island_hi.py <npz> <out.fbx> <ratio> <name>` (Blender) — decimate, smooth, strip
  slivers, pack vertex colour + cavity, export FBX **and** a `_decimated.npz` of exactly
  what renders. Env: `SEAPLANE_SMOOTH=12 SEAPLANE_SMOOTH_FACTOR=0.75 SEAPLANE_EDGE_LIMIT=5.0
  SEAPLANE_CAVITY_GAMMA=6.0`.
- `swap_island_hi.py` — imports the FBX and assigns it to `A_Island_T3_Reference_UV`.

**Vegetation**
- `plan_scatter.py tools/unreal_art/scatter_plan.json` — offline (numpy) placement planner.
  Supports `water_clear_m`, `clump{cell_m,threshold,seed}`, `edge_inset_m`.
- `clear_veg.py` then `apply_scatter.py` — **must be two separate editor sessions.**
- `gen_trees.py` (Blender) — pines from alpha-masked needle cards.
- `gen_needle_tex.py` — the needle spray RGBA texture.
- `build_needle_mat.py` — masked two-sided card material.

**Water / surf / sky / rock**
- `gen_foam_band.py` (Blender) — surf band derived from the rendered mesh's z=0 contour.
- `add_foam_band.py`, `add_deepplane.py`, `fix_water_lighting.py`, `gen_water_n.py`,
  `gen_rock.py` + `rock1.json`, `gen_sky.py` + `sky1.json`, `reimport_*.py`.

**Look / verification**
- `grade.py` with `SEAPLANE_GRADE=<config.json>` — sun, skylight, fog, post, material params.
- `lock_exposure.py` — **exposure is locked to manual; keep it that way** (§7).
- `render.sh <Seq> <outdir> <w> <h> [fps] [fmt]` — renders through the real game renderer.
- `mkseq.py` with `SEAPLANE_SPEC=<spec.json>` — builds a camera sequence.
- Sequences: `LS_Compare` (5 reference poses), `LS_IslandFlythrough`, `LS_TopDown`,
  `LS_Probe`, `LS_Horizon`.
- `surface_test.py` — exact point-in-triangle test of placements against the rendered mesh.
- `cmp_rock.py` — rock tone comparison, hue-based mask.

## 5. What is done

- **Vegetation placement.** Was 75–210× too dense on rock faces, admitted overhang
  undersides (`nz_min = -0.10`), had no waterline reject, and put 40,000 pebbles in the
  lagoon. Now 70,304 → ~8,100 instances with clumping, waterline rejects and rim inset.
- **Sea cliffs.** Island now meets the water as a 40–60 m wall rather than a ramp.
- **Pines.** Alpha-masked needle cards, 158–254 tris/tree.
- **Water.** Was on `TLM_VOLUMETRIC_NON_DIRECTIONAL`, which discards the normal — the sea
  was physically incapable of showing ripple or glint. Now `TLM_SURFACE_PER_PIXEL_LIGHTING`.
- **Horizon.** A deep plane at z = −45 m closes the seam where the seabed mesh ended.
- **Rock.** Metre-scale bedding, vertical karren fluting, warm tint.
- **Surf.** Follows the real waterline.
- **Sky.** Cumulus now sit on the horizon line.
- **Exposure locked to manual** — see §7, this invalidated all earlier measurements.

## 6. Measured state

**Performance** — 600 frames, `-game`, 2000×2040 (PSVR2 per-eye):

| | median | p95 |
|---|---|---|
| FrameTime | 6.19 ms | 7.22 ms |
| GPUTime | 6.25 ms | 7.01 ms |
| RenderThread | 5.82 ms | 6.77 ms |
| GameThread | 1.00 ms | 1.16 ms |

56 % of the 11.1 ms budget. **But**: mono, desktop GPU. Stereo ≈ 1.6–1.8× with instanced
stereo → ~10–11 ms, at the limit here, and PS5 is weaker. Render thread nearly equals GPU,
so **draw-call count is the thing to watch**.

Repro:
```bash
timeout 150 "$SEAPLANE_UE" "$SEAPLANE_PROJ" /Game/SeaplaneVR/Maps/L_Island -game \
  -csvCaptureFrames=600 -csvGpuStats -ExecCmds="t.MaxFPS 0" -NoLoadingScreen \
  -NoScreenMessages -Unattended -ResX=2000 -ResY=2040 -ForceRes -windowed -NoVSync \
  -nosplash -nopause -stdout
```
CSV lands in `%LOCALAPPDATA%/UnrealEngine/5.8/Saved/Profiling/CSV/`. Parse with
`csv.field_size_limit(10**9)`.

**Art match** — `python tools/unreal_art/cmp_rock.py`:

| | coverage | mean | std | p5 | p50 | p95 |
|---|---|---|---|---|---|---|
| REF_A | 12.9 % | 117.3 | 60.0 | 47.0 | 94.3 | 233.7 |
| render | 3.9 % | 171.7 | 38.6 | 87.9 | 181.0 | 218.0 |

Foliage: reference 14.3 % of frame at mean luminance 46.8; render 16.2 % at 37.8.

## 7. Traps — read before touching anything

These cost hours each. They are not hypothetical.

1. **`apply_scatter.py` used to silently discard 45 of 49 instance batches** while
   reporting success and returning `saved: True`. Cause: writing `cast_shadow=False` onto
   a Blueprint-inherited component **re-instances it from the CDO and drops the static
   mesh assigned moments earlier**; `add_instances` then adds nothing and returns cleanly.
   **Rule: set component properties AFTER `add_instances`, never before.** Also verify
   in-process — `made[k] = len(xf)` records what you *asked for*.

2. **Destroy and spawn must be separate editor sessions** (`clear_veg.py`, then
   `apply_scatter.py`).

3. **Auto-exposure invalidated every material measurement** taken before it was locked.
   Histogram auto-exposure over 0.03–8.0 absorbed a 40 % `RockBrightness` cut entirely.
   Exposure is now `AEM_MANUAL`, min == max == 1.0, bias −0.25. **Keep it locked.** Any
   number in older docs predating the lock is unreliable.

4. **Threshold classifiers shift their own pixel population.** A delta can move the wrong
   way while the picture improves. This caused three separate over-fits, including one
   that turned the foliage pale sage and one that produced near-black shadows and a dead
   sky. **Look at the frame. Use numbers only to confirm what the eye already found.**
   `cmp_rock.py`'s mask is hue-based for exactly this reason — an earlier mask required
   `lum > 105`, excluding the shadow tail it was meant to measure.

5. **Mask-based vertex edits tear this mesh.** The island is a closed solid and the basin
   is not a heightfield. A column mask catches the underside (539k verts, 27.5k stretched
   edges); a surface-proximity test cuts through connected geometry near basin walls
   (30 m fins). Any Z remap must be continuous in *both* the mask weight and the height —
   a clamp at z ≤ 0 tore the waterline open, and `z**p` with p<1 has infinite slope at 0,
   which tore it again.

6. **Blender's collapse decimator bridges distant vertices** — source max edge 0.8 m,
   0.22 decimation max edge 155 m. Those fins hang across the whole scene.
   `SEAPLANE_EDGE_LIMIT` strips them.

7. **Thin flake features in the T3 source** catch sun on a shaded wall and read as pale
   ribbons floating in mid-air. They survive every decimation ratio. `SEAPLANE_SMOOTH`
   removes them.

8. **`used_with_instanced_static_meshes` must be True** or every HISM silently falls back
   to default grey. Hit on two separate materials.

9. **`swap_island_hi.py` matched `"Hi" in name`** and kept the last hit — `SM_Seabed_T3_Hi`
   also lives in that folder, so it swapped the island for the seabed. Match exact names.

10. **`Material.expressions` is deprecated in 5.8** — you cannot read an existing material
    graph. Author new ones or probe parameters by name.

11. **`SceneDepth` returns nothing for translucency under forward shading.** Water depth is
    driven off absolute world Z instead.

12. **Line traces are unusable here** — collision is complex-as-simple, and 5.8 Python
    `HitResult` exposes no `.location` / `.impact_normal`.

13. **`Actor.add_component_by_class` doesn't exist in 5.8.** HISM comes from a Blueprint
    built via `SubobjectDataSubsystem` (`make_hism_bp.py`).

14. **A GUI Unreal editor holding the level makes headless saves unreliable.** Check
    `tasklist | grep UnrealEditor` before a long run.

15. **Blender has no scipy.** Morphological ops in Blender scripts are hand-written.

## 8. The one open item

**Shaded rock is too light and too blue.** Sunlit rock matches; shade does not. The
reference's shade is warm grey and much darker. This is why measured rock *coverage* is
3.9 % against 12.9 % — our shadowed rock fails a "warm" test the reference's passes.

Approaches already tried, with results, so they are not repeated:

| approach | result |
|---|---|
| expand albedo texture tonal range | std 29.5 → 29.2. Rendered tone is dominated by lighting, not albedo. |
| raise `RockNormalStrength` | no effect on spread |
| raise sun-to-ambient ratio | near-black shadows, dead flat sky — **reverted** |
| skylight → flat cubemap ambient | fixed the hue, killed the level. **Note: mode and intensity were changed together, so this test was confounded and may deserve a clean re-run.** |
| warm tint on captured skylight | worked on hue, not level. Currently `(255, 214, 158)` at intensity 1.55. |
| post-process contrast 1.14 → 1.24 | helped, kept |
| cavity AO gamma (last change) | `gen_island_hi.py` was clipping cavity (raw range −6.8..6.8) straight to 0–1, so 42 % saturated at 1.0 and AO barely existed. A gamma of 6.0 spreads it (p10 0.085, p50 0.936). p5 92.7 → 87.9, std 38.1 → 38.6. **Measured only — not yet visually verified.** |

**Suggested next steps, in order:**

1. **Visually verify the cavity change** just made — render `LS_Compare` and look at
   `f.0020.png` against `REF_C_lagoon_wide.png`. Sweep `SEAPLANE_CAVITY_GAMMA` (try 4, 8,
   12) and `RockCavityAmount`. This is the most promising untried direction because it
   darkens *recesses specifically* rather than cutting ambient globally.
2. **Re-run the cubemap-ambient test cleanly** — change only the mode, then sweep intensity
   to find the value that preserves sunlit level. The earlier failure changed two variables
   at once.
3. If neither closes it, the honest answer is that it needs **real occlusion**, i.e. baked
   GI. That means converting to Static mobility, generating lightmap UVs for an
   890k-triangle mesh, and giving up the dynamic sun — a lighting-architecture decision
   for the user, not a slider. See §9.

## 9. Deliberately not done

**Lightmap bake.** Both lights are **Movable** and all 156 mesh components are non-Static,
so Lightmass has nothing to bake — a bake produces no result. The island is imported with
`generate_lightmap_u_vs = False` and has no lightmap UVs, which is almost certainly why two
earlier attempts blew the scene to near-white. Making it bakeable is an architecture change
with no performance argument behind it at 56 % of budget. **User's decision.**

**Lagoon floor carve.** The bowl is genuinely deep (11.2 m median, 46 % deeper than 12 m),
so deep blue was correct for the geometry. Re-carving tore the mesh twice. Solved instead
via attenuation — long absorb distance (12.5 m) keeps shallows clear, short deep-colour
crossover (21 m) keeps the 42 m ocean navy. **Those two must be tuned together.**

## 10. Verify a change

```bash
source tools/unreal_art/env.sh
bash tools/unreal_art/render.sh LS_Compare "$(pwd)/tools/unreal_art/out/cmp" 960 540 30 PNG
python tools/unreal_art/cmp_rock.py
```

Then build a side-by-side and **look at it** — framing in `LS_Compare` is now matched to the
references, so comparisons are like-for-like:

```python
from PIL import Image
W=880; h=int(W*9/16)
o=Image.new("RGB",(W,h*2))
o.paste(Image.open("references/art_target/REF_C_lagoon_wide.png").convert("RGB").resize((W,h)),(0,0))
o.paste(Image.open("tools/unreal_art/out/cmp/f.0020.png").convert("RGB").resize((W,h)),(0,h))
o.save("tools/unreal_art/out/sbs.png")
```

Frame indices: `f.0004` ↔ REF_A, `f.0012` ↔ REF_B, `f.0020` ↔ REF_C, `f.0028` ↔ REF_D,
`f.0036` ↔ REF_E.

Full session history and reasoning: `docs/ART_MATCH_GOAL.md`.
