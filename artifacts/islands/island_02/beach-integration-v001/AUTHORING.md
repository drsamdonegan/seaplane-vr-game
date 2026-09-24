# Integrated beach and canopy â€” AAA73

Start from the saved AAA72 coastal working scene, not an old master or blockout.
Official serial Unreal MCP prefix `ART_ROCK_PATCH_BEACH_INTEGRATION1_`.
`OPEN` verifies both the current production world and all 595 actors in the working
map. `INSPECT` records the current beach, grass, camp, jetty and terrain components.
Review actual walking-height, waterline and wider compositions before choosing an edit.
Every screenshot must finish and be viewed before moving the camera.

The 18.5 m jetty with 82 uneven split boards fulfills NI-D10 and must not be halved again.
Accepted cliffs, the home island and current AAA66 playable selectors are protected.
CoastColumn03 remains provisional; do not treat it as final optical acceptance.
Production map and the AAA72 working map are not overwritten by this review.

Status: saved/fresh-verified working map; production/playable remains AAA66.

**AAA73 — beach limestone detail saved in the integrated working scene.**
Previous 8802bfad was PROGRESS. Fresh walking/waterline/canopy views reviewed against
the compact references. Added 12 retained scanned rocks in three sparse cliff-foot groups;
original brown scan materials rejected, existing LagoonShore01 used on the new rocks.
All 595 prior actors remain exact. No cliff/terrain, tree, grass, camp, jetty, water,
lighting, C++, Blueprint or original mesh/material asset changes. Jetty remains 18.5m
with 82 uneven split boards; do not halve it again.
Working map: /Game/SeaplaneVR/Islands/Island02/BeachIntegration_V1Trial/L_Island02BeachIntegration01
SHA 2cf287eef3c81eb7d9f552e9435892d5bec3adfc292c25b97f7964ef095fa002;607actors.
12 native collision controls pass. 1,587 open-edge source samples and 81 closed-rock
support samples seated on native terrain; minimum12cm burial. Conservative bounds stay
outside the central jetty strip, berth water and tent. This is not a played route proof.
11 stills viewed;34 moving editor frames retained,005/017/031 viewed. No stereo claim.
Same-camera ABAB600frames hidden/visible: GPU medians8.159/8.168/8.177/8.120ms;
p959.691/8.794/9.471/8.745ms; draws448/458. No consistent GPU increase at this view.
Native14916 saved/reopened;fresh8956 verified all607 actors and the map hash;both closed.
Existing CustomDepthWorldUnits debug shader compilation failure retained in log audit;
no new shaders. Motion client cleanup202 followed successful restore; later MCP worked.
Production and AAA72 rollback maps, protected sources,31external files,19unrelated
tracked files and both launchers preserved. Playable remainsAAA66 new-island-canopy-1.
This is modest beach-detail progress, not final AAA/reference parity or a new package.
**Next:** continue from the607-actor working map. Prioritize the still-visible close
foliage silhouettes/edge treatment (NI-V56-CANOPY-01) in an integrated moving view;
inspect current TwigContinuity/MidHold01 sources before changing them. Avoid replacing
them from an old master. Then resolve the retained ColumnShelf03 coast clarity/skirt
tradeoff (NI-V56-BED-01), compare ClearShelf04 in this full scene, verify actual
arrival/taxi/escape and package the coherent result. Do not repeat full-water darkening
or blindly resculpt the already-probed lit shelf cap. Beach/camp/full NI-AAA remain open.
Read beach-integration-v001/AUTHORING.md and
[review/evidence](../audits/new-island/2026-09-21-beach-integration/README.md).
NI-AAA ACTIVE; PROGRESS; no blocker.


Reproduction: prepare.py is a one-shot baseline/dispatcher setup and must not be rerun. OPEN verifies AAA72; SURVEY records native terrain and mesh facts; APPLY_TALUS queries all supports before spawning the12 new actors; LIMESTONE changes their material slots only. CONTACT checks actual collision and support/bounds. SAVE_STUDY saves a new607-actor map. Fresh OPEN then VERIFY_STUDY loads it without changing source assets. CLOSE restores production and releases the owner. Use a successor version for further edits.

The rock geometry is reused from the protected ShoreRockLightmaps_V1 meshes and corresponding Blender sources. talus-config.json and talus-placement.json are the new authored layout; retained-source-dependencies.json pins the originals against the parent commit. No new geometry export or shader is required.
