# Shallow beach shelf, revision 2

NI-D09 / NI-AAA, 2026-09-19. Parent production commit 7811d106. Preserve the
accepted cliffs and develop the trees, beach and water. This revision addresses
the abrupt submerged sand bank, following the retained BeachPolish01 normal pass.
The legacy beach-profile-v001 is a different, unretained material-role study.
Its existing files were preserved; an initially misplaced new source.py was moved
to this fresh v002 before any authoring operation.

## Source and measured scope

Official Blender MCP 9856, controls aaa11-beach-profile-source-1. Inspect the current
BeachPolish source SHA 3d910242afd728a59340abe3aabd75f9feb82004a210b8c53d6b94a3ce87c6f8.
`prepare.py` computes a numerical proposal. `source.py` authors through Blender,
saves/reopens, casts actual surfaces and exports. Parent source remains unchanged.
Candidate SHA a09a9a7b1c93ed268773eb9e866c6c9b38aae1bd1b7076e76ed8a061da601078.

The configured shallow-depth mapping raises 2,016 submerged beach vertices by at
most1.065m. It affects 4,498 faces; 5,656 affected/adjacent beach faces receive
angle-weighted normals capped 35 degrees. All XY, topology, UVs and material roles
are exact. Every dry/deep/rock/ground vertex and all unaffected corner normals are
exact. Every other 6,447 source object is exact. Plants/camp have not moved.

Vertex preservation does **not** mean exact surfaces on triangles straddling the
selection boundary. An initial survey assertion caught this and failed; the
retained survey measures it explicitly.26,145 paired BVH samples plus3,135 section
samples show near-dry samples lifted at most 0.1121m and the deep boundary at most
0.2425m. The waterline edge-point-cloud distance bound is0.659m; this is not a
continuous Hausdorff distance. No source object overlaps the changed dry edge.
The source scene does not contain the separate native floating-jetty bundle.

Main source route controls remain exact. The adjacent berth through Y220 is exact,
minimum 6.543m depth. The wider X+-8/Y195..226 envelope has minimum 3.902m depth and
maximum 0.1573m bed lift; the actual deck-width footprint remains at least 5.815m
deep. Float/jetty geometry and motion are unchanged. `shore-sections.png` plots
actual source rays. Native and played clearance remain distinct evidence.

## Optical depth

WaterPolish02 uses both scene depth and a destination depth atlas. The candidate
must ship with a coherent atlas. `prepare-atlas.py` rasterizes old/new actual
surfaces only around the changed beach and replaces 3,818 geometry-affected pixels
in the retained ShoreFoot4 atlas; all other raw pixels remain exact. The inherited
finite Gaussian filter produces3,517 changed encoded texels.59 newly dry samples
encode zero depth. Some inherited dry-edge pixels selected deeper backfaces;
the ceiling-at-Z5 surface raster avoids that for this local regrade.

The numerical PNG is linear R8 sqrt(depth_cm/5000),1024 square, with the original
world bounds and filter. This changes optical data only. `water-native.py` copies
the accepted water parent/instance and changes only the destination texture node;
graph equality, parameters, flags, texture settings and material compile are checked.
Home atlas, wave/scatter logic, physical sea level and controls remain unchanged.

## Actual Unreal review

Official serial Unreal MCP 24908; fresh list/describe before inspection. Full 584
actors and accepted light/HISM/beach fields match the delivered parent. Import into
BeachProfile_V2Trial with existing build/collision settings and four accepted
terrain materials.2,985,174 native triangle positions and UVs match source exactly.
Protected rock/ground positions/normals/UVs are byte-exact to accepted native mesh.
Normal quantization maximum 0.3891 degree.1,325 complex collision rays match source
within0.000061m. Separate full-world route/depth probes pass.

Matched camp, close shore and overhead images show a gentler continuous sand-to-water
transition. Retain the shelf and atlas. The pale dry-sand triangle, natural wet-shore
detail, distant arch reflection, foliage cards/cost and close barrel facets remain.
This is progress, not final AAA or user acceptance.

Seven packaged views also retain the improvement. A faint scalloped shading band
is visible on the shaded sand edge in camp/beach-detail views; investigate it with
the isolated dry-sand triangle during the next wet-shore/material pass. Do not call
this final natural shoreline detail. Packaged diagnostic frame timing is affected
by capture/logging; the shore-detail CSV has outliers and is not pacing acceptance.

Four alternating600-frame editor camp captures switch both shelf and atlas. GPU
medians 11.6208/11.69075/11.6204/11.65415 ms; paired+0.06995/+0.03375 ms.664 median draws
in all phases. Full scene/camera/settings restored. These are monoscopic editor
measurements, not statistical equivalence, played arrival or headset acceptance.

Current save/reopen/package authority is `saved-manifest.json` once present;
delivery receipts and audit distinguish saved editor work from the public archive.
Full NI-AAA remains active.

Delivery verified: saved by process 24908/fresh process 21700, package receipt 4106bce0fd0078ec3150e828c3d8c24292db6b7fa5d567fbd61c8c2e8f060d72, seven runtime camera pairs/CSVs and initial startup PASS. Both local launchers select new-island-beach-profile-2.271 protected inputs remain exact; the authorized map and two selectors changed. All owners closed. See the2026-09-19-beach-profile audit.
