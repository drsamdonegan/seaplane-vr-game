# Inner-cliff form studies — rejected, saved island preserved

The natural tree replacement remains complete: all 822 destination plants use the
retained natural families. This continuation tested two cliff revisions under the
active NI-AAA goal. Neither is retained in the playable map.

## Actual Unreal comparison

| Saved V25 | Rejected V27 |
|---|---|
| ![Saved inner wall](before-wall.png) | ![Candidate inner wall](candidate-wall.png) |
| ![Saved aerial](before-aerial.png) | ![Candidate aerial](candidate-aerial.png) |

V26 replaced the short repeating erosion strips with broad asymmetric faces and a
single tall measured crop. Its source preview exposed stretched vertical fluting.
Although roots remained fixed, an upper face overhung plant 456: its first vertical
ground hit rose from 16.72293 m to 28.57975 m. The original failed checks are archived.
No V26 assets were imported into Unreal.

V27 reduced the broad displacement, restored finer measured erosion and protected the
entire swept column above each plant. It passed the source and native checks below,
but the actual Unreal comparison is not a clear visual improvement. The column masks
leave patchy smooth areas surrounded by the original repeated layers. The bowl shape
and bare upper shoulders remain. V27 is a rejected art study, not an AAA milestone.
Motion, cost, retention and package work were not run for a visually rejected candidate.

## Verified geometry and recovery

- V27 source: 18 closed meshes, 1,351,828 triangles; 167,142 vertices change in XY,
  maximum 5.409847 m. All Z values, non-rock boundaries and shoreline points are exact.
  The complete arch, floor and seam sectors 00/15 are unchanged.
- All 8,588 shared coordinates match exactly. All 822 source plant roots and four
  footprint samples pass unchanged height, slope and relief criteria.
- Unreal imported 18 candidate meshes with zero coordinate error. Its 105 cliff
  contacts, 19 depth samples, 7 approach/arch sweeps, 16 jetty contacts and all 822
  retained plants passed. The 529 home actors and 1,697 protected packages are intact.
- The first rollback in editor 24360 crashed because the helper retained Python
  UPackage wrappers in its dirty-package list during LoadMap. Unreal identified
  FPyReferenceCollector holding the old map package. The map was never saved.
- The helper now retains package names only, collects Python garbage before reload,
  and requires a separate restore call after any failed apply. Fresh editor 16260
  verified the complete saved world and packages against the pre-preview snapshot.
  A second apply/restore cycle passed with the corrected helper. The editor then
  closed cleanly. This is verified recovery, not an assumed rollback after a crash.

## Authoritative state and next action

Retain terrain V25, canopy-v018, SurfaceV7 and map SHA256
`77b3bdf87843677445d481ddfaec8e445bdd762433f454182ee4e8437c1b9386`.
V26 source SHA256 `d28ee4df5b9c054be76a5a881c4fa10768e36ed9dcf724f6215d9643adbdc610`;
V27 source SHA256 `792ea61029be12051c8a3b4da5390af7f766a1daa6fec080ccfed3d264986525`.
Canonical terrain/canopy/water recipes are unchanged. V27 assets are isolated and
unreferenced by the saved map. New storage is on D; no old caches or archives moved.

Next inspect the existing licensed coastal-cliff source mesh and prototype a coherent
hero-wall section using its actual geological surface, rather than another rescaled
flat erosion field. Include its upper transition in the composition. Keep the natural
plant assets; if the improved wall requires local root reprojection, author and verify
that explicitly instead of forcing full-height columns of old cliff into the new wall.
Preserve the protected arch, water and jetty. Compare actual Unreal views before retention.

Raw MCP requests/results, topology survey, failures, geometry checks, native views,
crash/recovery logs and current helper snapshots are in `raw.zip`. `manifest.json`
pins every payload and candidate source/native file. GAME-STATE owns the live queue.
The archived source-author snapshot is the executed version. Its final tracked guard
also rejects a declared D source location when the required empty junction is missing;
it cannot fall back to writing the revision on C.
The NI-AAA goal remains active; current package and final visual acceptance are outstanding.
