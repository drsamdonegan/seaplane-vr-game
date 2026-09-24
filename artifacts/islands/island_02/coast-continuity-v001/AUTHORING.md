# AAA84 source checkpoint

## Native continuation and user steering — supersedes source-only next steps below

Source02 was imported, saved and checked through serial Unreal MCP owner19376
(second owner reused an earlier PID; controller native-2 start time disambiguates).
All2,995,942 triangle corner positions and UVs match source exactly, maximum normal
packing error.3891degrees;4,928,916 render vertex colours pass. See native-fidelity-review,
color-fidelity, asset-hash and native-import receipts. Native trial namespace is
/Game/SeaplaneVR/Islands/Island02/CoastContinuity_V1Trial.

Combined terrain/apron/shelf atlas recomputed. Initial guard failed because rasterized
overlapping faces extended past the comparison rectangle while their neighbours were
excluded. Restricting comparisons to the complete selected footprint fixes this;
the original.05cm guard is unchanged, maximum reconstruction error.0005303cm.
1951changed terrain pixels,1849changed combined pixels,902encoded pixels.
Derived ShallowCorner02 material changes only the depth texture in CoastalEnvelope20;
compiled and saved without errors. Six additional native views actually inspected:
entrance original/candidate, both water-hidden, and center original/candidate.
The large entrance boundary remains visible, so no production promotion. No candidate
collision, fresh asset, motion or packaged acceptance is claimed. Do not rerun import.

All transients were restored and the exact AAA83 world reloaded before the user's
NI-D11 giant-rock request. Prior preservation passed569pins/31external/19unrelated/
2selectors. Production subsequently advances separately under coastal-boulders-v001;
its GAME-STATE entry is authoritative. Do not assume AAA83 is still current.
NI-AAA remains ACTIVE / PROGRESS. This candidate is retained evidence, not delivery.

## Earlier source stage

Production remains AAA83, map SHA89ca8310b378fa3e64babb6cb6f25017ef3ceec403a35b1c08c67fd1fe239a66,
selected archive D:/SeaplaneVR-Builds/new-island-coastal-envelope-1/archive/Windows.
No native trial assets or production scene edits were retained this pass.

Valid candidate: DriftwoodCove_ShallowCorner02.blend, SHA785f8307c78d1f457f915fc64fb186ceae2219051651752831d7248a51455c45.
SM_Island02_ShallowCorner02.fbx SHA83075fe55532f51be0bac6d774a3a0fdfd0943ca0b7656d95bacfff313dff76f.
native-expectations.npz SHA8737945c2bce8efabbafb44554935c65c864ae24cd80b00bd00a6aa274bc90ba.
1,497,993 vertices /2,995,942 triangles. See source-manifest.json,
export-manifest.json, proposal-closed.json, topology-proof.json and preservation.json.

Seven native diagnostic images were inspected in art-native/aaa84-* runs:
toe original/no-shelf/dry/dry-no-shelf and entrance original/no-shelf/dry.
Shelf contributes angular submerged blocks; hiding it does not remove the
pillar-aligned entrance seam. These are diagnostic observations, not visual acceptance.
Native world was restored/reloaded and editor19376 closed before Blender12272.

02 locally refines near-surface underwater faces before recessing the two corners
up to1.39m. Dry geometry above-.8m and central22m navigation corridor stay exact.
All vertex heights remain unchanged. Custom FLOAT_VECTOR corner normals preserve
unaffected normals exactly; UVs and point colours use barycentric provenance.
Whole-edge topology audit passes, with no new unmatched/boundary edges. Save/reopen
checks passed before FBX export. The original8509-object master remains untouched.

REJECTED: ShallowCorner01 blend/FBX and proposal-navigation have boundary gaps from
one-cut-point neighbour clipping. Retained only as rejected local evidence. Do not
import or promote them. Earlier fan/ear trials also failed; use proposal-closed only.
The corrected split occurs only with at least two plane vertices. Author02/export02
already ran; these one-shot operations must not be repeated blindly.

Next: with no Blender owner, open a new sole Unreal editor and inspect canonical
AAA83. Adapt native-pilot.py (currently inspection/views/close only) using the
arch-recess-v001 import/fidelity helpers. Import02 in a unique CoastContinuity trial;
verify positions, normals, UVs, roles, colours and affected collision. Recompute the
combined terrain/apron/shelf bathymetry while retaining CoastalEnvelope20 treatment.
Review actual matched entrance, water-hidden, lagoon, jetty and moving views before
any promotion. No new gameplay, VR performance or visual acceptance is claimed.

Controllers: gates/mcp/aaa84-coast-continuity-native-1 and
gates/mcp/aaa84-coast-continuity-source-1. Source close returned success. Preservation
passes569 pins,31external,19unrelated and2selectors. NI-AAA stays ACTIVE / PROGRESS.
The user-requested18.5m/82board rickety jetty is already in the selected AAA83 build;
latest packaged jetty_shore image was re-inspected. Never halve its length again.
