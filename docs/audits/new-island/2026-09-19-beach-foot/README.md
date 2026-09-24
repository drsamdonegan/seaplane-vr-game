# BeachFoot02 — natural sand-to-rock contact

The stretched sand strip and hard triangular boundary at the cliff foot now blend into
the beach. The accepted cliff shape, beach grading, trees, pebbles and jetty remain intact.
This is a working refinement; the wider NI-AAA environment goal remains active.

![Current packaged close beach contact](packaged-contact_close.png)

[Before at the same native contact camera](beach-foot-baseline-contact-1-contact_close.png),
[current native contact](beach-foot2-contact-2-contact_close.png),
[packaged beach](packaged-pebble_close.png), [lagoon](packaged-beach_to_water.png),
[sampled moving beach view](beach-candidate-motion.webp).

The change uses one isolated section of 2,698 triangles and a 1.25 m surface-distance mask.
All source terrain positions, topology, normals and UVs, plus 7,909 other objects, are exact.
Full native corner comparison and 37 paired static contact/shore/route traces pass.
The original sand and rock material graphs are retained; their copies blend at the contact.
Only copied TextureSample samplers change to shared wrap. Imported red mask agrees within
8-bit packing; the previous white green/blue/alpha channels stay exact.

The static lagoon reflection is refreshed to cube 05. No live capture or water-physics
change. The saved map was verified in a fresh editor. Both launchers select
`D:\SeaplaneVR-Builds\new-island-beach-foot-1\archive\Windows`. Complete source/cook/archive and normal startup checks pass.
Three diagnostic camera pairs and three 600-frame captures pass: contact_close 3.7816ms, pebble_close 3.6147ms, beach_to_water 10.7198ms.
These are 1600x900 mono RTX3070 results, not headset or flown-arrival acceptance.

Editor ABAB captures measured +.282/.219 ms GPU, +.353/.317 ms basepass and four added draws.
The 11-sampler contact shader has 2,862 pixel instructions, confined to the contact section;
its final VR cost still needs review. 41 sparse motion frames are retained at original timings;
samples 3/20/39 were inspected. This does not prove full-rate temporal behaviour.

[Preservation](preservation.json) verifies 349 prior protected files
exact, with only the map and two package selectors changing. Seven unrelated edits and
the previous playable archive are retained. Evidence includes 313 raw
entries and 19 inspected images. Read the source authoring notes and receipts for exact
hashes, graph scope and recovered preparation issues.

Next: fuller, less wiry beach grass. Remaining water/canopy integration, normal played
arrival, headset measurement and final user visual acceptance remain open.
