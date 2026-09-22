# AAA132 shallow-water colour

The retained Absorption01 revision changes SandAbsorbColor from
(0.015,0.48,0.34) to (0.012,0.445,0.62) on two copied material instances.
The terrain uses these in slots1/3/4; all other material overrides and both
parent graphs remain exact. Native shader instructions remain2671/3172,
vertex357 and samplers10/12. This is unchanged shader structure, not a new GPU
performance claim. Geometry, water simulation, home island and controls are exact.

The initial BedSpectrum01 and VolumeSpectrum01 studies changed spectral
attenuation nodes but made little visible difference. They remain unassigned.
Hiding the water left the green bed visible; hiding terrain removed the bed.
Inspection of effective instance overrides then identified the strong green
SandAbsorbColor, rather than the much weaker irradiance branches. The first
commentary about the bed contribution was a hypothesis; these later inspections
and the successful absorption comparison support the retained change.

Ten native stills opened, including both isolation diagnostics and original/candidate
shore, lagoon waterline and overhead views. Absorption01 gives the shallow sand a
clearer turquoise transition while preserving the pale beach and deep blue centre.
The moving caustics remain visible; animation phases differ between stills.
41actual native frames over13.1seconds are retained in shore-preview.gif.
First/middle/final native images were opened. This is sampled mono camera motion,
not a played taxi/flight or headset evaluation. The MCP client printed HTTP202 on
session termination after its successful completion/restoration receipt.

Saved/reloaded625actor world, then fresh editor22796 verified all selected native
package hashes, parent graphs and the declared single vector override. Both editors
24308/22796 closed. Rollback JourneyBeforeShallowColour.umap.rollback pinsAAA131.
Current source map6e835473; BuiltData148e438f unchanged. Production manifest now records the verified new archive and package_pending=false.

Remaining AAA work includes near-jetty shoreline presentation, canopy/shore
performance and full played arrival/berthing/stereo/user visual acceptance.
Do not repeat the ineffective attenuation-only studies or reset the approved cliffs.


Packaged review: shore_float, lagoon_overhead, waterline and home_water opened.
Startup/player/aircraft/ramp and24-part rival initialization pass.600verified actual
pose frames per camera at1600x900D3D11SM5; GPUmedian/p95milliseconds:
shore6.9432/7.04; overhead13.0918/13.1605; lagoon10.1929/10.284;
home12.6403/12.9515. These do not establish stereo performance or a cost improvement.
653required direct scene/material/texture dependencies pass. An initial checker
incorrectly required the replaced, now unreferenced old sand instance to cook;
its source preservation remains checked, and both new instances are required from
the actual saved-world bindings. No missing live dependency was waived.

Both launcher selectors now use new-island-shallow-colour-1. Previous archive retained;
full source/cook/archive and preservation checks pass. Full NI-AAA remains active.
