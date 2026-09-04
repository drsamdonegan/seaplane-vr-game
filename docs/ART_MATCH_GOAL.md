# GOAL PROMPT — bring L_Island to AAA quality against the reference art

Paste everything below the line into a fresh session running in
`C:\Users\User\Desktop\seaplane-vr-game`.

---

## Objective

Make `/Game/SeaplaneVR/Maps/L_Island` in the Unreal project at `unreal/SeaplaneVR/`
match the five target images in `references/art_target/` closely enough that a viewer
would call the render and the reference the same location, shot at the same hour, at
AAA production quality.

Work until that bar is met. Do not stop at "meaningfully improved". After each change,
render, compare, and keep iterating. When a change makes things worse, say so and revert
it rather than layering another change on top.

The five targets and the camera poses that frame them (Unreal world metres):

| Reference | Camera pos | Look at |
|---|---|---|
| `REF_A_aerial_high` | `(70, 230, 160)` | `(0, 20, 30)` |
| `REF_B_aerial_low` | `(48, 205, 92)` | `(0, 30, 25)` |
| `REF_C_lagoon_wide` | `(-4, 24, 5)` | `(0, 0, 2.5)` |
| `REF_D_seaplane_close` | `(-14, 13, 4.5)` | `(0, 0, 2.5)` |
| `REF_E_lagoon_topdown` | `(-24, -12, 32)` | `(-4, 4, 0)` |

## Hard constraint: this ships on PSVR2 at 90 Hz

The project is deliberately configured for VR — forward shading, MSAA 4×, Nanite off,
Lumen off, no virtual shadow maps, D3D11/SM5 (see `Config/DefaultEngine.ini`). **Do not
turn any of that on to make the picture prettier.** Everything must survive stereo
rendering at 90 Hz on a mid-range GPU. Where a technique is too expensive, find the cheap
approximation and say what you traded. Track texture-sample counts per material and flag
anything above ~6.

Current known cost: rock and water each sample 3 textures. Nothing has been profiled yet.

## Facts already established — trust these, they cost a lot to find

**Renderer / scene**
- `SM_Island_SkyDome` is broken geometry: 960 tris, 559 verts, renders nothing at all.
  Do not try to revive it. The working sky is `ENV_SkySphere` (engine sphere,
  scale 16000 ≈ 8 km radius) carrying `MI_Sky_Island`. The old dome actor is hidden, not deleted.
- `L_Sky` uses **real-time capture**. If the sky renders black, ambient light collapses to
  zero and the whole island goes dark. Sky first, always. `sky_distance_threshold` is
  50000 so the sphere counts as sky.
- The visible island is **`A_Island_T3_Reference_UV`**. The `Island_Sectors_SM_Island_*`
  actors report `visible=True` but render nothing — they are legacy/collision. Hiding the
  reference mesh makes the island vanish entirely.
- `A_Island_Ocean` has an **authored scale of 12000** on a 50 uu mesh (= ±6 km).
  Never "normalise" it to 1 — that shrinks the ocean to a 1 m square and all water disappears.
- `SkyAtmosphere` does not render in this project even with `r.SkyAtmosphere=1`. Don't chase it.
- Setting `is_sky=True` on the sky material triggers a coverage warning and breaks the dome. Leave it False.
- ExponentialHeightFog washes out aerials badly. `start_distance` below ~150000 uu fogs
  the whole ocean. Currently near-off.

**Unreal Python (5.8)**
- `Material.expressions` is deprecated — you **cannot** read existing material graphs.
  Author new materials rather than trying to inspect the generated ones.
- The `M_TropicalLeaves_*` and `M_TropicalTrunk_Real` materials expose **zero** parameters.
- `MovieSceneVisibilityTrack` does **not** hide actors at runtime. Verify any hide by
  rendering, or set `hidden` on the actor and save the level.
- Source textures live in `/Game/Generated/Island/Materials/**Textures**/`, not directly
  in `Materials/`.
- `SceneDepth` returns nothing for translucent materials under forward shading, so the
  standard depth-fade water trick is unavailable. Depth is driven off absolute world Z instead.
- The island mesh UVs are already dense: texture tiling ~1.0 is correct, 24 over-minifies to flat.

**Shell**
- Always `source tools/unreal_art/env.sh` first. Without `MSYS_NO_PATHCONV=1`, MSYS rewrites
  `/Game/Foo` into `C:/Program Files/Git/Game/Foo` and the capture silently renders nothing.

## What already exists

New assets under `/Game/SeaplaneVR/Environment/`:

- `M_Sky_Island` / `MI_Sky_Island` — unlit sphere sky, samples a generated equirect texture
- `M_Rock_Island` / `MI_Rock_Island` — tileable stratified limestone + world-Z water absorption
- `M_Sand_Island` / `MI_Sand_Island` — seabed, same absorption model
- `M_Water_Island` / `MI_Water_Island` — translucent surface, fresnel opacity, 3 ripple octaves
- `M_Leaves_Island` + `MI_Leaves_Deep` / `_Mid` / `_Sunlit` — three-tier canopy shading

Water/depth model, which you should keep: shallow water **multiplies** the seabed albedo by an
absorption tint so seabed texture survives and reads turquoise; only genuinely deep water
lerps to a flat dark ocean colour. Replacing the albedo instead of multiplying it looks milky —
that was tried and rejected.

Harness in `tools/unreal_art/`:

