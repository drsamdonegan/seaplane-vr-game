# Connected rim plates: native correctness passed, art held

The saved game remains Massing V28 / canopy-v019 with all 822 approved natural plants. The original bulky-tree replacement is complete. This study advanced source authoring and native verification, but its visual improvement was too small to retain. NI-AAA remains active.

## What was tried

The coplanar collar and bilinear resampling from the previous rim study were reused on sectors 07 and 08, rows 132–135, columns 18–126. Original aerial photo 4 and compact reference photo 6 were re-viewed. The target is fractured pale limestone connecting the wooded shoulder to the lagoon wall, without smooth heaps or isolated inset panels.

- V5 used unequal connected plates with finite joints. At 23 cuts the fracture faces showed triangle scallops; the pieces also looked too broad and smooth. Temporary source only.
- V6 retained that field at 95 cuts. Sampling improved, but the matched context views with 101 visible plants showed oversized quarry-like platforms. Temporary source only.
- V7 used smaller pieces, lower height contrast, bent contacts and measured grain. The local source context improved enough to save and qualify. The complete 840-object source was saved and reopened with identical geometry, UVs, sharp edges and evaluated normals. Its SHA256 is `26003f5e34bcdb2de23769400ea3f047354561355a1bf8e7b51c084b0eefe293`.
- V8 translated 38 plants onto the revised ground, at most 1.66643 m. All 822 passed support, spacing and protected-prism checks. All plant models, rotations and scales were preserved. The complete source SHA256 is `86184af547ce92fb60686a528c7e3a066572eb5bd39c9b5d1d1b5885bcb4cd7c`.

Both edited sectors contain 321,612 triangles: 245,100 more triangles in total. The other 16 terrain objects are exact. Outside coordinates, UVs, materials and smoothing flags are unchanged; maximum outside normal errors are 0.0001085401 / 0.0001271367, below the unchanged 0.0002 bound. All 9,269 shared-position comparisons are exact. The finite geometry check found no zero-area triangles or proper nonadjacent crossings; it is not a proof of all possible intersections. An independent source comparison found 838 of 840 object geometry signatures unchanged and only the declared 38 plant translations.

## Actual Unreal comparison

Unreal PID 19444 ran flat D3D11 SM5, without HMD. The accepted map was inspected before mutation. Two meshes and four importer-created materials were saved in the isolated `/Game/SeaplaneVR/Islands/Island02/Rim_V8` folder. The meshes use the accepted material bindings. Their native coordinates match the source exactly.

The unsaved preview changed only two mesh references and 38 plant translations. Deferred verification passed all 822 native ground controls, 40 source/native contacts, seven route sweeps, 16 jetty contacts, 529 home actors, 1,697 protected packages and 41 destination actors. Maximum source/native contact error was 0.001343 cm. Jetty checks here are static editor checks, not a new played buoyancy test.

Four matched native view pairs were inspected: whole island, inner wall, oblique rim and closer rim. The same camera, materials and lighting were used within each pair. There is a small local improvement in the fractures, but broad smooth shoulders and the unchanged collar still dominate the wider views. Even the closer view retains rounded pale surfaces rather than the references' connected ledges and broken masses. **V8 is held at visual review.** No motion or cost study was run and no performance benefit is claimed.

| View | Accepted baseline | V8 trial |
|---|---|---|
| Whole island | [Before](native-before-aerial.png) | [After](native-after-aerial.png) |
| Inner wall | [Before](native-before-inner.png) | [After](native-after-inner.png) |
| Oblique rim | [Before](native-before-detail.png) | [After](native-after-detail.png) |
| Closer rim | [Before](native-before-close.png) | [After](native-after-close.png) |

The exact saved world was restored through MCP, including all 822 accepted plant positions. Map SHA256 remains `46da8664a364b18ded624c821ab449f70a6bf6061ae6c53d601c2bbc0d77de30`. The six isolated trial assets remain saved and unbound; no active recipe or map selects them. The `RIM_` diagnostic dispatcher selects the held trial only when explicitly invoked.

## Ownership and continuation

Blender 944 closed after clean V8 source readback. Unreal 19444 then closed through the existing clean-close operation. The client lost its HTTP connection during `QUIT_EDITOR`; the native close receipt, normal `Exiting` log and fresh absence of owners/listeners on 8000 and 9876 confirm shutdown. There is no dirty preview or callback.

The editor logged an engine debug-visualization shader error for `CustomDepthWorldUnits`; the lit captures rendered successfully. Existing mesh CPU-access and collision-export warnings are preserved in the raw log. They were not treated as proof of a cooked or VR test. No C++ or Blueprint changed.

`manifest.json` pins the exact sources, imported trial assets, accepted baseline, comparison images and verified raw archive. The archive contains source/native requests, results, executed helper versions and ownership receipts. Storage uses bounded project junctions on D. Unrelated working changes are preserved.

Follow [next-art-plan.md](next-art-plan.md). Current package, final played arrival, final performance evidence and user AAA review remain outstanding.

Scoped commit `4b8b31587fe5cb66055b05f30ce45ac25d78070c` contains 71 files, including 28 verified LFS payloads. Committed objects match the checked staging; the three accepted source/map pins remain exact. See [checkpoint-verification.json](checkpoint-verification.json). The only normalized text files in that comparison are GAME-STATE and .gitattributes (CRLF to LF); all pinned source/native/helper bytes are exact.
