# Water continuity investigation — AAA-35

Parent52ea87e76b0dc2501b916d66c0468a2b6d96e5fe / TwigContinuity01.
Previous turn PROGRESS. This pass is diagnostic progress; **no production art change**.
NI-AAA remains ACTIVE. All trial materials are unassigned after exact restoration.

The latest user accepts the cliffs and requests beautiful trees, beach and water.
Later compact references5/6 were inspected. Current entrance, bowl, overhead, beach
and submerged shelf were reviewed in native Unreal images. Do not restart the
completed bulky-tree replacement or change the accepted cliffs.

## What the controls establish

- FlatCoverage, unlit constant colour with opacity1/refraction1, covers the entire
  visible sea continuously. The rectangular patch is not a missing sea polygon.
- Transmission removes surface emission and lighting but inherits opacity/refraction.
  Its dark rectangle is not evidence isolating manual reflection.
- UnlitOptics removes all surface reflection while retaining volume emission.
  CoherentOptics additionally uses the atlas column and capped optical ray. The first
  has a dark rectangle; the latter still transmits a bright rectangle. Removing
  refraction in CoherentNoRefraction leaves that rectangle. CoherentOpaqueOptics
  removes transmission too; its smooth teal field lacks the sharp bright rectangle.
- An unlit green marker on GEN_DeepOcean changes the transmitted patch's colour.
  The backing contributes; its actual parent is M_Sand_Island, normal strength0,
  specular.3 and roughness scale.9. Separate destination-projected normal and specular
  controls do not remove the transmitted patch. Neither was retained.
- ShowFlag.Fog=0 removes the bright rectangle in CoherentNoRefraction. The same fog
  control on the **original full water still leaves the prominent reflection**.
  Fog contributes to the diagnostic transmitted background; it is not a demonstrated
  single explanation or solution for the production reflection. Fog restored2;
  SkyAtmosphere stays its inspected value0. No light, fog asset or renderer config saved.
- Installed UE5.8 BasePassCommon.ush uses the project vertex-fog setting for opaque
  geometry independently of translucent per-pixel fog. Current water already has
  bComputeFogPerPixel=true, bUseTranslucencyVertexFog=true, cloud fog=false. Historical
  2026-09-06-water-backing tested and rejected a global subdivided backing for home
  continuity; do not silently promote that old unused asset as a new fix.

FieldCoverage encodes atlas column, capped ray and **raw screen depth** into separate
channels. Its blue-channel rectangle is not proof that the atlas is discontinuous.
Several paths can produce a boundary. Preserve this distinction in future work.

## Rejected appearance trials

DepthCoherence01 combines six depth reroutes with stable atlas optics. It compiles,
but the arch patch remains. Its full D19 reroutes also reach the home atlas through
Custom16; the initial note claiming complete home isolation was too broad. It is
unassigned and rejected. SurfaceContinuity01 adds Fresnel transparency to it, but
the overhead view reveals unwanted outer-coast foam; reject this whole variant.

WaveEnergy01 estimates variance lost when six short wave packets are filtered at
grazing angles and uses it for the baked cube mip. It does not resolve the edge.
This is an approximate variance model, not an exact GGX prefilter. LocalNoBuiltin
suppresses local built-in specular; no sufficient visual benefit.

LagoonOptics02 narrows coherent optics changes, retains raw shore/refraction paths,
masks the wave-depth reroute to the destination and adds Fresnel coverage. It keeps
stones visible in the shelf view but brightens water-level colour without resolving
the reflection. LongCrests01 adds three low-slope packets at810/510/330cm to Custom14's
destination branch; it also does not resolve the boundary.

FrozenOriginal, FrozenOptics and FrozenLong replace all seven explicit Time-node
connections with42seconds in separate diagnostic copies. Same-camera native images
remove the main animation-phase confound. They show no convincing enough improvement
to promote either appearance trial. Earlier commentary describing a broken-up patch
was provisional; these controlled comparisons supersede it. All trials rejected.

## Preservation, failures and delivery

Official serial Unreal MCP through ART_ROCK_PATCH_WATER_CONTINUITY1_*.
Every execution retains its exact helper and result. Parent/instance duplicates were
explicitly saved; all compile error arrays are empty. Eighteen parent/instance graph
receipts plus the backing marker remain as unassigned diagnostic assets. No Blender,
C++, Blueprint, physical-water or geometry change in this pass.

The first asynchronous water screenshot was superseded by a second camera request
and produced no file. It is not counted. Every later camera request waited for a
completed PNG. Thirty-one current PNGs were actually inspected; two older AAA-27
controls were also read, without representing them as fresh evidence.

The first restoration verifier failed before acceptance because Python eagerly read
a missing default baseline file even when original values existed in state. The
original atmosphere-inspection receipt was copied byte-for-byte to the baseline path;
the next verification passes. Failure and successful retry remain in evidence.
An attempted host documentation patch used duplicate operations on one file and was
rejected before writing; it was corrected without touching scene or asset data.

Editor9896 reloads the exact production map and verifies593actors/1,162plants,
original surface/backing graphs and fog flags. Fresh editor24532 independently loads
that restored map and verifies the same observations and all18 trial graph pairs.
Both close. Saved map391f9adf4249be0184aef6c4939fb8c3e8bf66385a0f96d649558710252ffc00;
BuiltData148e438ff455bf0e38e27abe7cba44cdf4364ba0e2d22675b210fd6b03b11589.

No new cook, package, performance, motion or played/headset claim: nothing was retained
in the scene. Both launchers continue to select new-island-twig-continuity-1.
Current sources, prior assets, seven unrelated edits and selectors are checked by
verify-preservation.py. The audit archives raw evidence and exact hashes.

## Next art action

Move to the angular shoreline stones and uniform gravel visible in the current shelf
and beach images. Inspect actual latest Blender source and native assignments against
references3/6, then make one bounded rounded/weathered stone prototype. Preserve
stone contacts, shoreline/shelf geometry, route depth, latest trees, cliffs, jetty,
original water and home. Judge matched close and beach views before rollout.
The arch reflection remains OPEN; do not repeat these depth, fog or wave controls
without a materially different measured hypothesis. A future reflection solution must
separate real reflected geometry from transmitted background and use fixed-time pairs.