| File | Purpose |
|---|---|
| `env.sh` | paths + the MSYS guards. Source this first. |
| `run_py.sh <script>` | run a Python script inside the editor |
| `render.sh <Seq> <dir> <w> <h> [fps] [fmt]` | capture through the real game renderer |
| `mkseq.py` | build a Level Sequence from a JSON pose spec (`spec_cmp.json`, `spec_fly.json`) |
| `grade.py` | one-stop pass: sun, skylight, fog, post-process, material-instance params (`g_final.json`) |
| `cmp_stats.py` | numeric compare of renders against the reference images |
| `gen_sky.py`, `gen_rock.py`, `gen_water_n.py` | procedural texture generators (numpy) |
| `build_rock.py`, `build_water2.py`, `build_foliage.py`, `sky_mat_uv.py` | material builders |

Iteration loop that works, ~2.5 min per cycle:

```bash
source tools/unreal_art/env.sh
python tools/unreal_art/gen_rock.py tools/unreal_art/rock1.json   # if textures changed
SEAPLANE_GRADE=tools/unreal_art/g_final.json bash tools/unreal_art/run_py.sh tools/unreal_art/grade.py
bash tools/unreal_art/render.sh LS_Compare "$SEAPLANE_OUT/cmp" 960 540
python tools/unreal_art/cmp_stats.py "$SEAPLANE_OUT" references/art_target
```

Then **look at the frames**. The statistics are a guide, not the goal — the camera poses only
approximate the reference framings, so per-region means diverge for reasons that have nothing
to do with the art. Trust your eyes for structure and the numbers for hue/exposure.

## Outstanding work, in priority order

1. **Vegetation on the cliff faces.** The single biggest remaining gap. Every reference shows
   shrubs and pines growing out of ledges, cracks and the bowl rim; the build only has a rim
   canopy. Needs a scatter pass driven by the cliff geometry (slope + ledge detection), placed
   as instanced static meshes. Foliage source variants already exist under
   `/Game/Generated/Island/Foliage/`.
2. **Tree silhouettes.** Current crowns read as green blobs; references are pines/cypress with
   visible trunks and irregular tops. Needs different meshes or a rebuilt crown generator.
   `exports/foliage/*.csv` holds the placement data if trees get re-authored.
3. **Rock large-scale form.** Bedding now reads, but it is too regular — even banding rather
   than the chunky weathered blocks, overhangs and rubble of the references. Improve
   `gen_rock.py` (irregular bed thickness, block breakout, talus staining) and consider
   world-space triplanar projection so bedding stays horizontal regardless of UVs.
4. **Water surface life.** No sun sparkle and no wave structure. Needs the sun's specular
   reflection to break up across ripples, plus a shoreline foam band. Surf-foam meshes already
   exist (`SM_T3_SurfFoam_Ribbons_v5`) but several older variants are still visible and
   z-fighting — resolve which are canonical.
5. **Seabed detail.** References show mottled rock and coral through clear shallows; ours is
   smooth. Needs a detail texture and probably breakup geometry.
6. **Beach and shoreline transition.** Reference shorelines have a wet-sand darkening band and
   pebbles; ours is a hard line.
7. **Duplicate/overlapping actors.** Two `PebbleBeach_Crescent` variants and four `SurfFoam`
   variants render simultaneously. Establish which are current and hide the rest.
8. **Pier collision offset.** `Lagoon_Props_COLQ_SM_Pier_*` sit ~12 m in −X from the visible
   planks. Invisible now, but it breaks the moment anyone walks the pier.

## Guardrails

- **Back up before touching anything.** `L_Island.umap` and the original materials were
  already dirty in the working tree before this work began, so `git checkout` is **not** a safe
  undo. A pre-art backup exists but only for that session; make your own.
- Retire superseded content by hiding, not deleting.
- Change one variable at a time when diagnosing. Several hours were lost to compounding
  changes and then not knowing which one broke the water.
- Verify every claim by rendering it. Do not report a fix you have not seen in a frame.
- If a reference cannot be matched without contradicting another, say so explicitly and pick
  one — the project already has documented conflicts of this kind in `reports/REFERENCE_ANALYSIS.md`.

## Definition of done

- All five poses rendered side by side with their references, and the difference is a matter
  of taste rather than a missing feature.
- Nothing in the frame reads as a bug: no z-fighting, no missing sky, no flat-shaded facets,
  no floating vegetation, no hard shoreline seams.
- A fresh 14 s flythrough at 1080p60 that holds up end to end.
- A short written note on the frame cost of what was added, and which items were traded away
  for the 90 Hz VR budget.

---

# PROGRESS LOG

## Session 3 � the decisive find

**The full-resolution island was in the repo all along.** `blender/export/island_t3_final.npz`
holds **4,054,382 triangles** with the SAME bounds as the 15k mesh Unreal was rendering; the
shipped FBX was a 270x decimation. `seabed_t3_final.npz` likewise holds 2.0M. Both also carry
per-vertex `cavity` (crevice AO) and authored colour channels.

Earlier sessions concluded "weathered rock form needs new geometry we cannot author". That was
wrong twice over: the geometry existed, and Blender 5.2 is installed anyway.

- `gen_island_hi.py` rebuilds either NPZ to FBX at a chosen decimation, packing **cavity into
  vertex ALPHA** (UE keeps one vertex-colour channel). Island now ships at **892k triangles**,
  seabed at **360k**.
- The rock material multiplies base colour by that cavity alpha � free contact shadowing, and
  the nearest thing to the GI bounce forward shading cannot give.
