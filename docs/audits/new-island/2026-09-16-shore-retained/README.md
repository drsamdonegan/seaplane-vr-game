# Qualified shoreline retained as complete V32/c23

This continuation integrates the previously reviewed ShoreCap_V2 geometry,
ShoreDepth_V1 optical atlas and ShoreTransition_V1 materials into the saved game.
All 822 approved natural plants remain in their exact placements. This is progress
on NI-AAA; the full environment, current package and played arrival are still open.

## Source and saved game

- Terrain: `artifacts/islands/island_02/massing-v032/DriftwoodCove_Massing.blend`,
  SHA256 `ed77ddc0fdd87c364fabea01c04d518e6a8592977f077d982e6d1b8833b9c548`.
- Complete terrain and canopy: `canopy-v023/DriftwoodCove_Canopy.blend`,
  SHA256 `7ba68c312512fec20e7f0867e347bfafb59c852e529ba9b63dcf244f309248ed`.
- Saved map SHA256 `db8db7491f01c1b7de67e9d9ea932b27ef776a9b0714d76a3cc3053ebfe2ca1a`.
  Previous map `a3c1ad55fd0914cd5820b3b9a141172c49115e525321dcb6b3030d9a06c7283e`
  is preserved in the apply receipt for rollback.
- Eighteen fresh native meshes in Massing_V32; existing four qualified local surface
  assets and three qualified water assets are reused. Only six material slots on
  sectors03/04 and the one shared water slot change; all other bindings remain.
- Terrain, canopy, water, limestone and lagoon recipes now select the same assembly.
  The new water verifier preserves the complete inherited water verification chain;
  the surface verifiers validate the six explicit overrides and their pinned assets.

Both Blender sources were saved/reopened through Blender MCP. All18 solids are closed
with1,981,118 triangles;16 exports are byte-exact V31 and two match the repaired cap
topology. All9269 shared controls,15 clear arch rays,9 arch contacts,19 depths, shore
hinge,822 plant roots, spacing and protected envelopes pass. The full optical atlas
was regenerated from V32: raw depths, filtered depths, coverage and PNG are exact to
the reviewed ShoreDepth input. PNG SHA256 is
`0b907e3bc8829f411287cdf5f2eb73f21a355db6179616911bcc290fa114132f`.

Native CHECK passes18 meshes,105 cliff contacts (max error0.000467cm),19 depth samples,
7 clear route sweeps,822 roots (max error0.005567cm),16 jetty contacts,529 home actors
and1697 protected home packages. The complete observed world matches the qualified
preview after canonical mesh paths/tags are normalized. The saved map was explicitly
reopened and matched the retained world and package inventory.

## Render review and remaining work

Actual1280x900 images were inspected after complete PNG readback:
[flank](flank.png), [beach and arch](beach.png), [whole island](aerial.png),
[home shore](home.png). The pale submerged strip remains removed and the connected
cliff foot is retained. The jetty, arch and natural canopy remain intact.

The broad smooth cliff panels, repeated horizontal beds, pale continuous banks and
uniform rim surfaces remain conspicuous. Continue reference-led geology and shore
art from this saved version. The source scale and protected navigation envelopes
remain fixed unless a later scoped revision explicitly changes them. Do not repeat
the completed tree replacement or the depth-only/transition experiments.

This continuation does not add motion, played flight, stereo or performance acceptance.
The previously qualified material study measured paired GPU deltas +0.084..+0.169ms
close and -0.035..+0.065ms aerial in monoD3D11SM5. It used sparse camera frames, not
continuous footage. The public launcher still selects the older lagoon-ripples1-1
package; this saved art revision is not a new packaged delivery.

## Diagnosed differences and operation history

An extra native shading comparison stopped the first APPLY before mutation. Inspection
found one underwater sector04 rock vertex where tangent X differs by a single packed
step:0.4015747905 to0.3937007785 at eight incident triangle corners. All positions,
surface normals, UV0, oriented winding, handedness and every other tangent component
are exact to the qualified meshes. The exact finite difference is pinned in
`qualified-tangent-delta.json`; no global tolerance or source normal guard changed.
The full shader-attribute fingerprints and failed/read-only receipts are retained.
The subsequent APPLY and actual views pass with this disclosed difference.

The first tool-list connection occurred before the editor listener was ready; it
failed without an operation. Tool discovery succeeded after listener8648 appeared.
Unreal8648/controller `aaa04-shore-retention-native-1` and Blender23240/controller
`aaa04-shore-retention-source-1` provide the raw operation receipts. Neither editor
overlapped the other. No C++ or Blueprint change was needed.

C free space had fallen to550MB. The historical build-cliff-entrance23-1 archive was
moved toD with every one of58 files hashed before, after, and through its original
path junction. No file was discarded;2.32GB was recovered. All new large source,
native and audit files use D-drive storage through workspace junctions.

The final generic layer audit, reopened image, clean owner closure and scoped Git/LFS
checkpoint are recorded in `completion.json`, `manifest.json` and `raw.zip`.
