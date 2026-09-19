# Underwater stone integration — working revision

The submerged limestone pieces now share the surrounding seabed's depth-dependent colour
attenuation and wet reflection strength. This removes the chalky pale tops that made the
stones look disconnected. It advances the active environment goal, without changing the
accepted cliffs, foliage, beach geometry, jetty or water system.

![Current packaged shoreline](packaged-reef_broad.png)

![Before](aaa32-before-reef-1-reef_close.png)

![After](aaa32-stonedepth-reef-1-reef_close.png)

The before/after images use the same 1280x900 editor camera and settings. The packaged
hero image above verifies delivery at 1600x900. Raw evidence retains both sets.

![Native camera sequence](shore-motion.webp)

The animation retains42 native frames and 13.192s timing losslessly.
Only samples 3/20/39 from each before/after sequence were inspected. This is sparse mono
camera evidence, not full-rate gameplay or a headset test.

One copied 18-node material changes two properties: albedo now starts from varied warm
limestone and receives the seabed's depth attenuation; wet specular is reduced by the same
factor as that seabed. Existing world position feeds the added depth input. Four reef HISM
material slots change across 593 actors and 599 stones. Every other observed scene field,
unpatched graph node, setting and output binding remains exact. Original material retained.
Author save 25336 / fresh editor 25060 verify persistence, graph signature and package hash.
No geometry, collision, source, C++, Blueprint, water/reflection or foliage edits this pass.

Packaged 600-frame GPU medians: reef_close 5.6356 ms, reef_broad 8.2176 ms, beach_detail 6.23 ms. These are 1600x900 D3D11/SM5 RTX3070 mono
stationary diagnostic cameras; no controlled editor timing comparison was run for this
small material change. They do not establish 90 Hz, stereo or played-arrival acceptance.

Both launchers select `D:/SeaplaneVR-Builds/new-island-shore-integration-1/archive/Windows`.
The FoliageNormals archive remains available. Full source/cook/archive, startup and launcher
dry runs pass. 130protected hashes and 7 unrelated edits exact.
Map SHA `4ef6a5f552699c44461997704b1f2cff1d43c14e11dc4649715c9043b7a8184e`. Package SHA `5ec875cff45ad016bd8fdcf8b5a4f7e6f6918b71d75c7977e2961b9ea378cb33`.

The thin shelf line, some angular stone outlines, fine foliage edges and the known arch
water band remain open. Hiding water and disabling refraction did not establish the shelf
line's cause; all diagnostic settings were restored before saving. Next inspect that line
against actual mesh triangles/material boundaries. Final integrated played/headset and
user visual review remain open.

[Evidence](evidence-manifest.json), [preservation](preservation.json),
[authoring](../../../../artifacts/islands/island_02/shore-integration-v001/AUTHORING.md).
