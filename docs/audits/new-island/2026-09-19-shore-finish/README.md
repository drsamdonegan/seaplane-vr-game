# Shoreline finish — 2026-09-19

NI-AAA ACTIVE. This is an environment-art improvement, not final AAA acceptance.

Two rock-material faces in the beach caused the isolated pale triangles. They are now
sand, with all mesh positions, normals, UVs and topology preserved. Their combined
area is 0.061681 m². All 6,447 other source objects are unchanged. The native mesh
comparison covers every triangle and confirms the corresponding two material transfers.

The retained MI_ShoreFinish03 adds a restrained damp fringe and keeps fine sand on
the beach slope, removing the scalloped dark material band. The original cliff
materials, trees, water-depth atlas, lighting, camp, jetty and controls are preserved.
Normal/flat/cavity tests are retained as diagnostics; none is selected in the map.

![Packaged camp and beach](packaged-camp_arrival.png)
![Packaged shoreline detail](packaged-shore_detail.png)

Source: shore-finish-v001/DriftwoodCove_ShoreFinish01.blend,
SHA `90f27c6cd901ce309cb46ff909b2a3337c49d741dcc56409474f16a3dfb2f63d`. Current map SHA `2635ee822201cf83c6f85a9fb4611b921a3b38f9984325a8de76b52f435bd4c8`.
Saved by native PID15116, reopened in PID4508: all584 actors plus lighting and
canopy extras verified. Seven static route sweeps clear; six patch rays have identical
hit positions. BuiltData and all previously protected art remain unchanged.

Both PSVR2 launchers select `D:\SeaplaneVR-Builds\new-island-shore-finish-1\archive\Windows`. Build/runtime exit0, five paired
camera captures and five600-frame CSVs verified. Complete source/cook/stage/archive
verification passed after runtime. Package receipt SHA `29cddebacb80ea32d1835c79ee43f8ef4d11b65203cb3402e67f902641207424`.
GPU medians: camp_arrival 7.20 ms; beach_detail 6.17 ms; shore_detail 6.72 ms; beach_to_water 11.33 ms; lagoon_overhead 11.40 ms. Measurements are 1600×900 monoscopic D3D11/SM5 RTX3070;
diagnostic commands/logging affect timing. They do not establish native90Hz VR performance.
Shore-detail frame pacing remains irregular (p95 33.95 ms, maximum161.03 ms);
retain the complete CSV and do not infer smooth play from GPU medians.
Normal initial explorer/aircraft/ramp state passed; no played flight/taxi/stereo claim.

280 protected files and seven unrelated edits are exact;
the map and two launcher selections are the authorized changes. The prior package,
source and map rollback remain. The evidence ZIP contains 207
entries (126,108,124 bytes), and every retained byte was hash-verified.

Next: refine distant water/arch reflection and foliage appearance/cost while retaining
this shore, accepted cliffs and routes. Close barrel facets and final reference-match,
played arrival and headset review remain open. See GAME-STATE and AUTHORING.md.

Attempt history: uniform-normal and uniform-sand tests isolated the two incorrectly
assigned faces; cavity suppression did not remove the dark band and was discarded.
The initial viewport tool call omitted two optional arguments and was rejected before
mutation; explicit null arguments worked. A local summary print rejected a numpy float;
the already-written diagnosis was intact. The fresh-reopen receipt's inherited mode
label is documented in AUTHORING.md; native result/PIDs/world checks prove the reopen.
