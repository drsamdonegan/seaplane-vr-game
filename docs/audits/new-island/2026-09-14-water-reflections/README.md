# Compact lagoon water reflections — 2026-09-14

NI-AAA remains active. Water_V1 is a saved visual improvement, not final AAA, gameplay or VR approval.

The smaller 260.37 × 253.98 m island, enclosed lagoon, roofed natural rock entrance,
aircraft and barrel jetty are retained. V11 terrain and canopy-v006 sources are unchanged.
The relevant target is the sheltered blue/turquoise water in the later photo 6, together
with the original lagoon views. The prior low camera saw a broad pale sky reflection.

## Change and visual review

Read-only inspection found one enormous shared sea plane, a translucent forward-lit
water material with HQ reflection blending disabled, and no local reflection captures.
The existing stable depth atlas covers the home island only; the new island uses its
fallback view-ray depth. The depth branch was inspected but not altered in this revision.

Water_V1 duplicates the original LagoonRippleBalance_V1 parent and instance. The only
material setting changed is `use_hq_forward_reflections=True`. All inspected graph nodes,
custom shader code, scalar/vector/texture parameters and other inspected material settings
match. The source and destination package bytes are pinned. The graph probe does not
expose every private graph detail; it does not claim complete private semantic inspection.
Material compilation returned zero errors; reported cost is 12 samplers/2811 pixel instructions.

One static SphereReflectionCapture sits at island-local [0,161.16,6] m with a 150 m radius
and brightness 1. It uses the captured scene, no supplied cubemap or runtime recapture.
The existing shared sea slot points to the versioned water instance. Waves, WPO, physical
water height, opacity/colour graph, terrain, lighting actors and gameplay are unchanged.

Actual inner-wall, jetty, overhead, entrance and arch-passage views were inspected. The
lagoon loses much of its pale sky wash and reads as deeper sheltered blue, with teal near
the shore. Overhead depth variation remains visible. The home-pier camera was captured
before, during preview, after building and after reopening; water appearance stays
consistent. Texture streaming and animated waves differ between frames, so image-byte
identity is neither expected nor claimed. Reopened inner-wall pixels retain the improvement.

Remaining defects: overly dark/uniform areas, a conspicuous colour/reflection transition
seen through the arch, stepped dark patches, limited bright turquoise shallows and smooth
shore joins. The arch still has regular soft relief, and the foliage and jetty need detail.
Do not call these stills a moving taxi or final appearance pass.

## Save, preservation and performance

The inspected Unreal Build menu's **Build Reflection Captures** operation created the
level registry; no full lighting build was run. The registry was saved explicitly before
the combined scene SAVE. Its private level pointer/capture GUID are protected from Python;
the normal asset interface, byte hashes and reopened rendered view provide persistence
evidence. Failed read-only API attempts remain in the raw archive.

The original 529 home records remain checked, with a strict declared exception for the
single shared-sea material slot identity. That substitution is validated against the
versioned water graph/settings/parameters and capture before comparison. All other
properties and all 1697 protected non-map package hashes remain exact. This is not a
broad home-preservation exemption. Exactly 41 island-owned actors are declared:
18 terrain, 1 jetty, 21 canopy groups and 1 reflection capture.

Combined CANOPY_SAVE passed in editor 15376. Fresh editor 22064 passed CANOPY_AUDIT with
the exact saved map and reflection registry, all 69 terrain overrides, 822 supported plants,
105 cliff/arch contacts, 19 depths, 7 clear route/turning sweeps and 16 jetty contacts.
Both editors closed cleanly and host exits were verified. No GPU owner or pending MCP remains.

Six native CSV runs compare the HQ reflection shader with the original shader at the
same inner-wall camera, keeping the capture present in both cases. Each records 240
frames; analysis excludes five at either end. Three paired median GPU differences are
+0.00695, +0.07190 and −0.00695 ms. Candidate whole-view GPU medians are
8.08445, 8.09325 and 8.06345 ms. The runner restored materials, camera, settings, clean
state, full observed world and saved package bytes. These are RTX3070/D3D11/SM5 mono
editor measurements of the shader substitution, not the entire capture-system delta or
stereo/native-90 approval. Raw CSVs and their metadata are retained.

The existing engine `CustomDepthWorldUnits` SM5 debug-view shader X8000 compile error
recurred during the reflection build. The water material itself compiled without errors.
No C++ or Blueprint changed; the Python helpers compiled. No current package or played
flight/taxi/VR test is claimed by this checkpoint.

## Revisions and continuation

- Map SHA256: `abf82f2e0b30e576b1c8d069224f84a214dcc1cb29d9553d4073c565cf0657e3`.
- Reflection registry: 1,574,191 bytes; SHA256 `cfecb31c88152fe68bf6eb2ef3d040624c33bbd7704b54b5a3ff298ea5f3ce2b`.
- Recipe: `scripts/game/new_island_water.json`; source and candidate material hashes are pinned there.
- Rollback: pre-water map `6c139c93ab8c1c66664a93f919510d5e68d27eb8db8ffa5f423ee930cf00f574`,
  retained in `aaa04-water-v1-preview-1/L_IslandJourney_V1-before.umap` and the evidence ZIP.
- Raw receipts, source snapshots, images, CSVs and logs: `raw.zip`; integrity: `payloads.json`.

Next diagnose the visible arch-to-lagoon water transition with moving camera evidence,
then add an island-specific depth response if the fallback depth proves responsible.
Preserve the original home atlas branch and physical water, use another versioned material,
and compare both islands. Continue finer vegetation, beach/camp/jetty detail, integrated
light, motion/performance, current playable package and user review. NI-AAA is incomplete.
