# Coastal grove distance policy — 8 September 2026

**The saved64-tree grove now uses its cheaper geometry sooner. Its measured80m GPU contribution falls from6.32–6.37ms to1.49–1.58ms, while reviewed close and distant views retain the improved tree detail.** This is the second native visual cycle of the existing broadleaf campaign; source1/3 and native2/3 are used. The environment is still below AAA, and full-forest/stereo acceptance remains open.

Only the grove HISM's `InstanceLODDistanceScale` changes, from1 to0.2. All tree meshes, material graphs, textures, screen sizes, roots, rotations, collision and saved pine settings are unchanged. No new asset or Blueprint/C++ implementation was created. The world remains336 actors and1265 Content packages; all1264 non-map packages and six unrelated tracked edits are byte-identical. The saved map SHA is `fceb7845b4f60204334854f1fa3263f6574b6e10c29bcbcea95b7581a7b4f666`.

The current source bundles and original geometry/UV/normal verification remain in the [first grove audit](../2026-09-08-broadleaf-forest/README.md). They were not regenerated or re-tested unchanged. This pass uses serial Unreal MCP because it changes native component LOD policy, with no Blender asset change required.

## Evidence and outcome

Installed5.8.2 engine code and native bounds/scales predict old LOD transition distances of57.3/125.4/308.6m in the held2038x788/FOV90 desktop viewport. A reversible forced-last-LOD preview remains usable at80m and has less pale fine-detail noise. ForcedLOD returns to0 before the candidate. Scale0.2 predicts transitions near11.5/25.1/61.7m; this calculation does not measure render-thread per-instance LOD selection. See the [decision and observer scope](DECISIONS.md).

Eight held views were reviewed. Close trunks and individual leaves remain detailed, while overhead and80m views retain coherent crowns with less fine noise.52 native moving samples cover30.46–180m; twelve spaced and transition-adjacent frames were inspected. The first30m frame is partly occluded by an original coarse tree, so it does not prove an unobstructed near approach. Reviewed later frames retain the grove silhouette. Continuous-video and stereo transition smoothness remain unverified.

![Fresh close grove](fresh-ground.png)

![Fresh80m view](fresh-distance.png)

One finite cost run retains six completed240-frame native CSVs, E,D,D,E,E,D visibility order, four-second warmups and230 retained frames per capture. The three visible-minus-hidden GPU medians are1.4945/1.58415/1.5186ms. Whole-scene enabled medians are15.7486/15.8510/15.7911ms. Shadow contribution is0.553–0.561ms, prepass0.309–0.313ms and basepass0.859–1.131ms. This is roughly75% lower incremental cost than the previous policy measured in a separate editor process with the same view/protocol. These RTX3070/D3D11/SM5 monoscopic WindowsEditor values at screen percentage100 do not establish a PSVR2/native90 or full-forest budget.

Both diagnostics restore camera, Game View, CVars, throttling and all observed scene fields. Cost visibility also restores; explicit native checks preserve every HISM's forcedLOD and distance scale except the one authorized policy change. The shared observer omits these fields, so they are separately read for all HISMs before, after and in the fresh process. Full native-world comparison alone is insufficient proof of this property's persistence.

Unreal38416 explicitly saves the improved policy and closes normally at11:33:46 Sydney. Fresh46224 reads the persisted0.200000003 float, unchanged candidate facts, every other HISM policy, all336 observed actors and all1265 package bytes with no dirty packages. Two fresh views confirm appearance. Original Game View is restored, and46224 closes normally at11:41:46 Sydney. No authoring process remains owned by this pass.

## Next work

The existing last LOD still has29,328triangles. Preserve the near source geometry and this improved distance policy; use Blender MCP to author a substantially cheaper far-canopy representation before wider forest replacement. A source-baked canopy representation should retain silhouette, depth cues and overhead coverage with far fewer triangles, then be checked at flight distances in native held/moving views. Keep source1/3/native2/3 and all earlier parked caps; the third native cycle must be evaluated for both visual quality and cost. Do not repeat the completed policy/source/import/fresh checks unchanged. Broader cliffs, ground integration, water/aircraft finish, current combined packaging and the full PSVR2 journey remain outstanding.

`evidence.zip` retains229 payloads/214,420,937bytes, including native controls,52 motion images and timing metadata, held/fresh views, six CSVs, analysis, explicit policy observations, process logs, helper snapshots and engine-source hashes. ZIP SHA: `5044440f65c4a928f9610c24cdddeda87479693c1445c67cad5e3a18739be0f4`. `index.json` pins every payload and protected edit.
