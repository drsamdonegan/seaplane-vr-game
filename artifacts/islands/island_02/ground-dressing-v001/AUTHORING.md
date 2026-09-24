# Coastal ground dressing — working revision 1

Continue from the map and hashes in study-manifest.json. NI-AAA remains active.
The parent is RootContact01, with all 571 parent actors retained. The saved study has
580 actors: five grass and four pebble HISM groups. All new components are NoCollision.

Blender source is DriftwoodCove_GroundDressing.blend. source-manifest.json pins the
final saved/reopened source, 6,105 scene objects. Original 823 mesh/pose signatures and
231 root modifiers are unchanged. placements-retained.json is authoritative for the
5,282 new instances: 4,606 canopy grass, 283 back-beach grass, 393 pebbles. Initial
placements.json and source-manifest-initial.json retain the pre-review recipe/evidence;
that initial source file was replaced by this task's final synchronized source.

The five grass meshes, their four LODs and textures reuse the already imported
Poly Haven grass_medium_02 source. No shared or home-island assets were edited.
Four small flattened asymmetrical pebbles are authored geometry, 168 triangles each.
The scatter is deterministic seed 190926, ray-fitted to accepted terrain with normal
alignment and burial. Canopy grass requires high ground and shallow slopes; beach
details require dry sand above 1.05m and keep the central |X| <=7m approach strip clear.
It is sparse supporting detail, not final scanned hero-rock quality.

Run source.py inspect then author through official Blender MCP in a fresh versioned
destination. The author function requires the exact root-contact-v001 parent and refuses
to overwrite a source. sync-source.py applies the visually reviewed art scales and
verifies original geometry once per shared mesh, all original poses, root modifiers,
and every retained dressing scale after save/reopen. Native materials are runtime art
settings; the Blender surface preview is approximate, not shader parity.

Native serial MCP route: ART_ROCK_PATCH_GROUND_DRESSING1_. OPEN loads the exact parent,
INSPECT validates reused assets, PREPARE imports only new pebble meshes/material,
APPLY creates nine groups, REFINE adds a local grass material, SCALE_GRASS applies the
retained scale/material corrections. Original grass was visually too small: canopy
scale multiplier 2.4, beach multiplier 3.0. Local alpha cutoff .28, source colour value
.75 and LOD distance scale .4 retain thin blades. Original world remains exact.
Initial white stone colour and an overly dark trial were superseded; the final graph
is pinned in native-art-refinement.json. No lighting/water/cliff material changes.

SAVE explicitly saves and reopens the new map. The first check discovered only the
nine newly spawned inert editor BillboardComponent suffixes changing from _6 to _1;
INSPECT_SAVE and COMPLETE_SAVE verified all runtime data and original actors exactly.
The retained SAVE implementation now normalizes only those new verified editor-only
billboard names; it never normalizes original actors or HISM data. Save/compile succeeded.

Measured canopy editor A/B: baseline median GPU 14.0951ms, dressing 14.2666ms (+.1715ms),
671/662 measured frames. Draw calls 683/705. This is a short monoscopic comparison,
not a statistical equivalence study, packaged budget or VR/90Hz acceptance.
44 actual beach-camera frames were captured and inspected at frames20/43. WebP stores
43 frames because two identical hold frames coalesce; decoded pixels and combined
captured durations are exact. Motion has ~3fps sampling, no interpolation.

Unreal PID2000 restored parent then canonical and closed. Final Blender PID11668
restored the source parent and stopped the official MCP service. First source owner
was PID24300. Both owners/listeners are empty in owners-final.json. Blender's wm.quit
operator is blocked and this build lacks bpy.app.quit; use the official MCP server
stop method after clean parent restoration, as source.py quit_now does.

Next: weathered wood/barrels and a restrained beach camp composition, then integrated
arrival/taxi/shore review and current playable delivery. Avoid repeating finished root
repair, generic tree replacement or another small grass-only proof pass. Current
ground transitions, back-beach lighting and pebble hero detail are not final AAA.
Public launchers still use lagoon-ripples1-1; this study has not been packaged/promoted.