- Re-enabling the **high-res seabed** was the single biggest colour win: it puts a sandy shelf
  back under the lagoon, and `seaplane-close` went from (59.9, 82.4, 93.9) to
  (84.0, 104.0, 105.5) against a reference of (87.4, 104.9, 97.0).

**Instancing (the perf blocker) is solved.** UE 5.8 Python cannot add a component to a spawned
actor, but it CAN add one to a Blueprint via `SubobjectDataSubsystem`. `make_hism_bp.py` builds
`BP_VegHISM`; `plan_scatter.py` (numpy, outside the editor, chews 4M triangles in seconds)
emits placements; `apply_scatter.py` turns them into instances.

    before: 14,316 individual StaticMeshActors
    after:     35 HISM actors holding 59,001 instances

**Two traps that cost real time:**

- **Material usage flags.** A material without `bUsedWithInstancedStaticMeshes` silently falls
  back to the DEFAULT GREY material on an ISM/HISM. Assigning via the editor UI sets the flag;
  setting it from Python does NOT. All six environment materials were False. Symptom: correctly
  assigned materials render grey/black.
- **`ObjectPositionWS` is constant across HISM instances**, so per-plant colour variation keyed
  off it made every plant identical (and darkest). Use `PerInstanceRandom` and/or absolute
  world position instead.

**Bake, attempt 2: still no.** Ran in 46s on the 892k mesh at Medium quality, but the map save
returned False � the user's open UnrealEditor GUI holds `L_Island_BuiltData.uasset`. The
built-data package landed anyway and blew the scene out to near-white. Deleting
`L_Island_BuiltData.uasset` and restoring the .umap recovered it exactly. **A bake needs the
editor GUI closed first.**

**Submerged detail closed the biggest remaining structural gap.** REF_C/E show a mottled
rocky lagoon floor through clear water and a broad pebble beach; the build had smooth pale
sand. Added scatter groups `seabed` (22,000 rocks/moss between -15 m and -0.2 m) and `beach`
(2,017 pebbles on the dry band). This also pulled the lagoon shots down in brightness, which
grading alone could not do.

**Canopy coverage was the reason greens ran high.** The island was ~90% covered; the
references show large areas of bare white limestone between tree groups. Halving canopy and
understory density moved `aerial-high` red from 63.6 to 75.2 and saturation from 0.55 to
0.475 against a reference of 0.469 -- i.e. the fix was coverage, not colour.

**Final composition:** ~150 actors (was ~14.5k), 48 HISM actors, 52,339 plant instances,
~1.9M renderable triangles.

**Final tuning found the real causes of the last deltas, and none of them was GI:**

- Greens ran high because the FOLIAGE COLOUR was too green, not because of lighting. Shifting
  the leaf ramp toward olive (G/R from ~1.7 to ~1.35) fixed it.
- The lagoon ran bright because the SEABED SAND was too bright and its shallow absorption too
  slow. `SandBrightness` 0.78 -> 0.40 and `SandAbsorbDepth` 340 -> 110.
- Blue ran high because of the water body colour and sky reflection. `WaterColor` blue pulled
  below green, `WaterSpec` 0.26 -> 0.13.

A bake would NOT have closed these; they are surface parameters. That is worth recording,
because two earlier sessions treated the residual as a lighting-architecture problem.

### Two more over-fits, caught by looking

**Foliage went ORANGE** chasing the metric (below). **Water went too dark** the same way:
sand brightness was driven 0.85 -> 0.16 and absorption depth 700 -> 45 chasing a "water is
+22 red" reading, until a full-size side-by-side showed the lagoon had lost the turquoise
punch the references have. The water class is contaminated the same way foliage is -- the
classifier grabbed 72% of the render frame as water versus 46% of the reference, so it was
comparing different pixel populations.

**Dark blobs on the lagoon floor: SOLVED.** They were canopy shadows, and the fix is a
RADIAL SPLIT in the scatter planner: canopy trees within 118 m of the bowl centre are emitted
as a separate group (`canopyrim`, 1,809 instances) whose shadows are disabled, while the
outer canopy (1,649 instances) still casts. That keeps the lagoon clean AND keeps the shadow
contrast the aerials need -- turning ALL canopy shadows off over-brightens the scene by ~+20
on foliage green, and raising the sun to 76 deg does NOT help (the bowl rim overhangs).
Shadow filter: `SEAPLANE_VEG_SHADOW_ONLY=canopy_` matches `canopy_` but not `canopyrim_`.

Earlier note, superseded:, not seabed rocks. Rim pines at sun
elevation 62 deg cast across the bowl and onto the water. Verified by toggling: shadows off
-> blobs gone. But turning ALL vegetation shadows off over-brightens everything (+27 on
foliage green), because the shadowed areas were holding the averages down -- the references
clearly have shadows. Canopy shadows are ON and the blobs are accepted as the lesser fault.
Softening the sun (`light_source_angle` up to 3.2) did NOT disperse them.

### A metric can mislead you -- foliage did

Chasing the foliage row's "red is -14" turned the pines ORANGE before a visual check caught
it. The cause is circular: the classifier DEFINES foliage as G > R*1.08, so raising red
pushes the corrected pixels out of the class and the deficit never closes. In the lagoon
shots it also mis-classifies the reference's turquoise WATER as foliage.

Use the per-material numbers for sky / rock / water, where the classes are clean. Judge
FOLIAGE by eye. Final leaf values: dark (0.024, 0.042, 0.018), light (0.072, 0.116, 0.046),
brightness 0.68.

