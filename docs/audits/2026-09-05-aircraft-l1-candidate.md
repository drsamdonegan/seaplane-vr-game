# S21 L1 geometry candidate — 2026-09-05

Status: **Blender source candidate; Unreal integration and product acceptance unverified.**
Prepared in the isolated `seaplane-vr-assets-mcp` worktree while the existing Unreal owner
continues P1.A1. This does not advance the live runtime queue or replace its aircraft assets.

The user wants a finished red seaplane in a high-quality lagoon environment, with PSVR2
shore movement, boarding and usable cockpit controls. These geometry changes remove some
blockout shapes; they are one asset step toward that outcome, not a playable game release.

## Authored changes

- A curved hull with shaped shoulders, chine, keel and a 16 cm step replaces the box hull.
- An actual cockpit cutout and thin interior lining replace the opaque cockpit block.
- A cambered wing and shaped ailerons replace intersecting slabs. The fixed wing excludes
  the outer trailing volumes occupied by the controls. The authored 10.5 m span and pivots remain.
- Paint roughness is 0.3. All shape/material tunables are explicit in
  `scripts/aircraft/l1_visual.json`; the original physical parameter file is unchanged.

`build_s21_l1.py` first uses the repaired L0 builder in a separate `_baseline` directory,
then replaces the five visual meshes, applies the cockpit Boolean, validates geometry,
exports centimetre FBX and explicitly saves the candidate blend file through Blender MCP.
The verified L0 export remains separate.

## Measured source evidence

Blender MCP build and saved-file reopen succeeded with 45 objects: 28 render meshes,
five UCX helpers and 12 hierarchy/marker objects. The five replaced meshes are closed,
have no degenerate faces, and have positive signed volume after the applied Boolean.

| Mesh | Triangles | Boundary / nonmanifold edges | Degenerate faces |
|---|---:|---:|---:|
| Hull | 7,832 | 0 / 0 | 0 |
| CockpitWell | 288 | 0 / 0 | 0 |
| Wing | 652 | 0 / 0 | 0 |
| AileronL | 136 | 0 / 0 | 0 |
| AileronR | 136 | 0 / 0 | 0 |

Saved wing dimensions are 170 × 1050 × 16 cm. The original Hull pivot remains at
(0, 0, 0.15) m with local bounds X ±4.1, Y ±0.6 and Z ±0.7 m. The cockpit lining has
a clear opening of 1.376 × 1.016 m; its static throttle clearance is 38 mm.
Those static clearances do not establish hand reach, animated movement or boarding clearance.

Numeric geometry/source hashes: [candidate report](2026-09-05-aircraft-l1/candidate.json).
The generated candidate files are `S21_L1_candidate.fbx` and `S21_L1_candidate.blend`
in `exports/aircraft/L1_candidate`.

Independent persisted-FBX readback passed **32/32 source checks**, covering the 28 render
meshes, five UCX helpers, all 45 model/marker transforms and hierarchy, four named materials,
centimetre metadata, 9,976 render triangles and six fresh source hashes. Exactly the five
intended meshes changed. Rays through the persisted cockpit/throttle opening hit the cut
floor at Z = 0.1 m rather than the former deck. See
[export verification](2026-09-05-aircraft-l1/export-verification.json).

FBX SHA-256: `7122e358c42d6cd08f10c7895bb0e8eba3fd96d960b69438e1125d1078aae9a1`.

## Visual review through Blender MCP

Two CPU Cycles studio views rendered successfully and were inspected:
[front quarter](2026-09-05-aircraft-l1/front-quarter.png) and
[cockpit detail](2026-09-05-aircraft-l1/cockpit.png). The hull and wing now show curved
surfaces and continuous paint highlights. The cockpit cutout is visibly open with a thin
lining and a clear floor; no missing surface or obvious Boolean shading tear is visible
in these views. This is limited to the two inspected views, not an all-angle shading pass.

The aircraft still visibly contains rectangular floats/tail/control blocks, a faceted engine
cylinder, an unfinished seat/panel, and a prop disc without stopped blades. It remains well
below the finished aircraft/cockpit target. These omissions are retained in the review images.

Both views use the same 32 samples, four CPU threads, 960 × 540 resolution, studio lights,
AgX transform and exposure. The preview changes root scale to 0.01 only in separate review
scenes. Candidate blend and sidecar hashes remained unchanged; no preview transform was
exported. Render manifests: [front](2026-09-05-aircraft-l1/front-quarter.json) and
[cockpit](2026-09-05-aircraft-l1/cockpit.json). Their `PASS` means successful artifact
production with preserved source, not visual or gameplay acceptance.

Reproduce by calling the reviewed `build_s21_l1.py` through Blender MCP with
`-- scripts/aircraft/s21_params.json scripts/aircraft/l1_visual.json <output.fbx>`, then
`preview_s21_l1.py -- <output.blend> <preview-directory> front-quarter` and a separate
invocation ending in `cockpit`. Use absolute paths in MCP requests. See `scripts/mcp/README.md`
for setup, discovery and the serial MCP client. Original MCP result logs remain in the main
checkout's `gates/tooling-discovery` directory.

## Remaining integration work

- The UCX Hull and runtime `PhysicsRoot` remain solid boxes. They occupy the cockpit;
  changing render geometry alone cannot establish a boardable aircraft.
- The old import gate assumes primitive part bounds. Define an explicit L1 geometry contract
  before importing, while retaining physical unit, pivot, hierarchy and collision checks.
- Current runtime assembly omits nine source parts, including struts and the prop disc.
  Complete the assembly and measure draw calls; four materials do not imply four draw calls.
- The seat, controls, instruments, propeller, floats, tail and engine still need finished
  geometry/material work. This is not a complete cockpit or the user's AAA visual target.
- Use Unreal MCP for import/scene changes under the live engine owner. Explicitly save,
  then run fresh-process reload, no-op import, collision, assembly and current visual checks.
- PSVR2 movement, boarding, Sense input, flight, packaging and moving stereo visual acceptance
  remain unverified. Source validation and studio renders cannot promote those gates.
