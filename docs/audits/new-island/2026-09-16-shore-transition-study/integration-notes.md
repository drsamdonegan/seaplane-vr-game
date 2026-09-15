# Retain the qualified shoreline combination next

This study resolves the east-flank pale strip in the qualified shoreline preview.
Do not repeat the old depth-only experiment, replace plants again, or discard the
cap repair. Full NI-AAA remains active; this is one local improvement.

Integration inputs:
- Complete 840-object source: shore-cap-v002/DriftwoodCove_ShoreCap.blend,
  SHA256 10c1e2a8e480c4591fdd9b5a962789e357fcf440017ee847dde168c425d7760f.
- Two qualified native meshes in ShoreCap_V2; exact vertex positions, section roles,
  triangle connectivity, 48 contacts and 822 plant roots already verified. The 16
  unaffected terrain meshes remain exact V31. The source includes all approved plants.
- Shared join: 213 retriangulated cap faces per sector; generated normals may differ
  only within the declared 659-face incident fan on each sector. No custom normals or
  tolerance changes. All exterior geometry, UVs, roles and positions remain exact to
  shore-rock-v001, not to V31. Read the qualified cap manifest and audit.
- Matching complete 18-mesh optical raster in shore-cap-v002/depth-optics. PNG SHA256
  0b907e3bc8829f411287cdf5f2eb73f21a355db6179616911bcc290fa114132f.
  Three saved ShoreDepth_V1 packages are already verified; do not prepare/import again.
- Four saved ShoreTransition_V1 packages and their hashes in prepared.json. Six bindings
  on sector03/04: slot0 MI_Limestone, slots1/3 MI_Sediment; slot2 stays SurfaceV8 ridge.
  All original materials stay available for rollback. All other terrain bindings stay.

Use a complete versioned terrain/canopy checkpoint and existing canonical integration
conventions (massing-v031/runtime-config.json, native-pilot.py and retention manifests).
Choose fresh version names only after checking what exists. Source authoring and saves
must use Blender MCP; native imports/copies/bindings/saves must use serial Unreal MCP.
Do not overlap editor owners. Prepare and verify complete exported source/expectations,
all822 plant placements and the matching optical assembly before canonical selectors.

First reopen/replay the actual saved study packages and verify them in the new editor
session. Existing transition INSPECT allows a populated destination; APPLY verifies the
prepared graph/package hashes. BUILD is only for an empty new version. The depth helper
now finishes async texture compilation before checking the exact 1024px dimensions.

Canonical integration must update terrain/canopy/water/binding recipes coherently,
including source/native expectations, trace expectations, package/world retention data,
saved map and source hashes. Save and reopen explicitly, then run affected complete
checks and inspect the actual retained view. Do not save just the temporary map while
canonical recipes still describe V31/V5. Existing source/native integrity checks are
useful regression evidence; they do not establish final art, motion, VR or user approval.

Technical evidence: all 11 actual images inspected, including four sparse camera frames;
two six-stage cost comparisons show +0.084..+0.169 ms close and -0.035..+0.065 ms aerial.
This sparse camera pass is not continuous footage. A current package and played arrival
still remain required later in NI-AAA. Preserve the existing launcher throughout.

After retention, address the remaining uniform shore banks and broad/smooth/repeated
cliff beds; reference appearance is still far from the overall AAA target. Continue the
compact cosy lagoon/arch composition and keep aircraft, jetty and all822 plants intact.
