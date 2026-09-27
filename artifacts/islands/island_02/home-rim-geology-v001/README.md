# Home upper-coast art increment — H216

The exposed home-island upper cliff now uses a continuous limestone band in place
of the earlier folded, inflated rim. Its upper contour blends into the nearby
wooded ground. The existing lower coast continues below an18m cut.93trees whose
support changed are translated onto nearby ground. Existing tree meshes, counts,
rotations, scales, materials and root deformation are retained.

This is an incremental improvement toward NI-AAA, not full visual acceptance.
Some thin angular soil/stone facets and rather uniform bedding remain. Both
islands' angular beach/water transitions are the next priority in NEXT-ART.md.
GAME-STATE owns the current delivery state. No flight tests were run.

## Reproducible source

- `HomeUpperLimestone17.blend` is the editable mesh source. `upper-geometry17.npz`
  and `coast-geometry17.npz` preserve its exact coordinates, topology, material
  indices and custom normals for export. `chosen-source.json` selects17.
- `export.py` runs through Blender MCP, converts using the saved native component
  frames and verifies both FBX coordinates/normals. `export-final.json` pins them.
  Both final meshes import with no lost triangles.
- `HomeCoastEnvironment18.blend` adds the exact93native tree pose records to the
  unchanged mesh source. `root-actual.json`, `author-root18.py` and
  `bind-final-source.py` bind that recipe to the saved native world.
- `author16.py` owns the source construction. Its cut inputs are
  `rebuild-plan07.npz`, `physical-boundary07.json`, `cut-chains07.json`,
  `coast-cut10.npz`, and the byte-pinned `limestone-relief-source.npz` reused from
  the earlier home treatment of the compact island's limestone relief.
  `clean17.py` removes unused vertices without changing face positions/normals.
- Sources01..16 and the rejected trial12 remain locally available for study;
  they are not delivery sources. REVIEW.md records the failures and decisions.

## Native scope and review

Two new assets under `/Game/SeaplaneVR/Islands/HomeUpperRim_V1` replace six
render/query/physical mesh bindings. Upper LOD triangles:
338069/101420/33807/11833/4057; lower:
573061/171919/57307/20058/6877. Section collision is enabled and the original
query body's complex/two-sided flags are copied.94original assets stay exact.

The snapshot comparison covers677actors. It permits only the declared mesh and
material-slot bindings and93tree translations. All other observed fields are
exact.96source-derived static surface traces pass, with maximum0.004476cm error.
These are scenery contact checks, not flight or headset tests.

Ten `roots17-*` native views were personally reviewed, followed by three
`persisted-*` views after save/reopen. `visual-review.json` holds actual reviewed
image hashes and remaining defects. The build helpers require a completed
package, six reviewed packaged scenery images, restored protected logs and no
live authoring/runtime owner before selecting both existing launchers.

`saved-manifest.json`, `source-final.json`, `delivery.json` and
`closure-audit.json` are authoritative when present. No new native owner should
be started while the package build is active. The temporary dispatcher must be
restored from `dispatcher-before.py` before packaging; this pass restored it.
