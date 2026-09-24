# Seaplanes export audit — readiness for a VR game world

*Agent audit, 2026-09-04. Read-only. Cited by `docs/goals/GAME-PLAN.md`. Numbers are read from
the shipped `config_echo.json` and the source; where a figure is an estimate it says so.*

**Executive summary**
1. The export is five landform meshes + 3 tree prototypes in one 61 MB `island.glb` (~959k verts / ~1.9M tris), two EXR sidecars, three scatter CSVs and `config_echo.json` — a look-dev payload, complete for rendering stills.
2. Everything a runtime needs is absent: **zero colliders, zero LODGroups, zero lightmap/UV1, zero tangents** anywhere in the repo — `grep` for `Collider|LODGroup|uv2|Unwrapping` across `Assets/Seaplanes` returns one comment and no code.
3. A sea sheet to 20 km and a seabed to 1.5 km already exist; the sea is one 250k-vert mesh that cannot be culled or streamed, and there are no distant landforms.
4. The `IslandConfig` + `DeterministicRng` + `CodeVersion` architecture is genuinely sound and should be kept as the source of truth; what must move to Unreal is *runtime* data (collision, LODs, nav), not authoring.
5. Five recurring fragilities: stale docstrings that contradict the code they sit on, a blanket `try/catch` in `ExportBuilder`, `-Task all` silently omitting `export`, self-reported mesh defects nothing gates on, and hardcoded absolute paths.

---

## 1. What the generator produces today

`IslandMeshGenerator.BuildAll()` (`IslandMeshGenerator.cs:74`) returns exactly five meshes — `Cliffs, Plateau, Seabed, Water, Arch` (`:9`). **CLAUDE.md's layout table is stale**: it lists "wall, floor, plateau, sea cliffs, slot, sea floor". There is no slot mesh; the inlet is folded into `PlanField`'s SDF and cut out of the single cliff sweep (`PlanField.cs:44`).

Actual counts, read from the shipped `config_echo.json` `meshReport`:

| mesh | verts | tris | extent |
|---|---|---|---|
| Cliffs | 433,323 | 863,728 | one swept strip, shore 2188 m / 1459 pts, rings = (112−(−6))/0.4 ≈ 295 (`IslandConfig.cs:644`) |
| Water | 249,577 | ~496,800 | flat disc y=0 to **r = 20,000 m** (`IslandMeshGenerator.cs:599`) |
| Seabed | 244,171 | ~486,000 | disc to `seaFloorRadius` 1500 m, floor to −210 m |
| Plateau | 28,689 | ~56,000 | 2.5 m grid, reach 281 m (`:457`) |
| Arch | 3,690 | ~7,000 | spans the inlet |

≈ **959k verts / 1.9M tris, 61.3 MB glb**. Radial meshes use `cove.radialSegments = 900`.

Footprint: island ~552 m across (`plateau.radius 250` + `outlineNoise 26`); cove rim r=62 m, height 112 m, pool radius 54.8 m, overhang 14.8 m, enclosure 2.04; inlet bearing 200°, length 360 m, 68–124 m wide.

Scatter: `canopy.csv` 13,861 rows, `coastrocks.csv` 182, `ledgeplants.csv` 158 — columns `x,y,z,radius_m,species,tint_rgb,sky_vis,grounded` (`ExportBuilder.cs:293`).

Textures/LUTs crossing: **only two** — `bedding_lut.exr` (2048-wide bed stack) and `seabed_height.exr` (2048², ±400 m, 0.39 m/texel, R = positive depth in metres). No albedo/normal maps cross at all; Unreal generates its own via `gen_textures.py`.

`ExportBuilder` writes exactly: `island.glb`, `seabed_height.exr`, `seabed_height.json`, `bedding_lut.exr`, `config_echo.json`, `scatter/{canopy,coastrocks,ledgeplants}.csv`.

---

## 2. What is missing for a runtime world