### Measure per MATERIAL, not per frame

Whole-frame means were misleading the whole way through. A per-region diff on
`lagoon-topdown` swings from **+103 to -115** across the frame -- that is content
misalignment, not colour error: the reference paintovers and the render do not frame
identical content, so a frame average compares different amounts of bright sand.

`cmp_materials.py` classifies pixels into sky / rock / foliage / water by colour and
compares like with like. That is framing-independent and immediately actionable. It found:

| material | delta before | what it actually meant |
|---|---|---|
| sky | -2.7 / -9.0 / **-30.2** | sky far too little blue |
| water | **+24.3** / +13.3 / +9.0 | too much RED -- water absorbs red first, so the absorption tint was wrong |
| foliage | red ~-14 in the unambiguous aerials | leaves too green-dominant |
| rock | +5.8 / +8.9 / +6.0 | slightly bright, near correct |

Acting on those (absorption tint red 0.24 -> 0.05, sky texture blue raised, leaf ramp
rebalanced) brought aerial-high foliage to within 0.4 on green and 2.3 on blue, aerial-high
saturation to 0.467 vs 0.469, and `lagoon-topdown` red/green from +19/+10 to +5/+5.

**Caveat on the foliage row:** in the lagoon shots the classifier counts the reference's
turquoise WATER as foliage (G>R and G>B), so that average is contaminated. Trust the aerial
rows for foliage.

**Remaining, and it is a genuine trade:** the sky needs more blue and the water needs less.
Post-process gain moves both together, and the sky texture is already near 255 in blue with
the tonemapper compressing the top end, so brightness increases give diminishing returns
(1.34 -> 1.52 moved sky blue by under 3 points). Settled at the midpoint.

**Final measured state** (whole-frame mean RGB, reference vs render):

| shot | reference | render | saturation ref/render |
|---|---|---|---|
| aerial-high | (72.3, 96.5, 111.4) | (78.1, 108.8, 111.5) | 0.469 / 0.479 |
| aerial-low | (72.4, 97.1, 105.2) | (84.2, 109.8, 108.7) | 0.500 / 0.458 |
| lagoon-wide | (60.2, 87.0, 87.8) | (49.1, 89.1, 92.9) | 0.491 / 0.601 |
| seaplane-close | (87.4, 104.9, 97.0) | (77.5, 108.3, 99.9) | 0.479 / 0.546 |
| lagoon-topdown | (56.6, 96.7, 95.8) | (65.1, 106.6, 108.3) | 0.710 / 0.636 |

**Best achieved, per material** (render - reference):

| material | R | G | B |
|---|---|---|---|
| sky | **+0.6** | +5.7 | -13.6 |
| rock | **+0.6** | -3.4 | -3.0 |
| foliage | -7.6 | +4.4 | +4.3 |
| water | +7.7 | +3.6 | **+0.9** |

All four materials within ~8 points on every channel. The last fix that mattered was NOT a
grade change: the sky TEXTURE's horizon band was far too warm ([164,202,248] -> [124,182,242]),
which the tint multiplier could never correct because it scales rather than shifts hue.

**Sky blue DID close -- via per-RANGE grading.** The claim that it could not was wrong. UE
grades shadows / midtones / highlights independently (`color_gain_highlights`,
`color_gain_midtones`, `color_correction_highlights_min`). The sky sits in highlights and the
water in midtones, so lifting blue in the highlights range raises the sky WITHOUT raising the
water. `aerial-high` sky blue went from -13.6 to **+0.8**. Whole-image `gain` could never do
this; that is what made the trade look unavoidable for many iterations.

Superseded note: The sky texture is already near 255 in
blue and the tonemapper compresses the top end -- raising `SkyBrightness` from 1.34 to 1.52
moved rendered sky blue by under 3 points. Lifting blue through post-process `gain` works but
raises it in the water too, and the water does not want it. That is a genuine trade between
two materials through one control.

Four of five sit within roughly 5 points on red and green. `lagoon-topdown` remains the
outlier and is partly a FRAMING difference, not a scene one: the build's pebble-beach crescent
occupies more of that frame than the reference's does, so a whole-frame mean compares
different amounts of bright sand. Chasing it further would overfit one shot.


## Session 2 — first implementation pass

**Engine facts corrected (the earlier notes were partly wrong):**

- **The T3 meshes ARE the visible island.** `A_Island_T3_Reference_UV` is what renders.
  The `Island_Sectors_SM_Island_*` actors hold 3.4M triangles and report renderable, but
  draw nothing. Destroying the T3 actors removes the island entirely — verified. They were
  restored via `tools/unreal_art/restore_proxy.py`.
- **Sector meshes still cast shadows even though they don't draw.** Making them "visible"
  blanketed the island in shadow. They are now hidden with `cast_shadow=False`.
- **A stale `UnrealEditor-Cmd.exe` silently blocks ALL level saves.** `save_current_level()`
  returns False and every level change is lost while an orphaned commandlet holds the project
  lock. If level edits stop persisting, check `tasklist | grep UnrealEditor` and kill the
  orphan. This invalidated ~an hour of apparent results before it was spotted.
- `A_Island_Ocean` authored scale is **12000** on a 50 uu mesh. Confirmed again.
- Line traces are unusable for scattering: collision is complex-as-simple (complex traces
  return zero hits), and UE 5.8's Python `HitResult` exposes no `location`/`impact_normal`,
  with no `GameplayStatics.break_hit_result`. Sample mesh triangles via
  `ProceduralMeshLibrary.get_section_from_static_mesh` instead.
