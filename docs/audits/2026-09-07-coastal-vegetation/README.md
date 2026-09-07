# Coastal vegetation checkpoint — 7 September 2026

Fifteen detailed coastal trees are saved in the production Unreal level: three on the
lagoon beach and twelve on supported cliff/plateau sites. This adds visible trunk and
canopy detail to the beach and pier views. **The environment remains below the user's
AAA reference target.** Broad terrain terraces, thin/repetitive canopy, bare sand,
shore dressing, the pier and aircraft presentation still need work. Island dimensions
remain flexible; the references guide style and rough shape.

![Saved beach view](final/beach.png)

Source: [Poly Haven Island Tree 01](https://polyhaven.com/a/island_tree_01),
[CC0](https://polyhaven.com/license). Rob Tuytel (scanning/processing) and Rico Cilliers
(cleanup/processing). Download URLs, MD5/SHA256 checks and original files are retained in
`artifacts/environment/polyhaven-source/island_tree_01`. No asset purchase was needed.

Blender MCP prepared 44,168 textured leaf cards from the source leaves and reduced the
wood separately. The 99th-percentile leaf fit deviation is 8.21 mm. Native LOD triangle
counts are **127,587 / 64,579 / 26,306 / 12,493**, with screen thresholds
1.0 / 0.32 / 0.14 / 0.05. The original inspected source had 519,809 triangles.
Ten textures and three compiled PBR materials provide bark, branches and masked,
two-sided foliage. All four LODs retain every material role; collision covers wood,
with leaf sections excluded. The scene keeps D3D11/SM5 with Nanite disabled. These are production Game View
captures using the existing renderer settings.

Three visual cycles were used:

1. Import/placement exposed a positional Rotator argument error and poor beach framing.
2. Named yaw arguments and ground-surveyed beach positions produced the visible grove.
3. Source inspection found that global simplification removed the LOD3 trunk. Blender
   restored the preceding LOD's trunk; the three closer FBX files remain byte-identical.
   The corrected LOD3 was imported through Unreal MCP. No fourth visual retuning cycle.

`coastal-tree-v1` retains the first candidate; `coastal-tree-v2` is the current source.
The original pine-detail pilot remains separately parked at 3/3. It was not retuned.

Native verification:

- A ray through a known Blender trunk surface hits the actual first tree. Added-only
  box sweeps through the dock approach and 35 m departure prism are clear. The first
  centreline control missed beside the offset trunk; it was replaced by the measured
  surface probe. This does not prove full gameplay, water depth or headset interaction.
- Fresh editor 14076 reads the same 15 tree poses, four LODs, material bindings,
  collision sections and union bounds. All 298 previous actor observations remain
  unchanged; current full observer count is 313 (306 editable actors). Comparison
  removes only the allocation address from the directional light's Color struct text;
  its RGBA values remain exact.
- 1,109 saved Content packages: fourteen additions and the production map changed;
  the other 1,094 packages match EF3 byte for byte. Six unrelated working edits remain
  untouched. The fresh editor leaves zero dirty packages.
- A navigation-only mesh exporter rejected this asset's destination. The retained
  audit therefore claims ordinary native LOD/material/bounds readback, not that
  exporter's full source/render-buffer verification. The initial LOD3 section-index
  error is corrected. Explicit LOD import naming warnings are retained in the logs.

Blender 8208/40224 and Unreal 43316/36892/14076 are closed. Unreal 36892 required owned
termination after ignoring normal close, following a verified clean save. The others
closed as recorded. No C++ changed, so unchanged gameplay builds/tests were not rerun.
Package, stereo performance, foliage motion/aliasing and PSVR2 acceptance remain open.

`raw.zip` retains 102 diagnostic files, including failed observations and all native
MCP receipts; `archive.json` records its hash and the final script hashes. The source
and native assets are stored separately in Git LFS. The final scripts describe current
behavior; earlier failed script revisions are not reconstructed by the receipt archive.

Next: soil and litter around roots, coastal scrub/grass clusters, believable shore
surface transitions and pier dressing, followed by broader canopy composition and
player-height lighting/water review. Keep the verified route clear and continue toward
the full Unreal/PSVR2 goal; this checkpoint does not close an AAA gate.
