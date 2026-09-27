# Home lagoon limestone — H201

The wall behind the original island's jetty now has finer broken horizontal ledges,
adapted from the compact island's archived CC0 cliff-side scan. This is an incremental
art improvement under NI-D15; both islands' full AAA environment goal remains active.
No flight testing or aircraft input was performed.

The first displacement study was rejected after clay review: moving the old uneven
triangles created jagged relief. The retained candidate rebuilds the central face on
a regular chart, joins it to the exact original boundary, then refines only that
joining band. All 1,677 original outer boundary edges, 237,697 retained outside faces
and the reviewed new central faces stay exact. The final mesh has 456,045 triangles,
down from 496,961. Its 2D joining chart is regularized by up to 7.46 metres; this does
not move the original 3D perimeter. The source checks verify manifold edge incidence,
consistent winding, positive areas and unchanged outside faces. Some inherited very
thin triangles remain (minimum area 6.655e-10 square metres).

Production source: `HomeLagoonFaired.blend`, SHA256
`ddd02753bf499fe4410d4a097b6aab2c5a7e600e23c05bc7eaf4e1054bb6aaeb`.
`author.py`, `retopology.py`, `fair.py` and `export.py` run through Blender MCP. Export
uses explicit raw centimetres; native import checks bounds and triangle counts.
Five distance levels have 456045 / 182417 / 68407 / 22802 / 6840 triangles.

The saved map replaces only the mesh and baked scale on existing actors 354 (visible
wall/physical collision) and 160 (hidden traversal query). Both use the same full
surface for complex collision. Existing profiles, responses, materials on the visible
wall and all unrelated actors are retained. The hidden query inherits the replacement
mesh's materials, with no rendered effect. The first scope check caught that derived
material change; the validator now explicitly checks it. No new actors were added.
Twenty-four static reference traces agree with source surface hits to 0.000429 cm.
These are scoped contact checks, not a gameplay or performance campaign.

The mesh and map were explicitly saved and reopened. All 677 actors match the reviewed
state. Map SHA256: `4c3be0c19134f1fd98f096c9c933bd8b01fca2e31ab3edcfc6d8f56c432101fe`.
`saved-manifest.json` owns the exact native asset hash. The asset lives in
`/Game/SeaplaneVR/Islands/HomeLagoonGeology_V1Trial/HomeLagoonFaired`; despite the
folder's study name it is now production-bound and must not be treated as unused.

Actual native water, garden and aerial views were inspected before and after save.
The central wall has more readable limestone structure, with no new open shoreline
gap visible in those views. Adjacent large folds and the broad upper rim are still
coarse; these remain art work. Canopy variation at distance also remains unfinished.
Import warns about nearly-zero tangents (the rock shader uses world-space detail);
navigation export reports 456041 collision triangles and a large-mesh warning.
The full surface has fewer triangles than before, but no new performance claim is made.

Blender 8592 saved/reopened clean and closed. Unreal 6228 closed normally with exit 0;
dispatcher restored. An earlier scratch Blender run was cancelled only after a live
stack exposed per-triangle NPZ decompression; caching the material array fixed it.
The first package attempt was stopped by the ownership guard while Unreal was still
finishing shutdown. It launched no build. The subsequent package uses a new run ID,
`home-lagoon-beauty-2`; delivery and packaged visual evidence are recorded separately.


Delivery completed: `home-lagoon-beauty-2` passed full source, cook, stage and archive
checks. Six actual packaged scenery images were inspected, retaining the new jetty
wall and the compact island environment. The unchanged home beach wall still needs
broader-form improvement, and distant home canopy still disappears. Runtime 22412
exited normally with code 0; all six camera commands succeeded. Both launchers now
select `D:/SeaplaneVR-Builds/home-lagoon-beauty-2/archive/Windows`. Nineteen unrelated
files and the temporary dispatcher match their pre-turn hashes. `closure-audit.json`
verifies source/native/map/package/selector identity and no remaining native owners.
The full two-island AAA goal remains active and incomplete.
