# Limestone boundary shading correction

The large triangular shading seam across the left entrance terminal is removed in actual Unreal. Source 27 preserves source 26 geometry and UVs, restoring original custom normals in a 3.5 m boundary band. The reshaped terminal and accepted inner face remain intact.

Three matched native pairs cover the terminal front, water-level side and inner entrance. Five samples from the 24-frame, 80.6 m camera pass were visually reviewed. The correction remains coherent in those samples; this is sparse editor evidence, not played or stereo traversal. Isolated clay initially looked worse at small edges; including the adjoining entrance mesh showed the seam improvement, which actual Unreal confirmed. Do not judge an open isolated surface as the complete native join.

Source/export/native checks cover all 555,097 triangles, 278,212 vertices and two UV channels. Positions and topology are exactly unchanged from source 26. Native position error 0 cm, UV error2.3842e-7, packed normal error0.003938. Both collision roles pass 856 rays (476 hits/380 misses) and four route sweeps.

Three balanced mono GPU comparisons: beach 12.478â€“12.527 ms, changes -0.061/+0.045/+0.119ms; terminal 24.141â€“24.350 ms, changes -0.012/-0.039/-0.120ms. The close view remains expensive and needs material optimization. No headset timing is claimed; the user reports physical testing complete.

Saved native mesh: `/Game/SeaplaneVR/Environment/ContinuousCliff_V22/SM_CliffMass_Cave_L`, render actor 358, traversal/aircraft colliders 150/184. Material V9, compact 0.7 XY placement, controls and other scene bindings preserved. Map SHA 903f5456da797d61f83308b4aa04d0fecb0fc29f1815ba37ce1ec61a9b0a1320; 519 actors / 1,560 packages.

The environment goal remains unfinished: upper ledges, opposite terminal, repeating material motifs, lighting, water, pier and canopy still need review/refinement. This checkpoint is not AAA completion. Package and fresh-session evidence are recorded separately when complete.

Fresh Unreal PID 20752 verifies clean saved bindings and collision; source and render buffer hashes exactly match the initial import. Both fresh terminal images were inspected and preserve the seam correction. Zero unbuilt light or primitive interactions.
