# LeafShade01 — source-derived branch shading

NI-AAA remains active. Parent checkpoint 265708596615326c5459b5b3946cab22fe63c599.
This is a subtle distant-foliage shading improvement and a matching lagoon reflection
refresh. It is not final tree/environment, gameplay or stereo acceptance.

The initial five-material backface-normal trial is UNASSIGNED and rejected for promotion:
visual change was small and source inspection showed the atlas already folds source normals
to the projection hemisphere. Do not repeat or call the trial a proven normal correction.

The existing bough atlas is emission-only albedo. Blender MCP authored a separate AO source
from the exact original projected branches: 935,541 vertices / 107,655 polygons, unchanged positions,
normals and UVs. The final `source-ao-02/recipe.json`, `result.json` and `padding.json` retain
hashes and settings. Cycles CPU 16 samples, AO 16 samples / radius 0.075, 2048px linear atlas;
eight-pixel padding independently per 128px tile prevents cross-tile dilation.
Original source and alpha unchanged. The first radius of 0.12 exceeded the original
0.09 gap between neighbouring tiles (0.045 padding
each side, bough-crown-v001/authoring-config.json). Its claim of being below the gutter
was incorrect. Final source-ao-02 corrects the radius to 0.075; first bake/build/receipts remain
intermediate evidence. The preserved source blend can reproduce the bake. No reference
image was used as a texture.

Four mature-tree far-bough materials sharing this 16 × 16 atlas duplicate the LeafPolish originals.
One grayscale texture sample and three arithmetic nodes per material scale base/subsurface
by `0.35 + 0.65 * AO`. Eighteen slots use these four copies. SmallPlants uses a different atlas and
is excluded. Near leaves, original normals, alpha masks / 0.6665 mip coverage, roughness, geometry,
LODs, instances and roots remain exact. `scope-proof.json` reads original nodes, settings,
protected outputs and explicit opacity/texture/interpolation values. It is an enumerated
graph check, not proof of every hidden Unreal property. All material compiles returned no errors.

The static lagoon reflection was rebaked after tree shading, using the established 1024px × 6
capture at [243669.6, 324892.8, 100], sea hidden, max distance 60000cm and LOD factor 1. The temporary
capture was removed. A copied WaterBake parent/instance references the new cube; every old
graph node/output and inherited parameter remains. Generic graph signatures omit TextureObject
texture pointers, so scope-proof checks the old/new cube pointers explicitly. The first check
failed that reader assumption; it made no scene changes and was corrected. No per-frame capture.

Native comparisons show modest extra depth inside distant branches. Green-pixel RGB differences
are observations, not a quality score. Forty baseline / 41 initial candidate camera frames
and 38 corrected final candidate frames are retained. Only samples 3, 24 and 37 in each
sequence were visually inspected. Camera timing is approximately 3fps,
not full-rate shimmer or stereo verification. No obvious whole-tree disappearance in those samples.
Initial AO: paired 600-frame editor GPU deltas -0.01135 / +0.00495ms, 824 median draws;
no meaningful measured added cost. The corrected texture uses the same shader graph.
The close canopy was around 21ms in this editor view; headset 90Hz remains unverified.

Initial save PID 9176: map 929133be9104c1a1bd6b17e4ed90892e07653563241aea34d21e1a76f1e55151.
BuiltData 148e438f... unchanged. `JourneyBeforeLeafShade.umap.rollback` preserves WaterBake01.
Revision 02 retains the corrected AO texture and T_LagoonReflection03. Its saved-manifest
is authoritative. Fifteen new packages include five UNASSIGNED backface trials, the intermediate
T_LagoonReflection02 and one UNASSIGNED capture target. first-pass/ retains original assets/receipts.
All 584 actors / 1,162 plants and protected light, beach and root fields retained. No C++/Blueprint,
collision, flight, controls or navigation changes. Fresh reopen and packaged receipts are
authoritative for delivery; do not infer them from this source description.

Next art work should address beach/jetty contact detail and the visibly faceted barrel ends,
then the remaining water/arch transition. Preserve the accepted cliffs. NI-AAA still needs
the ordinary flown/taxied journey, headset performance and user visual iteration.
