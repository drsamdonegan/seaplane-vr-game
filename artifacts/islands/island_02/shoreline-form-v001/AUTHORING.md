# ShorelineForm01 — AAA51 working shoreline revision

Continue NI-AAA from GAME-STATE. Parent commit7bcb5304 is the delivered MineralBeach02
revision. The user accepts the cliffs and asks for beautiful trees, beach and water.
This pass reduces the raised sand lip beside the lagoon. It is modest local progress,
not final reference parity, a completed AAA environment, or user/VR acceptance.

## Diagnosis and shape

Fresh native close, side-profile and float-height views showed a steep dry/wet bank.
The lip persisted in an unlit control. Actual source rays and the current shader were
inspected before choosing geometry. Earlier BeachProfile02 and ShelfFairing01 addressed
other submerged areas. Broad radiance/reflection changes remain rejected; do not repeat.

Official Blender MCP inspected the saved BeachStones01 master. `propose.py` computes a
smooth height compression around the waterline, with near-water slope ratio0.28, fading
to the old profile at dry vertices+0.9 m and deep vertices-2.5 m. Spatial masks confine it
to sand/seabed. All XY positions, topology, material roles and protected whole faces
through the central jetty strip and turning box stay exact. Rock and other material
vertices are fixed with a1–3 m fade. Source 1/native 1 of the bounded3-cycle allowance.

One almost-collinear face 943212 initially failed the normal-direction guard. That
unmutated proposal and guard diagnostic remain. Its vertices were pinned with the same
boundary fade; the final proposal has no flipped faces. No guard was weakened.

1136 vertices /2533 faces change by-0.168463/+0.467934 m. Thresholds constrain VERTICES,
not every point on adjoining triangles. Measured interpolated changes above+0.9 m reach
4.66 cm and below-2.5 m reach19.55 cm. Do not claim those entire height regions are exact.
The protected region keeps the central jetty and turning FACES exact.

`author.py` adjusts 3131 affected/adjacent normal faces; all other corner normals, UVs,
contact colors and 6054 unrelated source objects remain exact. 693 of 2454 stones move
only vertically to preserve their original maximum exposure above the actual surface.
612492 vertices of 1834 nearby stones were tested against old/new BVHs; every tested
stone remains embedded. Thirteen unchanged grass roots retain at least2.04 cm burial.
Trees, grass prototypes, wind, cliff shape/materials and actual jetty are unchanged.

## Reproducible source and transfer

- Parent `shore-contact-v002/DriftwoodCove_BeachStones01.blend`, SHA
  `2669dafe3f29a142d5e083f8cc3bcefc30dbbfb0df9559f5debd1d47a5155192`.
- Saved/reopened `DriftwoodCove_ShorelineForm01.blend`, SHA
  `58f199118b2657fda7029aaf4df910c53a4c612dd41c836ed5db1bf7ab7b74b5`.
- `export.py` exported only the terrain FBX through official Blender MCP. Historical
  trees/grass in the full master are proxies: NEVER reimport those. Current trees are
  the 18 TwigContinuity derivative sources and grass remains BeachTufts02.
- `prepare-atlas.py` updates 2447 actual changed geometry pixels in the retained
  ShelfFairing atlas, followed by the inherited finite filter; 2597 encoded pixels
  differ. Ten newly dry samples. Older dry-land samples incorrectly represented deep
  buried ground; the changed footprint now represents the actual bank including zero
  depth above water. Raw atlas pixels elsewhere remain exact. No physics/wave changes.
- Native namespace `/Game/SeaplaneVR/Islands/Island02/ShorelineForm_V1Trial`.
  Copied water material changes only its destination optical-depth texture. Direct
  TextureObject bindings (omitted by the common graph signature) are also checked.
  Existing live wave/time, foam, reflection, regional water and instance parameters stay.
- One terrain mesh binding, one water material binding,693 stone Z offsets. All other
  fields across593 actors remain exact, allowing only<=6.67e-16 rotation/scale roundoff
  from Unreal's transform getter/setter. Source identity matched every stone to within
  0.000006 cm. Restore an unsaved candidate by loading the saved map; avoid roundoff loops.

All 2,985,174 imported triangles match source positions exactly; UV error zero, maximum
normal packing error0.3891 degrees. All 4,891,124 render colors match authored contact mask
within 8-bit red packing, GBA exact. 45 paired complex-collision navigation/jetty controls
are exact; 82 changed bank rays match Blender within 0.000937 cm. Triangle counts, actor
counts, instance groups and materials-per-component do not increase.

## Native review and save

Close/profile/float before-after pairs, candidate beach/aerial, and fresh close were
actually viewed. 42 native moving-camera frames retained; 003/021/040 actually inspected.
These samples support a softer sand lip and gentler shelf. Broad sediment still looks
too uniform and the work remains short of references. Live water is not matched-time
between these stills. The fresh close image precedes full texture-streaming settlement;
packaged warm-camera captures own the delivered full-detail appearance.

Editor24884 saved, editor23816 reopened the exact world and assets. Map SHA
`e65a4c147603b9ea5521c0c92f543134fdda2fc3db15637c4c98d68ff1e753ed`;
BuiltData remains`148e438ff455bf0e38e27abe7cba44cdf4364ba0e2d22675b210fd6b03b11589`.
Read saved-manifest.json, package-reverified.json, launcher-selection.json and the audit
for current delivery completion. Original source/map rollback and prior archives remain.

The first save succeeded but its receipt asserted4 assets; FBX import had also created
five unassigned placeholder materials. RECOVER_SAVE_RECEIPT verified the already-saved
map and all 9 assets without repeating the save. Mesh defaults are the original production
materials. First close capture was superseded during shader compilation; close-2 is the
retained image. The pre-existing engine CustomDepthWorldUnits D3D11 debug shader warning
recurred; candidate water compiled without errors. Source/native attempts are retained.
The first cook dependency check inherited the superseded ShelfFairing texture requirement.
The new package correctly excluded that unreferenced texture; the checker now substitutes
the current atlas in the verified water graph, and all current dependencies pass.

The importer created this new namespace on C. With all native owners closed, its exact
nine files were moved to D and a junction kept the same project path; every SHA verified.
All further large outputs use D. See storage-relocated.json. No other directory was moved.

One GPU owner only; use official Blender MCP and serial Unreal MCP. Scripts/receipts
are guarded one-shot operations. Never blindly rerun a completed import/save/proposal.
No C++ or Blueprint changed. No new editor ABAB measurement was required for the same
geometry/draw groups and shader operations; packaged mono CSV does not imply VR90Hz.