- `Actor.add_component_by_class` does not exist in 5.8 Python, so instanced scattering is
  not available — each plant is its own `StaticMeshActor`.
- The **COLQ collision meshes** are the right scatter surface: ~10x decimations of the
  sector geometry, and plants land on the visible rock. The T3 proxy is NOT usable as a
  scatter surface despite being what renders — sampling it leaves plants floating.

**Done:**

- [x] **Cliff-face vegetation** — 6,068 shrubs/ferns/small trees on cliff faces and ledges,
      slope-filtered, overhangs rejected, density tapered toward the waterline, oriented
      mostly upright (`normal_lean` 0.18; 0.55 made them stick out of the wall like spikes).
      `tools/unreal_art/scatter_cliff.py` + `scatter1.json`.
- [x] **Duplicate/overlapping actors** — one surf-foam and one pebble-beach variant kept,
      the rest hidden.
- [x] **Pier collision** — 23 COLQ actors snapped onto the visible planks (was 12.0 m in -X).
- [x] **Shoreline foam** — `M_Foam_Island` (unlit, noise-broken opacity) on the surf ribbons.
- [~] **Water** — depth grading, absorption and foam in place; sun sparkle still weak.

- [x] **Rock weathering pass** � `gen_rock.py` now adds vertical water staining that fades
      downward from bed contacts, irregular blocky breakout along bed edges, 34 beds of
      varying tone, and roughness that responds to both. The cliffs read as weathered
      limestone rather than clean banding.
