# LookIntegration01 — greener canopy and clearer lagoon

AAA-25, 2026-09-19. Native material pass from `4afd340c`, GrassCoverage01.
NI-AAA remains active. This is working progress, not final reference/VR acceptance.

Ten copied leaf materials use pigment multipliers `[.70,.87,1.10]` on the original
linear colour constants, reducing the brassy yellow cast. All near/far family values,
AO, normal maps, roughness, opacity, two-sided foliage model and .46 transmission
remain as before. The39 leaf slots across21 groups/1,162 plants are assigned copies.
No mesh, LOD, collision, instance transform, root, placement or original asset changes.

Water opacity uses a32m optical absorption length instead of19m locally, with initial
opacity.045 instead of.075. Original response blends back from240m to320m around
the destination. Original depth cutoff, foam, physical water/bathymetry, refraction,
colour and wave normals remain. It is a subtle clarity improvement of the existing
sand shelf, not newly authored underwater detail or a fix for the flat arch band.
The home island lies outside the modified region. Cube08 is a one-time1024px/face
refresh for the actual greener canopy; the temporary capture was removed.

Rejected trials, preserved unassigned:
- `M/MI_WaterExtent01`: extending the manual reflection ellipse105m->190m did not
  resolve the flat sky band under the arch; original extent retained.
- The initial leaf response study used .16 transmission and gave darker foliage
  without fixing the brassy cast. The unpromoted Response01 copies were revised
  back to original .46 transmission before the retained pigment change. Executed
  helpers, graphs and comparisons retain the trial history.
- `M/MI_ClearWater01` are the retained transmission prototype with prior cube07;
  live assignment is `MI_WaterLookIntegration01` with matching cube08.

The source Blender files are unchanged. Current terrain/beach/grass source is
`beach-grass-v001/DriftwoodCove_BeachGrass01.blend`; authoritative crown source remains
the separate CrownLOD01 source recorded in the manifest. Do not overwrite current
tree meshes with old composite source proxies.

Author through the serial official Unreal MCP dispatcher:
`ART_ROCK_PATCH_LOOK_INTEGRATION1_<MODE>`, helper `native-pilot.py`.
Inspection/config/proof files record exact prior and candidate state. `scope-proof.py`
checks all589 observed actor/component records, instance arrays,22 original canopy
material graphs,10 copied graphs, water parameters and the complete water graph.
TextureObject texture pointers are not included by the shared graph observer, so this
proof reads them separately and permits only the declared cube07->08 change.
The first scope check caught that observer omission before save; proof corrected,
scene unchanged. Native shaders compiled without errors; no C++ or Blueprint edits.

The first home-water comparison showed texture residency still warming on plane and
branch materials. The settled retained capture restores those textures; do not report
pixel identity between animated-water captures. Analytic local scope and scene proof
establish preservation independently.

Finite motion reviews the actual editor view travelling toward beach/jetty. It does
not drive the aircraft, establish passage collision, or measure headset performance.
Remaining work includes the arch reflection band, leaf-card shading/transition quality,
more natural integrated shore/underwater detail, and the full final playable review.
