# Limestone boundary shading correction

The large triangular shading seam across the left entrance terminal is removed in actual Unreal. Source 27 preserves source 26 geometry and UVs, restoring original custom normals in a 3.5 m boundary band. The reshaped terminal and accepted inner face remain intact.

Three matched native pairs cover the terminal front, water-level side and inner entrance. Five samples from the 24-frame, 80.6 m camera pass were visually reviewed. The correction remains coherent in those samples; this is sparse editor evidence, not played or stereo traversal. Isolated clay initially looked worse at small edges; including the adjoining entrance mesh showed the seam improvement, which actual Unreal confirmed. Do not judge an open isolated surface as the complete native join.

Source/export/native checks cover all 555,097 triangles, 278,212 vertices and two UV channels. Positions and topology are exactly unchanged from source 26. Native position error 0 cm, UV error2.3842e-7, packed normal error0.003938. Both collision roles pass 856 rays (476 hits/380 misses) and four route sweeps.

Three balanced mono GPU comparisons: beach 12.478Ã¢â‚¬â€œ12.527 ms, changes -0.061/+0.045/+0.119ms; terminal 24.141Ã¢â‚¬â€œ24.350 ms, changes -0.012/-0.039/-0.120ms. The close view remains expensive and needs material optimization. No headset timing is claimed; the user reports physical testing complete.

Saved native mesh: `/Game/SeaplaneVR/Environment/ContinuousCliff_V22/SM_CliffMass_Cave_L`, render actor 358, traversal/aircraft colliders 150/184. Material V9, compact 0.7 XY placement, controls and other scene bindings preserved. Map SHA 903f5456da797d61f83308b4aa04d0fecb0fc29f1815ba37ce1ec61a9b0a1320; 519 actors / 1,560 packages.

The environment goal remains unfinished: upper ledges, opposite terminal, repeating material motifs, lighting, water, pier and canopy still need review/refinement. This checkpoint is not AAA completion. Package and fresh-session evidence are recorded separately when complete.

Fresh Unreal PID 20752 verifies clean saved bindings and collision; source and render buffer hashes exactly match the initial import. Both fresh terminal images were inspected and preserve the seam correction. Zero unbuilt light or primitive interactions.

Playable package `build-cliff-join27-1` was built from `92af7cb1`: BuildCookRun 172.50 s, exit 0. Strict current-source/cooked/staged/archive verification passed: 51 archive files, 2,345,331,721 bytes; 1,568 cooked package headers / 3,374 cooked records. Package receipt SHA bef9d2a70094662a137c0ad87ae1dd7cab959d4ca0615bde830cc11b63af4976. Diagnostic packaged startup PID 15156 exits 0; image inspected, one possessed explorer, one aircraft, seven switches and three handles reported. Debug-camera view is visual/startup evidence only, not ordinary HUD, played controls or headset proof. Both main and playtest launchers now select this archive and pass DryRun.

Four older generated archives total 9,072,580,452 bytes and match their manifests, but automated policy rejected both bulk cleanup and one explicit literal-directory removal. None were removed. The immediately prior entrance23 archive and new join27 archive are retained as well; available space is about 6.3 GiB. Cleanup receipt is verification-only.