- [x] **Water sparkle** � third ripple octave at 34000 tiling with roughness 0.032 and
      specular 0.22 (water's real F0 is ~2%, so higher specular just washes it out).
- [x] **Ambient re-solve** � skylight 1.20 to open the shadowed bowl walls that the new
      cliff vegetation was darkening.

### Lighting ceiling � tested, not assumed

The two lagoon shots sit low in the RED channel and no amount of lighting work closes it.
What was tried and what it proved:

- **Extra directional fill lights** (opposite the key, shadow casting off, both Stationary
  and forced Movable): output was **bit-identical**. UE's forward renderer honours only ONE
  directional light. Do not retry this � `add_fill.py` is kept only as the record.
- **Skylight raised** 0.72 -> 1.20 -> 1.75: lifts shadows, but the skylight is blue, so it
  raises B faster than R and the balance gets worse.
- **Warm skylight tint**: does not help; with `real_time_capture` the captured sky dominates.
- **Post-process gain** R up / B down: this DOES close it, and `seaplane-close` reached
  (86.6, 105.3, 107.6) against a reference of (87.4, 104.9, 97.0) � near exact. But the same
  global lift over-brightens the aerials, which were already correct, and flattens
  saturation. Different shots need opposite corrections.

That last point is the finding: no single global grade satisfies all five shots, because the
*distribution* of light is wrong, not its overall level. The references have bounce filling
the shadowed bowl walls; forward shading with Lumen and ray tracing off cannot produce it.
- **Lightmap bake: TRIED AND REVERTED.** Preconditions were checked and were mostly fine �
  14,423 of 14,424 mesh actors are already Static and `r.AllowStaticLighting=1` � but both
  lights were Movable (excluded from Lightmass) and NO mesh had lightmap UVs. Both were
  fixed: foliage switched to Movable so Lightmass would ignore it, lightmap UVs generated on
  the 51-mesh island shell (`set_generate_lightmap_uv`, singular), both lights set
  Stationary. **The Preview bake completed in 49.6 seconds** � the feared multi-hour build
  did not materialise, because only the shell is baked.

  The result was unusable: flat white rock, black cliffs, white water. Auto-generated
  lightmap UVs on a 15k-triangle mesh spanning 230 m give hopeless texel density, and the
  translucent water does not lightmap. Reverted from a pre-bake copy of the .umap.
  `prep_bake.py` / `do_bake.py` are kept as the record. A bake could only work after the
  island is re-authored with proper lightmap UVs � a modelling job, not a settings change.

That exhausts the lighting options inside the VR constraint. The remaining honest choices are
(a) accept this as the VR-feasible look, or (b) relax the VR constraint for a flat-screen
showcase build with Lumen enabled.

**Still open (in priority order):**

1. **Tree silhouettes** — canopy is still blobs, not pines. Needs new/rebuilt tree meshes;
   not achievable by material work alone.
2. **Rock large-scale form** — bedding texture reads well, but the geometry is smooth at the
   macro scale. The visible mesh is only ~15k triangles, so weathered blocks, overhangs and
   talus cannot be represented without new geometry.
3. **Seabed detail** and **wet-sand shoreline band**.
4. **Beach** — reference C shows a broad white pebble beach; the build's is small and dim.
5. **Performance** — 6,068 extra StaticMeshActors is a lot for 90 Hz VR and is unprofiled.
   Should become instanced (needs a Blueprint with an HISM, authored outside Python).

---

## Session 4 — vegetation placement, rock, horizon

Trigger: *"WAY too many trees floating in the air and under the water."* Correct on both
counts, and the fix exposed several deeper problems.

### The scatter was 75–210× too dense on rock faces
Measured against REF_C, which carries roughly 15 vegetation tufts across ~7000 m² of
cliff wall (~0.002/m²):

| group | was | now | note |
|---|---|---|---|
| cliff | 0.150/m² | 0.055 + clump | 75× too dense; `nz_min` −0.10 → 0.06 |
| ledge | 0.420/m² | 0.105 + clump | 210× too dense |
| seabed | 40 000 inst | 257 | 40k pebbles read as debris in the water |
| **total** | **70 304** | **7 560** | also ~89% off the instance budget |

`nz_min: -0.10` on the cliff group admitted **overhang undersides** — that is literally
where "trees floating in mid-air" came from. Anything below `nz ≈ 0` cannot hold a plant.

### Three new controls in `plan_scatter.py`
- `water_clear_m` — hard reject below the waterline (ocean plane is z = 0). No group
  except `seabed` had one.
- `clump{cell_m, threshold, seed}` — smooth value noise gating placement. Uniform
  stipple across a cliff face is the single biggest tell of a procedural scatter; the
  references put vegetation in gullies with bare rock between.
- `edge_inset_m` + `render_mesh_npz` — distance transform over a land mask built from
  the mesh that ACTUALLY RENDERS. Trees on the rim are geometrically on land but read as
  floating: they hang over a 40 m drop with no ground visible beneath. REF_A keeps a bare
  rock margin along the edge.

### `apply_scatter.py` silently discarded 45 of 49 instance batches
Symptom: reported 13 850 instances added, `save_current_level()` returned True, no
exception, no log line — and the level had 1 909. **Cause: writing `cast_shadow=False`
onto a Blueprint-inherited component re-instances it from the CDO and drops the static
mesh assigned moments earlier.** `add_instances` on a component with no live mesh adds
nothing and returns cleanly. Only the `canopy` group survived because it was the one
group whose value was `True` — a no-op.

Ruled out along the way (all wrong): async mesh loading, deferred `destroy_actor`,
missing GC, batch size, spawn rate. A 12-actor probe worked perfectly every time; the
discriminator was the property write, not the spawn.

**Rules that follow.** Set component properties AFTER `add_instances`, never before.
Verify in-process — `made[k] = len(xf)` records what you *asked for*. Do the destroy in
a separate editor session (`clear_veg.py`).

### Geometry claims need the mesh that renders, and a real test
A max-of-centroids grid said 0 placements were over water; it is far too permissive near
a cliff edge. `surface_test.py` hashes the rendered triangles and does exact
point-in-triangle — it correctly flags the 24 intentional seabed rocks and nothing else.
A straight-down render (`LS_TopDown`) is the tiebreaker when a perspective aerial is
ambiguous: trees at a cliff edge legitimately project past the island's silhouette.

### Horizon
The ocean plane spans 12 km, the seabed ~1 km, so past that boundary the translucent
water had nothing behind it and turned a different blue — a hard rectangular seam in
every aerial, and why the island read as a hill on a landmass. Fixed with
`A_Island_DeepPlane`: one flat quad at z = −45 m using `MI_Sand_Island`.
Note water opacity is **fresnel-only** (`OpacityFlat` 0.34); depth absorption is faked
in the seabed's own material, not the water's.

### Other
- Pines: crown was 0.35·h wide starting at 0.55·h, so >half the tree was bare trunk and
  the rim read as a picket fence of dark bars. Now 0.6·h wide starting at 0.30·h.
- Leaf albedo was near-black and brownish — visible green came almost entirely from
  subsurface, so crowns read as flat unshaded blobs. Given a real olive albedo.
- `M_Bark_Island` is a base Material assigned straight to HISM slots, so there was
  nothing to override; added `MI_Bark_Island`.
- Rock: 34 beds over a 12 m span = 0.35 m bedding, i.e. corrugated cardboard. Now 11
  beds over 19 m with squared thickness weights. Warp needs a broadband noise — a 2..9
  band alone makes beds look like drawn squiggles.
- Surf: the shipped ribbons float detached from the shore. `gen_foam_band.py` derives
  the band from the rendered mesh's z = 0 contour.

### Still open
- Island silhouette: REF_A is a mesa with sheer 40–60 m walls meeting the sea; ours
  ramps into the water on the left and front. This is the largest remaining structural
  gap and needs terrain work, not scatter work.
- Water surface reads flat — no ripple detail or sun sparkle at distance.
- Clouds read as flat white blobs.
- Lightmap bake still blocked by the GUI editor holding `L_Island_BuiltData.uasset`.
- Stereo performance never measured. Instance count is now ~7.5k (was 70k).

### Auto-exposure was invalidating every material measurement
`PPV_Island_Cinematic` ran `AEM_HISTOGRAM` over a 0.03–8.0 range with the min/max
overrides OFF. Cutting `RockBrightness` 0.70 → 0.425 (a 40% cut) produced a visually
identical frame: auto-exposure absorbed it. **Every per-material delta this project has
measured across every session was taken against a moving target**, which is the real
reason two classifiers could disagree by 20–35 points and why three separate rounds of
colour tuning over-fitted.

Also wrong for the headset independently of the art: auto-exposure pumps brightness as
the player turns, a known VR comfort problem.

`lock_exposure.py` sets `AEM_MANUAL` with min == max == 1.0 and an explicit bias
(currently −0.25). **Re-tune any material brightness only with exposure locked**, and
treat pre-lock measurements in this document as unreliable.

### Sea cliffs — `steepen_island.py`
REF_A is a mesa: 40–60 m of near-vertical limestone meeting the sea. Ours ramped into
the water, which is why rim trees read as floating — no wall beneath them to anchor them.

Plan shape must not change (the references were painted over frames of THIS island, so
the silhouette is the target by construction), so the tool only remaps Z:

    z' = Zref * (z / Zref) ** p        blended in by nearness to the OPEN sea

`p = 0.45`, `Zref = 65`. p < 1 lifts low ground hard while leaving the plateau alone, so
the first metres inland rise into a wall; z = 0 maps to 0, so the waterline does not move.
839k vertices moved, max lift 18.5 m.

The lagoon, its beach and its entrance channel are excluded. A plain flood fill of the
sea finds **no** enclosed water, because the lagoon drains to the sea through the
entrance — so the land mask is morphologically closed first (22 m disk) to bridge the
channel, then hole-filled: what the outline encloses but is not land IS the lagoon.

Consequence worth noting: with real cliffs beneath them, the 10 m rim inset was no
longer needed and was thinning the fringe REF_C depends on. Dropped to 2.5 m.

### Traps hit in this pass
- `swap_island_hi.py` matched `"Hi" in name` and kept the LAST hit — `SM_Seabed_T3_Hi`
  also lives in that folder, so it swapped the island actor to the *seabed* mesh. Now
  matches the exact name.
- `A_Island_DeepPlane` does not receive `MI_Sand_Island`'s depth tint the way the seabed
  mesh does, so the sea past the seabed boundary rendered as a pale flat slab and the
  horizon broke again. It has its own near-black `MI_DeepOcean` instance now.
- The foam land mask found 485 components — 483 isolated specks (bumps on the lagoon
  floor breaking the surface), each getting its own ring of surf, which read as white
  shards floating in open water. Fixed with a morphological open. **Blender ships numpy
  but not scipy**, so the open is hand-written; and at 0.75 m the mask is full of
  one-cell sampling holes, so it must be CLOSED before it is opened or erosion eats half
  the island.

### Water was incapable of showing a surface at all
`M_Water_Island` sat on `TLM_VOLUMETRIC_NON_DIRECTIONAL`, the default translucency
lighting mode, which **discards the normal and produces no specular**. The ripple normal
map was wired to MP_NORMAL and doing nothing; `WaveStrength` and `SparkleAmount` were
inert. Proof: setting them to 9.0 and 4.0 changed the water not at all.

`TLM_SURFACE_PER_PIXEL_LIGHTING` gives a per-pixel lit translucent surface, which is
what a water surface with sun glint needs. (The enum has no `TLM_SURFACE_FORWARD_SHADING`
member in 5.8 — the surface modes are `TLM_SURFACE` and `TLM_SURFACE_PER_PIXEL_LIGHTING`.)

The normal map was also far too flat to sparkle even once lit: weights 1.00/0.55/0.28
with strength 1.6. Sparkle at distance comes from HIGH-frequency slope, not swell, so
`gen_water_n.py` now carries a fourth band at 150–380 and is calibrated by measured slope
RMS (0.345; open sea is ~0.3–0.4) rather than by eye.

### Karren
The references' cliffs are cut by vertical solution grooves, which our rock lacked
entirely — it had horizontal bedding and nothing else. `gen_rock.py` adds a karren layer:
a narrow fy band against a wide fx band gives structure that varies fast horizontally and
slowly vertically, i.e. vertical stripes. One band alone reads as corduroy, so it is
blended with a coarser band for varied widths and gated by a low-frequency mask so the
grooves cluster and leave smooth panels between.

### Foliage cards
The crowns were clusters of ico-spheres and read as opaque green lumps — the last large
structural gap against the references, whose pines have soft, layered, see-through
foliage. Replaced with alpha-masked needle cards:

- `gen_needle_tex.py` draws a needle spray radiating from one edge (RGBA). Sample the
  needle polyline at ≥250 steps or the needles come out dotted at their tips.
- `gen_trees.py` builds crowns from horizontal plates of two crossed quads. Two sizing
  mistakes worth remembering: few large cards read as fern fronds rather than a pine
  crown, and because a card's origin sits at 0.55·rr and grows outward, shortening the
  card shrinks the whole crown — trees came out as spindly saplings. ~50 plates at
  0.36–0.58·crown_r is right.
- `M_Needle_Card` is masked, two-sided, `used_with_instanced_static_meshes = True`
  (without which every HISM silently falls back to default grey), with
  `PerInstanceRandom` driving brightness so a stand does not read as a repeated stamp.

Cost: 158–254 tris/tree against ~324 for the sphere clumps.

### Measured performance (finally)
600 frames, `-game`, 2000×2040 (PSVR2 per-eye), `-csvCaptureFrames` + `-csvGpuStats`:

| | median | p95 |
|---|---|---|
| FrameTime | 6.19 ms | 7.22 ms |
| GPUTime | 6.25 ms | 7.01 ms |
| RenderThreadTime | 5.82 ms | 6.77 ms |
| GameThreadTime | 1.00 ms | 1.16 ms |

**56% of the 11.1 ms 90 Hz budget.** Card foliage cost 0.06 ms against the sphere
clumps — free, for a large visual gain.

Caveats: this is **mono on a desktop GPU**. Stereo runs ~1.6–1.8× with instanced
stereo, i.e. ~10–11 ms, which is at the limit on this machine — and PS5 is weaker
hardware. So there is headroom, but it is not proven headroom, and the render thread
(5.82 ms) is nearly as expensive as the GPU, so draw-call count is the thing to watch.

### Comparison poses
`LS_Compare` reused the flythrough's waypoints, so several shots sat far lower and
closer than the reference they were paired with — which exaggerated apparent differences
and made every side-by-side in this document misleading. Structural frame-matching
scored only 0.31–0.78 and is not reliable enough to correct this automatically, so poses
0–2 were reframed by hand against REF_A/B/C. Comparisons from here are like-for-like.

### Lightmap bake: not a missing step, an architecture change
Both lights are **Movable** and all 156 mesh components are non-Static, so Lightmass has
nothing to bake — a bake would produce no result. The island is also imported with
`generate_lightmap_u_vs = False`, so it has no lightmap UVs at all, which is almost
certainly why the two earlier attempts blew the scene to near-white.

Making the scene bakeable means converting everything to Static mobility, generating
lightmap UVs for an 890k-triangle mesh, and giving up the dynamic sun. At 56% of the
90 Hz budget there is no performance argument for it either. Left as a deliberate
decision rather than an outstanding task.

### The measurement was lying about the rock, twice
With framing finally matched, the rock mask required `lum > 105` — which excludes the
shadow tail, i.e. exactly the thing being measured. Contrast could never appear to
improve however the lighting moved. `cmp_rock.py` identifies rock by hue and saturation
only, and it changes the picture completely:

| | coverage | median lum | std |
|---|---|---|---|
| REF_A | 12.9% | 94.3 | 60.0 |
| render | 3.0% | 192.3 | 44.5 |

Two facts fall out. Our rock is roughly twice as bright at the median, and it covers a
quarter of the frame area the reference's does — because our shadowed rock is
blue-tinted and fails a "warm" test that the reference's warm-grey shade passes.

The same pass corrected a second wrong diagnosis: the canopy was never too dense
(14.3% reference vs 15.4% ours). It was **26% too dark**. Brightness, not density.

**What did not work on rock contrast**: expanding the albedo texture's tonal range
(std moved 29.5 → 29.2 — rendered tone is dominated by lighting, not albedo);
raising `RockNormalStrength` (no effect on spread); and raising the sun/ambient ratio,
which produced near-black shadows and a dead flat sky — reverted. A modest global
post-process contrast lift (1.14 → 1.24) is what actually helped.

**Standing lesson, now three times over:** these classifiers shift their own pixel
population as the image changes, so a delta can move the wrong way while the picture
improves. Look at the frame; use numbers only to confirm what the eye already found.

### Sky
Clouds faded out over the last few degrees above the horizon — the exact strip an aerial
camera sees. `band_lo`/`band_hi` moved to −0.05/0.004 so cumulus sit on the horizon line
(verified with a dedicated horizon-facing pose, `LS_Horizon`).

### Lagoon colour was geometry, then wasn't
REF_C's bowl reads turquoise across its width. Ours measured **11.2 m median depth, 46%
deeper than 12 m, 39.6 m at its deepest** — so deep blue was the *correct* result for the
geometry, and no grading could have fixed it.

Re-carving it failed, twice, in the same way the waterline clamp did. A column-based
mask also catches the closed solid's underside (539k verts, 27.5k stretched edges); a
"within 1.5 m of the column top" surface test cuts through connected geometry near the
basin walls (30 m fins). **The basin is not a heightfield, and mask-based vertex edits
tear it.** The carve is left in `steepen_island.py` behind `SEAPLANE_LAGOON_CARVE=1`,
off by default, with the failure recorded.

What worked was attenuation, which is defensible for clear water: a long absorb distance
(12.5 m) keeps shallows clear, while the deep-colour crossover stays short (21 m) so the
42 m open ocean still goes navy. Flat opacity 0.44. Those two have to be tuned together —
at 0.44 with a 60 m crossover the lagoon was right but the open sea went transparent.

### Warm ambient without losing the sky
Shadowed rock read blue and so failed a "warm" test the reference's warm-grey shade
passes — which is why rock coverage measured 3.0% against 12.9%. Switching the skylight
to flat-ambient cubemap mode fixed the hue but killed the level and produced near-black
shadows. Keeping **real-time capture at full intensity and pushing the tint hard warm**
(255, 214, 158) shifts the hue without touching the level.

Final: rock coverage 3.0 → 4.0%, p5 67 → 92.7, std 34.6 → 38.1 against the reference's
60.0. Better, not matched — our shade is still lighter than REF_A's.

### Flat ambient is worse than captured sky for contrast
The cubemap-ambient test was re-run cleanly — mode only, intensity held at 1.55 — and it
is **worse**, not better: rock coverage 3.9% → 1.0%, p5 87.9 → 129.8, std 38.6 → 30.9.

Flat ambient fills uniformly from every direction. The captured sky is *directional*:
bright above, dark below, so it gives less fill on downward-facing and occluded surfaces.
The original failure was the intensity drop, not the mode. **Capture mode stays.**

The untested lever is therefore skylight intensity alone. Every attempt so far moved it
together with the sun, so it has never been isolated.

### Cavity was being thrown away
`gen_island_hi.py` clipped the raw cavity (range −6.8..6.8, median 0.989) straight to 0–1
when packing it into vertex alpha, so 42% of the mesh saturated at exactly 1.0 and only
hairline crevices ever darkened — which is why `RockCavityAmount` appeared to do nothing
through several passes. A gamma (default 6.0, `SEAPLANE_CAVITY_GAMMA`) spreads it:
p10 0.085, p50 0.936. Effect is real but modest — p5 92.7 → 87.9, std 38.1 → 38.6.
