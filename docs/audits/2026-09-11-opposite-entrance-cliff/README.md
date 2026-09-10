# Opposite entrance limestone — source24/native20

The Cave_L front now has smaller eroded beds in place of broad regular terraces. Source24 preserves all heights, 994 boundary vertices and the original terminal buttress. This is an incremental improvement; the terminal still has implausible shelves, the material repeats and the shaded wall remains blue-grey. The overall AAA goal is unfinished.

The clean Blender source and native FBX contain 283,498 triangles, 142,247 vertices and two UV channels, with no nonmanifold or degenerate triangles. Source verification and complete native position, winding, normal and UV comparisons pass. All positions match exactly; UV error is at most 2.3842e-7, normal quantization error 0.003937. Source and render payload hashes are identical after reopening in Unreal PID19692.

The map is saved with 519 actors and 1,558 packages, SHA256 1d1885f92533a9e3d6bd9d635ff6281b08912ff0b7804c85534c0597172811a7. Existing collision roles150/184 use the same replacement mesh with their original profiles. All520 ray results agree (226hits/294misses), maximum impact error0.001657cm. Four isolated route boxes remain clear. Fresh editor reports no dirty packages and zero unbuilt light/primitive interactions.

Six matched baseline/candidate views, one additional low view, five samples from24 sparse approach captures and three fresh views were actually inspected. The prominent diagonal ledge remains connected in these views; these are mono editor views, not continuous video, played traversal or stereo evidence.

Paired mono RTX3070 D3D11/SM5 measurements retain all three pairs per view. Beach candidate medians12.21–12.33ms, addedcost0.386–0.505ms. Close medians11.74–11.85ms, deltas-0.994/+0.576/+0.669ms; the negative outlier prevents a precise close-cost claim. No headset timing is inferred. Physical PSVR2 testing remains user-reported complete.

The last playable package and both launchers remain on build-cliff-entrance23-1, which predates this left-face change. Update the package after the next shared material refinement. Current sole GPU owner is fresh Unreal19692, clean map, available for that work.

The verified evidence.zip contains196 indexed records,150 unique payloads and185,509,450bytes; SHA25635252173ad20e60bc93b741bdffed0b20a0122bd44ade66743adc2f7428ba062. Source/export are tracked separately. The export helper's inherited placement description says eastern-wall; the exact Cave_L names, transform and source/native hashes establish the actual scope.

Shared material V10 was subsequently tested on109 visible cliff components. Six actual paired views showed that smooth coordinate variation and broad weathering did not materially improve naturalism. It was rejected before cost testing, V9 bindings restored, and both unbound V10 assets reference-checked and removed through Unreal MCP after a hash-verified native backup. The rejected-material10 archive retains the shader recipe, actual views, rollback and operation receipts. Editor19692 closed cleanly. Next: reshape the wrapping terminal buttresses using their own seaward surface chart; do not repeat this weak texture trial.
