# AAA131 exterior ocean waves

SeaGroups02 retained and saved in the production editor map. SeaBands01 rejected
because the first aerial comparison showed overly regular crossing ridges.

The selected revision changes only final water normals. Five noise-warped wave groups
with wavelengths3.5/6.5/12.5/24/45m are filtered independently by their screen footprint.
The original150..600cm footprint fade still filters pre-existing fine detail. An
elliptical mask excludes the lagoon and an1800..3000m radial fade excludes the home
island. These are shading normals, not new physical wave displacement. Both depth
atlas bindings, palette, foam, caustics, all world geometry and controls stay exact.

Nine screenshots were opened: original/selected aerial, offshore approach, lagoon
waterline and home, plus rejected first-variant aerial. Selected exterior waves remove
the broad featureless ocean field and break up the arch reflection. Lagoon/home retain
their existing character. Temporal phases differ; these are not pixel-exact pairs.

Actual native sequences:40aerial frames over13.16s and46approach frames over13.25s.
First/middle/final images were opened for each. The pattern evolves and sampled images
retain readable reflections; this is not full-rate temporal, stereo or gameplay proof.
GIFs encode only recorded frames. Capture client printed HTTP202 at session cleanup;
both processes exited0 with motion/restoration receipts before that cleanup message.

ABAB fixed approach camera,600frames per phase: GPU mean of phase medians
12.786675→12.95085ms(+1.28395%). Native pixel instructions4409→5068,190vertex,
16samplers unchanged. No concurrent capture during measurement. This is mono editor
cost on this host; absolute timing already exceeds a90Hz frame budget and is not
headset/performance acceptance.

Only GEN_Sea's material assignment changed in625actor world. Explicit save/reload and
fresh editor17288 verified current graph and two selected material package hashes.
Editor18048 and17288 closed. Rollback JourneyBeforeOceanWaves.umap.rollback pins prior
AAA129 map5b02bed4. New mapf10f03fd. Current assets are M_SeaGroups02/MI_SeaGroups02
under OceanWave_V1Trial. Four trial assets are retained, but only the selected pair
is production. Production manifest records exact hashes.

Packaged aerial/approach/lagoon/home captures inspected; startup and24part rival pass.
600frames per camera verified at1600x900D3D11/SM5. GPU median/p95(ms): aerial
14.32575/15.9119,approach9.6727/9.7546,lagoon10.2001/10.2963,home12.64025/12.9372.
NI-AAA-PERF-AERIAL131 records aerial cost; no stereo acceptance inferred.
Full source/cook/archive verification and preservation passed. Both launchers now select
new-island-ocean-waves-2; the previous beach-remesh-2 archive remains intact. Full NI-AAA remains active:
green shallow tint, near-berth grade, final played arrival/berthing and headset/final
visual acceptance remain open. Do not resume rejected palette or regular-wave studies.
