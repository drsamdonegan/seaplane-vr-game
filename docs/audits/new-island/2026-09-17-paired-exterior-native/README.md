# Paired exterior53 — actual Unreal qualification

Source 53 is the next working cliff base. Actual Unreal comparisons show the lower
blockout ledge substantially integrated into the layered wall, with bedding reaching
closer to the waterline. It remains unfinished art: broad soft panels, long dark
grooves, straight joints and the coarse right transition are still visible.
This checkpoint does not promote 53 into the production map or complete NI-AAA.

All 589 original bulky trees were already replaced, with 233 improved plants retained.
All 822 plants remain exact in this source and native preview. The cliff work preserves
that completed tree replacement.

Source53 SHA256: `36a695424b952b235c9c9bc3baed8fa811418121e869f1fd68dc4bb3823f1757`.
Parent51 SHA256: `548c851efea8941319ba48d943e438893f168da6071cab86363d0d3465a68249`.
The [source study audit](../2026-09-17-adaptive-lower-wall/README.md) retains the adaptive
construction, rejected attempts, save/reopen and source qualification evidence.

## Actual comparison

| View | Canonical V35/C26 before | Candidate53 preview |
|---|---|---|
| Close focus | [Before](before-focus-native.png) | [After](after-focus-native.png) |
| Detail | [Before](before-detail-native.png) | [After](after-detail-native.png) |
| Context | [Before](before-context-native.png) | [After](after-context-native.png) |
| Whole lagoon | [Before](before-wide-native.png) | [After](after-wide-native.png) |
| Shared join | [Before](before-join-native.png) | [After](after-join-native.png) |
| Waterline | [Before](before-foot-native.png) | [After](after-foot-native.png) |

All 12 fresh images were actually inspected. The six paired camera positions and targets
also match the recorded 51 definitions; FOV equality was not independently measured.
Fresh before images are canonical V35/C26, not 51. The separately archived
[prior51 foot](prior51-foot-native.png) and [prior51 context](prior51-context-native.png)
were also inspected to judge progress against the immediate working base.
[Source clay](source53-equivalent-foot.png) is the previously rendered 52 exterior
whose geometry and normals exactly match saved 53; it is supporting evidence.

Compared with 51, 53 removes much of the crude stair-like foot and blends the lower
rock forms into the wall. Compared with canonical V35, the two revised sections have
more coherent horizontal structure and fewer disconnected-looking spikes. The
reference's angular, irregularly broken limestone is still not achieved. The next
study should address soft panels and the lengths/terminations of grooves before
propagating this treatment across the island. Greenish vertical waterline streaks
remain a separate water appearance defect.

## Technical evidence

- Fresh Blender process 14068 opened saved 53 clean, inspected exact, exported with untouched
  saved normals and reopened canonical 26 before closing. Source35 controls retained.
- Native24/Unreal process 8640 inspected the full canonical scene before importing two fresh
  versioned cliff meshes. Both were explicitly saved. No C++/Blueprint changes.
- All 564,824 triangles and referenced vertex coordinates match exactly after import.
  All 503,254 declared normal faces/1,509,762 corners match within 0.375980 degrees.
- Independent actual LOD0 topology recovery confirms 906 matching boundary edges,
  opposite winding across the shared join and a closed welded exterior union. Each
  individual chunk is intentionally open at that join; removed internal caps must
  not be reintroduced by old per-chunk validators.
- 314 finite first-hit contacts pass with maximum error 0.001843129 cm, including 24
  waterline, 24 lower-wall and 48 near the real shared boundary. Every hit belongs
  to the source-declared actor. All seven static landing/taxi/arch/turning sweeps are clear.
- All 822 plants and their native ground controls pass; all other world state is
  preserved after normalizing only the two temporary terrain mesh substitutions.
  Home 529 actors/1,697 packages and destination 41 actors remain exact.
- 16 static jetty contacts pass. `water_valid=false` in this editor check means this
  is not dynamic water/jetty, played arrival, motion, performance or headset evidence.

The full world was restored. Six trial packages were copied and SHA-verified into
53/native-packages, checked for external references, then removed through Unreal.
All 2,778 previous packages and the canonical map are exact. Unreal closed normally;
the close client's transport read error is checked against the actual exit log and
empty owners, not treated as a reason to resend. Source35/native24 controls, native
receipts and logs are preserved in raw.zip with a hash manifest.

Canonical V35/C26, source51/53, both launcher selectors and the seven unrelated edits
are preserved. Package foreground readiness remains unanswered; no boot retry or
selector change occurred. The full AAA goal remains active.
