# Compact island: cliff coverage and underwater path correction

Surface_V3 reduces the broad dark ground-litter streaks on the cliff crown. Water_V4
removes the pale deep-background patches beneath the arch and beside outer cliff shelves.
Both changes are saved and passed a fresh Unreal Editor audit. NI-AAA remains active;
these improvements do not establish final environment quality.

The compact V11 island, enclosed lagoon and real roofed sea entrance are unchanged.
The dry footprint remains approximately260x254m. The seaplane, jetty, water geometry,
collision and canopy-v007 source placements are unchanged.

## Actual views

- [Cliff coverage before](cliff-before.png) and [after](cliff-after.png): matched native
  cameras. The latter precedes the separate water correction.
- [Arch water after both changes](arch-water-after.png).
- [Current whole island](compact-island.png) and [lagoon at water level](lagoon-water.png).

All images are actual Unreal renders. No generated or retouched image is used as proof.

## Diagnosis and retained change

The inspected ground-role mesh has17759triangles; none has an absolute geometric normal
Z below.62. About45percent of native ground vertex normals are below.86. The original
ground-litter coverage blended from normal Z.62 to.86, extending dark soil over steep
shoulders. The new ground parent blends from.86 to.97. The other six existing material
UV/bedding edits are retained. Surface_V2 and its exact recipe remain available.

The water inventory found one visible GEN_Sea surface at Z0 above GEN_DeepOcean at-45m.
The historical ocean planes are hidden. A finite water-visibility diagnostic exposed
the pale deep background. Separate refraction-off and reflection-off diagnostics did
not remove the original patches. The bathymetry author correctly excludes the arch roof;
that initial hypothesis was rejected.

A temporary depth-channel material showed valid screen depth and bounded column depth
at the patch. The old local atlas limited underwater ray length to column depth divided
by viewing cosine. At overhangs and shelf edges the viewing ray continues beyond that
shallow column into deep water. The resulting transparency exposed the pale background.
The first candidate removed this path cap and reduced the artifact but left a tint.
The retained candidate also applies the existing18-32m extinction interval to actual
screen-ray vertical depth inside the island atlas. It changes one existing custom node,
adds one bounded custom node and rewires two opacity inputs. Original colour, waves,
foam, reflection settings, depth texture and home branch remain intact.

Whole-island and arch close comparisons remove the pale fans. Entrance and home-water
views were also inspected. The first home baseline was still streaming some aircraft/tree
textures; a restored baseline was captured too. Water motion causes pixel differences;
this is a visual/graph comparison, not a claim of identical rendered pixels.
WaterDiagnostic_V1 is an unassigned diagnostic asset, never a retained sea binding.

## Verification and evidence

- `aaa03-transition-save-1`: Surface_V3 saved, map594dd8e9… .
- `aaa04-water-path-save-1`: Water_V4 retained, map
  `04883e4381169d681dcdff9a72c750e550b848045f4ad9fc2f5948ba3785b427`.
- `aaa04-water-path-fresh-audit-1`: fresh PID23624, same saved map; all34cliff/ground
  bindings,105terrain contacts,19depth controls,7route sweeps,16jetty contacts and822plant
  roots pass. All529protected home actor records and1697original packages are preserved.
- Source terrain remainsV11, SHA256
  `f281475b1c448a501743a58739ecfd95944bf393e6ec4123978a4644696d4dce`.
  Canopy source remainsv007, SHA256
  `aeb0dcf95347fcd0f7af1a3e2784289b46be5ee956646d02707b846896ef14f5`.
- Changed material compiles report no errors. Water_V4 reports2862pixel instructions/13samplers;
  these are shader statistics, not GPU timings. No C++ or Blueprint code changed.
- Editor logs contain repeated D3D11 compiler failures for the engine's
  `/Engine/BufferVisualization/CustomDepthWorldUnits` diagnostic material, and one stale
  MCP session reconnect message per editor. No Surface_V3/Water_V4 compile failure is
  logged. These messages are retained in the archive and summarized in control/log-findings.
- `aaa04-water-path-motion-1`: finite monoscopic camera move,26native captures and3568
  camera samples; restoration passes with no errors in41.290527seconds. Captured positions
  cover local Y8.46m through130.55m inside the lagoon. A long final capture prevented a
  rendered endpoint at Y185m; callback endpoint samples are separate. Entry, under-arch
  and inner-lagoon frames000/012/025 were inspected. This is sparse camera evidence,
  not smooth-video, played flight/taxi, VR shimmer or performance acceptance.
- All finite diagnostics restored scene/camera/render settings and saved bytes; separate
  status checks were inactive. Editors6672 and23624 closed cleanly. No authoring owner or
  listener remains at this checkpoint.

`raw.zip` and `payloads.json` freeze the native receipts, graphs, source inspections,
failed read-only inspection, finite trial images, restoration evidence, motion captures,
editor logs, final helpers and recipes. Every archived payload has a verified SHA256 and
CRC. Intermediate helper revisions have receipt hashes; the archive contains the final
combined helper and final executed helper snapshots, not every intermediate source edit.
Current source/native assets are separately pinned in `payloads.json` and tracked by Git.
Archive:255payloads plus manifest,140056350bytes, SHA256
`023527979b98f486bb3a6f152ff2120197073524eba5c415d6ec3590560b157a`.

## Remaining work

Prioritize irregular geological forms and convincing fractures over repeated cliff
terraces. Most of the canopy still uses coarse geometry; retain the twelve Crown V2 pilot
trees, then correct the HISM bounds handling in the cost harness before wider rollout.
Hard water shadow boundaries, shelf edges, plain beach/jetty, absent camp and lighting
still need work. Final moving quality, performance, played arrival, current package and
user visual approval remain outstanding. Do not mark NI-AAA complete from this checkpoint.
