# Gentler beach shelf and matching water depth

2026-09-19, NI-D09 / NI-AAA. Retained progress from7811d106; full goal active.

The submerged sand now slopes more gently into the lagoon. A local optical-depth
update keeps the water consistent with that shelf. The accepted cliffs,1,162 plants,
camp, lighting, jetty motion, home island and controls are preserved. Matched native
camp, shore and overhead views show a softer continuous shore edge. The pale dry-sand
triangle, richer natural shore detail, distant reflection, foliage cards/cost and
close barrel facets remain open. Packaged camp/beach views also show a faint scalloped
band along shaded sand; its cause remains to be diagnosed. This is not final user visual approval.

![Packaged shoreline](packaged-shore_detail.png)

![Packaged beach and jetty](packaged-camp_arrival.png)

Compare matched [original shore](baseline-shore.png) and [new shelf](candidate-shore.png).
See [overhead](packaged-lagoon_overhead.png), [trees](packaged-canopy_detail.png),
[arch](packaged-arch_passage.png) and [fresh reopened camp](reopened-camp.png).

## Source and native checks

Source saved/reopened: DriftwoodCove_BeachProfile02.blend,
SHA`a09a9a7b1c93ed268773eb9e866c6c9b38aae1bd1b7076e76ed8a061da601078`.2,016 vertices rise at most1.065m;4,498 faces affected.
All rock/ground vertices and normals, dry/deep vertices, topology, UVs and materials
are exact. Mixed boundary triangles do move: near-dry samples up to0.1121m and
deep-boundary samples0.2425m. No source props overlap the changed dry edge. Main route
and berth through Y220 are exact. The wider berth envelope remains at least3.902m
deep; actual deck-width footprint at least 5.815m. See [profiles](shore-sections.png).

All 2,985,174 native triangle positions/UVs match source; protected native cliff/ground
normals are exact.1,325 complex-collision rays match within0.000061m; separate full-world
route sweeps/depth checks pass. The copied water changes only its local depth texture;
wave/colour/scatter logic, parameters, flags and home atlas are exact.3,517 encoded
texels change after filtering, confined to the revised beach. No physics-wave change.

Saved by process 24908, fresh reopen by process 21700: full 584 actor scene and accepted lighting/HISM/beach
fields verified. Map SHA`e893439dc5d8a76d42daf7e80b24752a3a3614e640686e535880e7807e75203c`; reflection BuiltData unchanged.8 versioned
assets and two world bindings change. Parent map and source remain available.

Four alternating600-frame editor camp captures switch geometry and atlas together.
GPU medians 11.6208/11.69075/11.6204/11.65415 ms,664 median draws. Small observed paired
differences are not statistical equivalence or stereo acceptance.

## Playable delivery

Both local PSVR2 launchers select
**D:/SeaplaneVR-Builds/new-island-beach-profile-2/archive/Windows**.
Prior beach-polish and water-polish archives remain intact. Package receipt SHA
`4106bce0fd0078ec3150e828c3d8c24292db6b7fa5d567fbd61c8c2e8f060d72`. Full source/cook/IoStore/archive verification passes after runtime review.
Seven paired camera views/seven600-frame CSVs have verified native poses and1600x900
resolution. Native exit0 and ordinary initial explorer/aircraft/ramp state pass.
The diagnostic camera moved; this is not a played flight/taxi or headset test.

| Packaged view | Median GPU | GPU p95 |
|---|---:|---:|
| camp arrival | 7.2100 ms | 7.5878 ms |
| beach detail | 6.1506 ms | 6.5188 ms |
| shore detail | 6.6734 ms | 6.7431 ms |
| beach to water | 11.3643 ms | 11.9193 ms |
| lagoon overhead | 11.4053 ms | 11.4668 ms |
| canopy detail | 11.1339 ms | 11.2425 ms |
| arch passage | 10.1775 ms | 10.2769 ms |

Diagnostic capture/logging affect CPU/frame pacing; shore-detail CSV outliers remain
visible in the retained metrics and are not presented as performance acceptance.

Monoscopic D3D11/SM5 on RTX3070.271 protected inputs and the seven unrelated edits are
byte-exact; only the authorized map and two launcher selections changed. Build-generated
log edits were retained then restored to the original user bytes. No GPU owner or MCP
listener remains. [Evidence manifest](evidence-manifest.json) verifies every retained
file in the [raw archive](native-build-runtime-evidence.zip).

Initial source surveying caught an overbroad surface-preservation assertion; final
measurements explicitly record the boundary changes. A reused performance-status
request name was rejected locally before any MCP call. Native exit disconnected MCP
after clean exit; native close receipts, logs and absent processes prove completion.

Next diagnose the isolated dry-sand triangle in the actual material/mesh, then refine
wet-shore detail and water reflections. Preserve this shelf and accepted cliffs.
Foliage appearance/cost and the full played arrival remain on NI-AAA's queue.
