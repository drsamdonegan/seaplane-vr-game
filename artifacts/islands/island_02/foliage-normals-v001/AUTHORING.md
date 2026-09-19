# Foliage crown normal revision — Normals01

Continue the active NI-AAA goal from GAME-STATE. This is a working art improvement,
not final visual, played-arrival, headset or90Hz acceptance. It builds on ReefClusters01
and preserves the user-approved cliffs, compact island, natural arch and barrel jetty.

Ten copied CanopyVolume materials blend original leaf normals with an ellipsoid normal
field centred66percent up each mesh's bounds. Ellipsoid radii are50/50/34percent of bounds;
blend strength60percent. Evaluate the radial normal at vertices and interpolate. The inverse
transpose of each instance transform handles nonuniform scaling. The original tangent-space
normal is transformed to world and multiplied by TwoSidedSign before mixing; the radial
field is not flipped. Unreal5.8 MaterialTemplate confirms a world-space normal output does
not receive the tangent-space branch's automatic TwoSidedSign. No backface-only remedy is
claimed; five earlier backface-only trials remain rejected.

Only seven new nodes, tangent_space_normal=False and the normal output change in each copy.
All original graph nodes, non-normal outputs, masks, texture samples, roughness, subsurface
colour and crown pigment field remain exact. Prepared graph signatures and hidden coordinate
properties are checked again on fresh reopen. Geometry, LODs, roots and1,162placements are
unchanged. Full593actor observer comparison allows only39leaf material slots and1sea binding.
The dependent1024px offline cube is Reflection10; the copied water graph changes only that
cube pointer, with instance parameters exact. Temporary SceneCaptureCube is removed.

Serial official Unreal MCP modes use ART_ROCK_PATCH_FOLIAGE_NORMALS1_ prefix through the
existing NewIslandTools. INSPECT captures ReefClusters01; PREPARE_FIRST tests M_Leaves06;
PREPARE_REMAINING adds at most3materials per call. SELECT_NORMALS/SELECT_ORIGINAL only change
leaf slots. VIEW_LEAF/CANOPY/AERIAL/BOWL take actual native pictures. MOTION_START/STATUS/
CANCEL and PERF_ABAB/PERF_STATUS have bounded callbacks with restoration checks. Never issue
other native calls during an active callback except its status/cancel, or native viewport
capture by capture-motion.py. PREPARE/CAPTURE/SAVE_REFLECTION rebuild the dependent cube;
SCOPE_PROOF, SAVE, CLOSE, then fresh LOAD_SAVED/CLOSE establish persistence. This is a
one-shot retained revision; existing run paths/assets are protected, not silently recreated.

First preparation attempt used the nonexistent Transform pin 'Input'. Inspection found an
unnamed pin; its unassigned5-node partial was recovered in place, with original nodes exact,
then saved after compile. prepare-attempt01.py preserves that failure. Ten final materials
compile without errors. Unrelated preexisting CustomDepthWorldUnits debug visualization
shader warning is not a foliage compile failure. Authoring PID23712 / fresh19748 verified. Additional fresh24936 directly verified
alpha-mask/AO/subsurface output connections omitted by the common graph observer; assets
and map hashes remained exact. All three editors closed.

Source remains DriftwoodCove_ReefClusters01.blend (5a7d46a7...), tree source CrownLOD01
(70cb1024...), BuiltData148e438f... exact. No Blender asset, C++, Blueprint or gameplay changes.
Map SHA4c5f6026685922ef4c3b761a0cbe7ff952650af598483ee4b729a093bdb8bca9.
Prior map23f95e35... preserved in JourneyBeforeFoliageNormals.umap.rollback.

Matched stills show more coherent crown relief from aerial and close canopy views, subtler
from the lagoon. Two native camera sequences each contain43frames; only samples3/21/40 from
each inspected. The same fixed camera600frame ABAB GPU medians are21.55365,22.21110,21.85560,
22.27855ms (before/new/before/new),825draws. Mean cost+0.5402ms/+2.49percent. Retained for art
improvement with optimization OPEN. This editor view does not meet a90Hz budget and is not
a headset measurement. Fine twig edges and leaf card noise persist; do not claim otherwise.

Delivery helpers prepare a four-view1600x900 packaged camera review,600frames/view, full
source/cook/archive re-verification, startup validation, protected hashes and two local
launcher selections. Read current saved-manifest.json, package-reverified.json and linked
audit for measured results. Preserve prior ReefClusters build. Evidence zip records viewed
versus merely captured images. No external media/assets/licenses introduced.

Next substantial issues: fine twig/LOD continuity; shore shelf transition/bright submerged
stone tops; known arch water band with cause unproven. Inspect source geometry and projected
size before altering copied tree prototypes. Avoid repeating small pigment or rejected water
controls. Preserve existing route clearance and1,162plant positions while iterating.
