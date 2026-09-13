# Compact lagoon inner-cliff refinement - 2026-09-14

NI-AAA remains active. This is an art checkpoint, not final visual/play/performance approval.

## Source progression

The saved V8 scene has the smaller 260 x 254 m island, enclosed lagoon, actual roofed
rock arch, broader beach and 822 planted trees/shrubs. The V8 water-level wall looked
soft and lacked larger fractures. Later reference photo 6 is the main close-wall target.
All source previews use the same Workbench settings and cameras as V8.

- V9: analytic unequal beds and joints passed geometry/support checks, but actual source
  views looked like repeated masonry courses. Rejected; never imported.
- V10: erosion sampled from the inspected CC0 coastal_cliff_04 scan adds real fractures,
  but overly stretched samples produce broad, conspicuous horizontal rings. Rejected;
  never imported.
- V11: shorter vertical and horizontal mapping, removal of shared row bias and varying
  mirrored crops produce more broken ledges and large fractures. Source inner-wall and
  overhead views inspected; selected for actual Unreal comparison. It remains an art
  intermediate, with repeated bands and some smooth upper-wall transitions still visible.

The measured field stores 196608 actual LOD1 front-face hits (100% coverage). Provenance
is artifacts/environment/coastal-cliff-04-source/provenance.json (CC0 Poly Haven).
No reference image was used as a distributable texture. Exact source hashes are in
source-candidates.json and each versioned source manifest.

V11 starts directly from V8; V9/V10 are not cumulative terrain inputs. It reuses the V9
verified source loader only. All 18 meshes remain manifold with 1162608 triangles.
Only the main inner-wall vertex window changes. Shore, bed, arch, exterior and crown
positions are exact V8. The source audit checks declared changes, all sector joins,
15 clear passage rays, 9 actual arch roof/side contacts, 19 depths, shore hinge and
all 822 existing plant roots. These pass. The complete canopy-v006 source retains all
822 poses, reprojected within 0.0000495911 m. Native checks are still required.

## Native review

Editor16892 baseline ART_CANOPY_AUDIT passed on the exact V8 map SHA256
54e14748f46025ea89e868d0a76d0d88181caa04efa34280a4a1ec3430d2d99d. It retains all
529 protected home actor records and 1697 protected non-map package hashes, all69
terrain material overrides, 105 cliff/arch contacts, 19 depths, 7 route sweeps,
16 jetty contacts and all822 canopy poses/support/bounds/spatial inventory controls.

V11 import passed for all18 meshes with zero source/native vertex error. Replacement
changed the18 owned terrain bindings in place. Its first contact check exposed one
occluded triangle-centroid probe (sector10, control1): another real ledge is12.38425cm
in front of the chosen centroid along the same40cm trace. Read-only triangle intersections
on the exported source reproduce the native first hit. No geometry correction was needed.

prepare_new_island_cliff_contacts.py now produces exact first intersections for all96
original cliff trace segments. Native verification checks its source/array hashes and
unchanged endpoints and compares those first contacts at the existing2cm tolerance.
The optional verification checksum is runtime metadata in the V11 config; the immutable
Blender authoring config remains unchanged. A focused two-layer test in both directions
confirmed nearest-contact selection independently of triangle order.

ART_MASSING_CHECK check-2 passed105contacts with maximum0.00046644cm error,19depths,
7clear route/return/turn sweeps,16jettycontacts,822plant controls and529home/1697package
preservation. The earlier failed replace receipt is retained, not relabelled as a pass.

Four actual Unreal views inspected: inner_wall, lagoon_overhead, entrance_taxi and
jetty_float_height. Larger fractured masses/ledges are more legible than V8. Keep V11
as a useful intermediate. Broad horizontal bands, some smooth crown transitions,
soft/regular arch relief, coarse canopy leaves, pale sky reflection and plain jetty
surfaces remain visible. This is not final AAA appearance approval.

Combined CANOPY_SAVE passed16892; fresh editor14624 reopened the scene and passed
ART_CANOPY_AUDIT with the exact saved map SHA256
6c139c93ab8c1c66664a93f919510d5e68d27eb8db8ffa5f423ee930cf00f574.
All source geometry,69materials,822plants,105contacts,19depths,7sweeps,16jettycontacts
and529home/1697package checks persist. Both editors clean closed and host exits were
verified; no Blender/Unreal owner or pending MCP/PIE/input remains.

Existing SM5 CustomDepthWorldUnits debug-shader X8000 messages remain in the logs;
no island material change or new material compile failure occurred in this revision.
No C++ or Blueprint was changed. Python helpers compiled; focused first-hit/source/native
checks and fresh persistence passed. These are static checks, not frame timings or flight.

Evidence ZIP:151 files plus hash manifest,29275728 bytes, SHA256
df744ee63fe7771d56e7becc00c4b05637293665f64028eea713df1347777ad1.
Every member hash and ZIP CRC verified. It retains the failed replacement probe,
subsequent diagnosis, native checks, exact helper snapshots, all inspected previews,
source receipts and both editor logs. Source/native files are separately versioned.

Next: AAA-04 waterline optics. Inspect shared water material/reflection/depth behavior
before a bounded fix that keeps the accepted home water and physical Z0 intact. Evaluate
both overhead and moving taxi views. Avoid repeating the failed procedural banding loop.
The game still needs waterline optics, finer vegetation, beach/camp/jetty finish,
moving review, measured performance and a current verified playable package.
