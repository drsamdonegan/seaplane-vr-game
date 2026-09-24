# Sheltered lagoon water delivery

AAA97 integrates the freshly reviewed AAA96 LagoonSunlight01 without changing its
three assets. Read ../lagoon-sunlight-v001/AUTHORING.md for the native16384ray data
source, fixed-sun limitations, exact graph change, A/B imagery and ABAB timing.

Only GEN_Sea slot0 changes from LagoonSurface02 to LagoonSunlight01. All625actors
and component fields compare exactly except that declared material binding. The
accepted cliff caustics,1757plants,15coastal rocks,18.5m jetty and home world remain.
Production mapf123ba8a4c40451de18fc9da16b28889aeb9dd8fd42290ea32b6ad56d31ad839,
BuiltData148e438ff455bf0e38e27abe7cba44cdf4364ba0e2d22675b210fd6b03b11589.
JourneyBeforeSunlight.umap.rollback retains prior map77a4e8cf.

The native helper inspects the exact full world and saved material before changes,
checks the native sun direction against the baked field, and finishes water/cliff
shader compilation. Guarded PROMOTE_IN_PLACE calls save_current_level, reloads,
compares the whole world and writes the production manifest. It never uses SaveAs.
Editor11540 promoted. Fresh14796 compared the saved world and all three material/
texture package hashes, finished shaders, then captured the actual shore image.
The image reproduces the prior shaded-water result. Both editors closed cleanly.
The first close label said RESTORED_CLOSED although the saved state was retained;
the helper now distinguishes SAVED_CLOSED. The world/map receipts are authoritative.

Reproduction: unique aaa97-sunlight-delivery-N owner via launch-owned.ps1, serial
NewIslandTools.operate ART_ROCK_PATCH_SUNLIGHT_DELIVERY1_OPEN_PRODUCTION,
VERIFY_ASSETS, VIEW_SHORE and CLOSE. No setup/material authoring needs repetition.
Do not rerun PROMOTE_IN_PLACE or any one-shot package preparation after receipts exist.

Package helpers derive from the previously verified AAA95 delivery pipeline. They
retain full source/cook/archive integrity checks, native startup,625actor material
dependencies, water/cliff/leaf graph textures, combat dependencies and scene counts.
Static shore/waterline/aerial/home views each include600pose-verified CSV frames.
The180pose moving waterline path derives from AAA96's corrected in-basin native
camera samples, with1200CSV frames and19screenshots. It is a debug-camera review,
not a flown or physical-headset test. Keep diagnostic hitches and limits visible.

The selector changes both launchers only after current build, visual, startup,
preservation and archive/source checks pass. Prior reflected-caustics-1 stays intact.
No C++/Blueprint changes; no new gameplay automation or physical90Hz claim.

Remaining full-goal work: coherent reference-led beach/shallows/canopy/light finish,
NI-V56-BED-01 entrance contrast, played arrival/taxi/escape, streaming/stereo timing
and final user visual acceptance. A packaged material improvement does not complete
NI-AAA. Do not repeat rejected slope/substrate/tint trials without new evidence.
