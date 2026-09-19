# BeachFoot02 — feathered beach contact

Continuation of NI-AAA from 1a7d66aa. Preserve the accepted cliffs and island layout.
This revision addresses BEACH-FOOT-01, the stretched and jagged beach/cliff join.

The parent BeachFoot01 changed only 1,356 connected steep dry-sand faces to rock,
fixing the projection stretch. Native views exposed a remaining triangular boundary.
BeachFoot02 places those faces plus 1,342 adjacent sand faces in one new material
section. A surface-distance mask fades from rock to sand over 1.25 m. The source
has no previous color attributes: new POINT-domain BeachContactMask preserves
implicit white green/blue/alpha and writes red only at contact vertices.

Source.py is operated through official Blender MCP. Saved/reopened source SHA
f36117a100c74fbffff72f744cafa1fa42ffb70fd7434d53a127b670629d6932.
All 7,909 other objects, all terrain positions, topology, corner normals and UVs
are exact. Existing tree/jetty source authorities remain separate. LINEAR FBX
colors preserve the numeric blend mask; the native import agrees within 1/255
packing across all 4,891,176 render vertices, with G/B/A exact.

Serial native route ART_ROCK_PATCH_BEACH_FOOT2_. The parent folder retains first
revision diagnosis and evidence. SM_Island02_BeachFoot02 has five material slots;
the first four retain existing bindings, the fifth uses MI_BeachContactBlend01.
Full corner comparison proves native positions/normals/UVs exact to the prior
mesh after section reassignment. 37 paired physical traces preserve contact,
beach, berth and route observations. These are static checks, not flown arrival.

The contact material copies 169 limestone nodes and 156 sand nodes, reconnects
their original links, then blends BaseColor/Roughness/Specular and world normals.
The sand normal is transformed from tangent to world space; vertex alpha cavity
stays 1. Graph properties/links, explicit texture pointers and MI parameters are
verified. Copied texture samples use shared wrap samplers to fit SM5's limit;
this sampler/filter change is the explicit exception. Original materials are exact.
The new material compiles with 11 samplers, 2,862 pixel instructions. Four 600-frame
ABAB comparisons record +0.28215/+0.219 ms GPU and +0.3532/+0.3169 ms basepass,
316 to 320 draws. These desktop editor results are not stereo 90 Hz acceptance.

Five final-revision stills and three samples (3/20/39) from 41 sparse moving frames
were inspected. The contact no longer reads as a stretched strip or sharp triangle.
Fine beach grass remains thin/noisy and is the next beach art issue. The static
lagoon reflection is refreshed to cube05, 1024 px per face; no live capture remains.
Only the cube pointer changes in the copied water material; physics/waves are exact.

Resolved preparation issues are retained: unnamed Transform pin, UE5.8 expression
array deletion while iterating (fixed by deleting a snapshot), SM5 sampler limit
(shared copied samplers), and expected override slot2 null (recovered without scene
mutation). None changes the accepted originals. Initial color API lookup used
GeometryScript_ListUtils; the engine's class is GeometryScript_List.

Save/fresh-editor and delivery receipts own current hashes/status. Do not infer
final package, played arrival, headset or overall NI-AAA acceptance from this file.

Delivery verified: `D:\SeaplaneVR-Builds\new-island-beach-foot-1\archive\Windows`. Mapc40b6543082a08ae17f71c6068aa1c98bbd50ae03ea0d1c8e619792c0739ae14; packagefaa26c44153a89d85b64093b7a84764c8067e1d8bfa32c7bfd7149ccc2aae66a. Both launchers select this archive. Packaged GPU medians: contact_close 3.7816ms, pebble_close 3.6147ms, beach_to_water 10.7198ms. No final goal acceptance.