| need | status | where it would be added |
|---|---|---|
| Collision meshes | **absent** — no `Collider` in the repo | simplified hulls from `PlanField` SDF, new `MeshData` in `BuildAll()`, extra glb nodes |
| LODs | **absent** — no `LODGroup` | `radialSegments`/`ringSpacing`/`cell` are already the knobs; emit `Cliffs_LOD1..3` from the same sweep |
| Lightmap UV1 | **absent** — `MeshData` has one UV list (`MeshKit.cs:14`); `GlbWriter` emits only `TEXCOORD_0` (`:209`) | `MeshData` + `GlbWriter` accessor |
| Tangents | **absent from export** — `ToMesh` calls `RecalculateTangents()` (`MeshKit.cs:72`) for Unity only; no `TANGENT` accessor | Unreal's importer can MikkTSpace them from UV0 — but UV0 is unnormalised world-metre planar, and on Water it carries **depth** |
| Sea to horizon | **present** — 20 km radius disc | but it is one uncullable mesh; hardcoded literal, not a config tunable |
| Seabed beyond island | **partial** — geometry to 1500 m only; texture only to ±400 m, clamped to `abyssDepth −210` outside | `plateau.seaFloorRadius`, `SeabedTexHalfWidth` (`ExportBuilder.cs:56`) |
| Distant landforms | **absent** — one island, empty ocean | new generator pass |
| Nav/spawn markers | **partial** — `config_echo` carries `seaplaneMooringDistanceM 13`, `seaplaneYawDeg 168`, `seaplaneDraughtM 0.55`, `beachBearingDeg 20` as *scalars*, not world transforms; the receiver must re-derive position via `field.WaterlineRadius(bearing)` (`SeaplaneBuilder.cs:31`) — logic that does not cross | emit resolved XYZ in `WriteConfigEcho` |
| Runway lane on water | **absent** — the 360 m inlet is the natural lane but is not named or measured | |
| Vertex colours materials rely on | **present and correct** — `COLOR_0` as normalised u16 (`GlbWriter.cs:156`); alpha = baked sky visibility, seabed R = sand mask | |
| Streaming/culling splits | **absent** — Cliffs (864k tris) and Water (497k tris) are single draw/cull units. For 90 fps forward PSVR2 this is the largest single blocker | |

---

## 3. Config-and-determinism architecture

`IslandConfig` is a ScriptableObject holding every tunable across 11 nested groups, plus `Validate()` (`:660`) and derived reporters (`PoolRadius`, `Overhang`, `EnclosureRatio`, `RingCount`, `:620–645`). `DeterministicRng` is PCG-XSH-RR with `Fork(salt)` giving order-independent substreams — so adding a scatter pass does not reshuffle earlier ones (`DeterministicRng.cs:36`). `CodeVersion` (`IslandConfig.cs:578`, currently 73) is stamped into the asset; `ProjectBootstrap.EnsureConfig()` deletes and regenerates a stale asset (`:54–62`), and `configVersion` deliberately defaults to `0` rather than `CodeVersion` so a pre-existing asset cannot claim currency.

The harness (`harness.ps1`) never trusts a batchmode exit code: it greps logs for `error CS\d+` and `ISLAND * COMPLETE`, parses NUnit XML for EditMode, and size-checks every export payload (`:234–254`). EditMode is **61 tests**, not the 38 CLAUDE.md claims — landform invariants (enclosure, overhang, undercut faces down, cliff sweep not inside-out, lagoon not landlocked), RNG determinism/fork-independence, bedding stack tiling, LUT round-trip, C#/HLSL parity, and six glb writer gates including `Positions_Negate_Z_And_Winding_Is_Left_For_The_Importer`.

