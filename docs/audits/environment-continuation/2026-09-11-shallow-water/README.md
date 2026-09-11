# Clear shallow water and submerged detail — 2026-09-11

Saved partial environment improvement, not AAA completion. Refined ShallowWater_V3 is bound to GEN_Sea; ShallowBenthos_V1 adds seven instanced groups with 14 rocks, 58 seagrass clumps and 14 small coral groups. The connected54/material13 cliffs and all aircraft/control code remain unchanged.

The water uses vertical depth for clear/teal/blue zoning and underwater path length for absorption. A long-path colour response removes the rejected first preview's distant cyan band. Gentler normals, roughness0.13, modest native pixel-normal refraction and fine filtered shoreline foam reduce dense sparkle and add shallow contact detail. Physical WPO/MPC and the flat water provider are preserved. The first broad foam blobs were rejected before refining the noise scale, density and distance filtering.

Five original plant/coral meshes were authored and saved through Blender MCP. Native triangle counts and centimetre bounds were checked with Blender-to-Unreal Y handedness. Native vertex-colour readback identified sRGB-encoded FBX colours; explicit decoding corrects their initially pale appearance. Rock sources are the previously licensed and integrated shore assets, copied with separate instanced materials. All86 actual instance origins/scales match the surveyed native seabed positions. Highest geometry remains at least30cm below water; all new components are movable and have no collision. The original521 actors are preserved apart from the one water material binding.

Fresh editor2248 verifies528 actors and1599 packages. Map SHA256: `a282e0c81b29531e8a3f5abd2cd0f708f3d09a377f3122457de662304c954a1a`. Five fresh player/context views were inspected. The fresh log reports zero unbuilt light/primitive interactions. Water's full-world comparison includes all seven saved benthos actors and their instances; the earlier benthos-only profile retains its historical water2 baseline.

Three balanced mono RTX3070/D3D11/SM5 pairs per view measured water3 versus water2: beach −0.009…+0.116ms, close shoreline −2.662…−0.848ms. Decoration visible/hidden comparisons were mixed: beach −0.026…+0.229ms, close −0.263…+0.846ms. These are session-specific editor measurements, not headset performance acceptance. Four of56 sparse approach frames were inspected for both water2 and water3. No continuous-video, played-journey or stereo claim is made. The user's physical PSVR2 testing remains user-reported complete.

Remaining visible work includes the angular left seabed shelf, limited submerged coverage, bright rock response, broader cliff shelves/repetition and overall reference fidelity. This checkpoint is a basis for continued refinement. No water package was built at this source checkpoint; launcher replacement follows a verified combined build.

`evidence.zip` contains464 verified records,281944715 bytes, SHA256 `d716584b7f3d8df1ff05dab6a7ae8fdb45ae56f1bd96b53bc79c686ed8e400ab`. It includes failures, native receipts, compared views, source recipes, timing CSVs and the eight inspected motion PNGs. The full sparse motion sets remain locally under gates. `index.json` records all payload hashes and the17 native assets versioned separately. Source Blender/FBX assets are also versioned separately. Rejected water1 and intermediate water2 remain unbound; the selected3 assets are explicit saves.

![Before shoreline](before-shore.png)
![Saved shoreline](after-shore.png)
