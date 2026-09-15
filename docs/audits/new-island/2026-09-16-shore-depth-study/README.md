# Shoreline depth comparison and exposed substrate

Progress within NI-AAA. The matching depth map is imported and technically qualified,
but it does not remove the pale straight-edged strip. The saved V31/c22 scene remains
exact; the repaired shoreline and its matching water copy are unbound study assets.

| View | Existing depth | Matching depth |
|---|---|---|
| Close east flank | [Old](old-flank.png) | [New](new-flank.png) |
| Beach toward entrance | [Old](old-beach.png) | [New](new-beach.png) |
| Whole island | [Old](old-aerial.png) | [New](new-aerial.png) |
| Home island, resolved textures | [Old repeated](old-home-warm.png) | [New](new-home.png) |

The [water-hidden flank](no-water-flank.png) still shows the pale strip. Native geometry
inspection found207 perfectly level rock-to-sand boundary edges, totalling27.98m, at
Z=-1.65m across sectors03/04. Rock and sand have different submerged colour responses.
This locates an actionable interface; it does not prove a single exclusive cause or
claim a completed visual remedy. Next improve that local transition, rather than
repeat depth/refraction adjustments for it.

The original [cold home baseline](old-home-cold.png) is not a reliable fully matched
asset comparison. Aircraft markings, float detail, branch bark and a small foreground
rock were visibly still loading. After restoring the old depth material, the repeated
home image shows resolved textures consistent with the new-depth image. No evident home
water change is visible beyond the time-dependent ripples. No pixel-exact or moving
equivalence is claimed.

## Verified scope

Controller `gates/mcp/aaa04-shore-depth-native-1`, sole Unreal PID21720, serial official
MCP. Fresh LIST/DESCRIBE and retained terrain/water inspection preceded all mutations.
No Blender launch, C++ edit, Blueprint edit or canonical recipe update occurred.

Three fresh packages were saved in `/Game/SeaplaneVR/Islands/Island02/ShoreDepth_V1`:
texture, parent material and material instance. The parent is an exact WaterV5 graph
copy with one existing optical sample's texture replaced. All graph connections,
code, outputs, material settings, texture settings and instance parameters checked
exact; material compilation returned no errors. The source is the complete verified
18-mesh optical raster from shore-cap-v002, image SHA256
`0b907e3bc8829f411287cdf5f2eb73f21a355db6179616911bcc290fa114132f`.

The same two qualified shore-cap meshes were applied with no re-import.48 shoreline
contacts,822 roots,7 route sweeps and16 static jetty contacts pass. Full-world comparison
permits only the two mesh references and the temporary shared-water material reference;
every other observed property and all pre-existing packages remain exact. Prepared
water assets were saved before the temporary scene substitutions.

The water-hidden diagnostic changes only the shared sea component's visibility and
derived render eligibility; all other fields compare exact. It was explicitly restored.
Read-only native extraction records13,084 low triangles, material assignments and actual
material graphs. `substrate-analysis.json` records the boundary locations and scope.
The cliff already has depth-dependent wetting/attenuation, so do not claim it lacks
underwater shading. The sand has a separate absorption/mineral treatment. Their local
transition and the regular boundary are the next visual targets.

The old water reference was restored before the existing shore-cap RESTORE reloaded the
saved map. Exact full-world/map/root restoration passed. Map SHA256 stays
`a3c1ad55fd0914cd5820b3b9a141172c49115e525321dcb6b3030d9a06c7283e`.
Unreal wrote CLEAN_EDITOR_CLOSE_REQUESTED then exited normally. The closing connection
produced the expected client ReadError; the receipt, normal exit log and fresh empty
editor/8000/9876 listener inventory establish closure. No forced termination was used.

## Continue from this result

Use qualified shore-cap-v002 plus ShoreDepth_V1 in the next bounded native/source
comparison. Keep above-water cliff appearance and all plants intact while creating a
coherent submerged rock/sediment transition. Derive any material treatment from the
actual retained graphs and review it with water present and absent. If reshaping the
flat sediment boundary, author source geometry through Blender MCP and update derived
depth accordingly. Do not confuse this new lowered rock/sand interface with the earlier
resolved sand/seabed material-binding seam.

The water-depth copy is correct for this trial and should accompany it in future work.
It is not a standalone art finish or canonical WaterV6 integration. Full terrain/canopy/
water integration, broader geology/shore refinement, jetty/camp finish, motion/performance,
current package, played arrival and user visual review remain required by NI-AAA.

All10 actual PNGs were inspected. Sources, private helpers, copied native assets and
this evidence are scoped in the checkpoint manifest. `raw.zip` retains the transport,
executed helper versions, native results/world snapshots, graphs, geometry and closure
receipts. Unrelated dirty files and the public package remain untouched.