**Recommendation: keep this as the world source of truth.** A seeded generator with a version-stamped config and 61 headless gates is a far better substrate for an autonomous agent than hand-authored Unreal levels, which cannot be diffed, cannot be regenerated, and would immediately reintroduce the "scene is a document" failure mode this project explicitly designed out. The export is already correctly built as *an output of the config, not a read of the scene* (`ExportBuilder.cs:18–22`). What should move to Unreal is the runtime layer: collision, LOD chains, HLOD/World Partition cells, nav data, gameplay actors. Concretely: extend `IslandMeshGenerator` to emit split, LOD'd, collision-tagged sections, and let Unreal build only what depends on engine runtime types.

---

## 4. Tunables and hard limits constraining scale

- **Units:** metres throughout Unity and the glb; `config_echo.json` declares `"units": "metres; Unreal imports at 100x"` → centimetres in Unreal. Water level y = 0.
- **Axes:** glTF Y-up; `GlbWriter` negates Z on positions and normals (`:122`) and deliberately leaves winding alone (`:54–65`). Unreal's importer applies its own flip; TRAPS records the measured composite as `UE_Y = −Unity_Z`.
- **World origin:** island centred at (0,0,0) — the whole world is one origin, no rebasing. Vertical span −210 m (abyss) to 208 m (bed stack top); rim at 112 m.
- **Hard extents:** water 20 km radius (hardcoded, `:599`), seabed 1500 m (`plateau.seaFloorRadius`), depth texture ±400 m, island 552 m, shadow distance 950 m.
- **Resolution limits:** `Validate()` requires `ringSpacing ≤ thicknessMin/3` (`:666`) — at `thicknessMin 1.2` that pins ring spacing at 0.4 m and is what makes Cliffs 433k verts. Reducing tri count means widening beds, which the anti-corduroy gate resists.

---

## 5. Five biggest fragilities

1. **Stale docstrings that state the opposite of the code beneath them.** `GlbWriter.cs:47` — "COLOR_0 is written as FLOAT, not normalised bytes" — sits 100 lines above `:156` "COLOR_0 as NORMALISED UNSIGNED SHORT, not float." The float version is the exact bug that cost two days. An agent reading the class summary will re-derive the wrong model. Same class: `ExportBuilder.cs:27–31` says water depth "does NOT cross as a vertex attribute", but `Convert()` at `:164` copies `md.Uvs` unconditionally, and `BuildWater` puts depth in `Vector2(depth, 0f)` — so depth *does* ship in Water's `TEXCOORD_0`.
2. **A blanket `try/catch` around the entire export.** `ExportBuilder.cs:91–94` catches everything and logs `[island-warn]`, which `Show-BuilderReport` renders as a yellow Warn. Worse: `harness.ps1:222` wipes `$ExportRoot` recursively *before* Unity runs, so a mid-way failure leaves the consuming repo with a partial world, and the temp-scene cleanup at `ExportBuilder.cs:314–316` is skipped.
3. **`-Task all` does not run `export`.** `harness.ps1:337` runs preflight, compile, scene, editmode, shots. The one artefact the other repo consumes is the one the "run everything" task never regenerates — so a landform change can pass every gate here while Unreal renders the previous world.
4. **Self-reported defects that nothing gates on.** The shipped `meshReport` carries `dryWater 2158` and `slivers 1284`, against doc comments saying "Should be 0" (`IslandMeshGenerator.cs:12–14`). 2,158 water vertices at r 36–62 m carry no depth — inside the cove, the pool the whole project grades. No EditMode test and no harness check reads these fields.
5. **Hardcoded absolute paths and unvalidated categorical data.** `ExportBuilder.cs:41–42` hardcodes `C:\Users\User\Desktop\seaplane-vr-game\...` as the fallback root. And `:299` writes `species` as `r.Palm ? "palm" : "broadleaf"` for *every* CSV — all 182 rows of `coastrocks.csv` and all 158 of `ledgeplants.csv` say `broadleaf`. Any consumer that keys foliage type off that column gets rocks classified as trees.
