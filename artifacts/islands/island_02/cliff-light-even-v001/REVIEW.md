# Softer reflected light and home-island refresh — 24 September 2026

User direction: reduce the concentrated second-island cliff-light hotspots and spread
the effect more evenly. Apply that island's accepted cliff, water and environment style
to the original island. This supersedes the earlier home-appearance freeze.

## Saved art

- **Cliff light:** intensity parameter 1.25 -> 0.38 (about 70% lower). Removed the
  stationary bright/dark patch mask and its variable height cutoff. Retained the flowing
  ripple atlas, drift, receiver orientation, waterline fade, distance filtering and the
  second island's measured beach separation. It remains localized to water-facing lower
  cliffs, with a broad smooth fade rather than isolated bright regions.
- **Home limestone and beach:** adopted the accepted second-island layered limestone,
  mineral beach and ground/litter material graphs. Adapted coordinate-dependent shading
  to the home island; disabled the second island's baked beach AO on the home beach.
- **Home water:** extended the accepted sheltered crossing wavelets, fine facets and
  turquoise depth/absorption response to the home lagoon. Retained the existing separate
  second-island reflection data in its original location. No copied cliff reflection
  panorama appears at the home island. No buoyancy or aircraft simulation changes.
- **Home vegetation:** replaced 18,239 original bulky low-poly instances with 4,695
  detailed trees and small plants across 21 families. Deterministic selection uses
  existing grounded roots and yaw, with varied scale. The first 3,183-instance preview
  was too sparse; the saved version fills its bare gaps while retaining detailed crowns.
- **Home reflected light:** same softened animation, with its own lagoon center and
  back-beach setback mask. This setback is an artistic approximation, not a newly baked
  home-island distance field or physically traced light transport.

## Verification and continuity

Serial Unreal MCP inspected the scene and source graphs before changing anything.
Six cloned material parents compiled without errors and were explicitly saved along
with their instances. Original materials remain available. The production map was
saved and reopened; its SHA256 is in `production-manifest.json`.

`world-change-verification.json` independently checks the complete 625-actor saved world.
Only the declared second-island material, 118 home surface slots, and 21 noncolliding
home foliage groups changed. Every retained tree root comes from the original scene;
all planned transforms match within 0.02 cm / 0.00001 rotation-scale tolerance. All other
scene fields and collision settings match. The only normalization is Unreal's numeric
suffix on hidden, noncolliding editor-only foliage icons after Blueprint reconstruction.

Native before/after views include home waterline, beach and aerial; second-island west,
arch and beach. All 66 native capture camera positions, rotations and 90-degree FOV
were checked. The screenshots show actual Unreal output, without retouching.

The first canopy preview encountered Blueprint component reconstruction and was discarded
without saving; public bulk instance APIs plus reacquisition fixed it. Two initial save
checks stopped before saving (empty override arrays; editor icon suffixes). The final
strict save/reopen and independent diff passed. Earlier failure receipts remain intact.

`JourneyBeforeEvenLight.umap.rollback` restores the previous delivered production map;
`JourneyBeforeHomeRefresh.umap.rollback` retains the intermediate softened-light map.
`home-canopy-plan.json`, `plan-canopy.py`, material plans, assignment manifest and guarded
`native-pilot.py` are the reproducible source recipe for this native appearance pass.
The original Blender island silhouettes and gameplay layout have not been replaced.

## Delivery status

The editor has closed normally. Build `home-island-refresh-1` stopped before starting
because the editor was still exiting; the replacement is `home-island-refresh-2`.
Packaged review and launcher selection are recorded separately after verification.
This art pass does not claim input-driven flight, user visual acceptance or headset
performance. Full AAA goal and GitHub publication remain open.

Delivery complete: both launchers select `home-island-refresh-2`. The build completed
in 434.43 seconds with zero errors; full source/cook/stage/archive checks passed and
619 required scene/material dependencies were verified. Five packaged views and
3,000 actual-camera CSV rows passed; normal player/aircraft/gangway/rival startup passed.
180 consecutive motion frames (six seconds) and all 210 CSV rows verified; three native
frames were visually reviewed and the video copy opened. All native owners closed.

Matched prior/current GPU medians at identical home cameras: water 27.811 -> 26.371 ms,
beach 13.419 -> 14.008 ms, aerial 25.822 -> 27.825 ms. These are single runs in mono at
1600x900, not phase-locked ABBA or VR qualification. The home island already had a high
render cost; the refreshed aerial view adds about 2 ms. Performance optimization remains
part of the open AAA goal. Exact evidence is in performance-comparison.json.
