# Continue both-island environment art

NI-D15: no flight tests or pilot tuning. Judge the landscapes against the archived
references at useful waterline, beach and aerial scales.

H215 repairs shading at 536 shared points between the older wooded plateau and the
finer home coast. Do not repeat that normal matching, the completed root-fitting
campaign or the rejected offshore water optics trials.

The next visible home-coast gap is its upper structure: rounded, inflated lobes
above the stratified lower cliff, with thin dark creases and abrupt soil edges.
Start from `persisted-root_outer_wide.png`, `final-rim_top.png` and the delivered
coast view. Inspect the actual source geometry and component coverage before
editing. Aim for irregular fractured limestone ledges that continue the lower
strata and support the wooded rim. Avoid blanket smoothing or covering the seam
with loose slabs. Keep the accepted lagoon walls and canopy composition.

The current repair changes `NavRuntime_SM_NAV_Plateau_R` and
`HomeEastGeology03_render` only. Their final meshes are
`HomeRimJoin_Plateau_02` and `HomeRimJoin_Coast_02` under
`/Game/SeaplaneVR/Islands/HomeRimJoin_V1/`. Existing collision meshes retain the
prior geometry. Use `inspection.json`, `world-after.json.gz` and `views.json`
to recover the exact component identities, transforms and review cameras.
The most visible close defect in `root_outer_wide` is near world centimetres
`[25250, -14526, 2468]`; its broad coast context is `rim_coast`. Do not infer that
all remaining dark creases are shading faults: inspect geometry and surface
coverage, since H215 already matches the shared normals.

After that, inspect both islands' beach-to-water transitions in fresh waterline
views. The compact beach view still shows an angular boundary beside the jetty;
the home beach also needs a natural transition. Establish which surface or
material owns each visible edge before changing it. Keep the broader turquoise
depth progression and flowing, subdued cliff light.

Preserve H211/H212 offshore geometry joins, H210 exterior waves, the current
canopy and far crowns, H213/H214 root controls, usable shore layouts and compact
arch/jetty. Existing query/physical surfaces are unchanged by H215. New geometry
work should keep collision coherent, without restarting flight tests.

Use versioned Blender source through Blender MCP and serial Unreal MCP. Compare
fresh native views, save/reopen changed assets, then review the actual packaged
environment. Keep GAME-STATE current with owners, exact next action and remaining
visual defects. A delivery increment does not mean the whole AAA goal is accepted.
