# Fractured coastal shelf — AAA71 retained source/native trial

**AAA71 — fractured submerged limestone authored and fresh-verified; not yet delivered.**
Previous e3b6d750 was PROGRESS. CoastShelf03 replaces the smooth shelf02 relief with
irregular connected blocks, deep joints and pockets. Same46,800vertices/92,160triangles,
XY/topology and inner/outer boundary as02;42,147heights changed, maximum raise1.546m,
lower14.276m. Highest point-1.6m; sampled centre entrance vertices stay-46m.
Accepted above-water terrain source remains exact. This is source/vertical-ray scope,
not a full aircraft-volume or played-route clearance pass.
Blender22840 saved/reopened03 source08baf64b…; native4752 exact imported positions,
normal error.377424deg/UV1.91e-6;72complex traces max error.004834cm.
Existing LagoonShore01 limestone and retained ClearShelf04 water are used unchanged.
Actual west/coast views and3sampled motion frames show substantially better broken
rock sections through turquoise water. Aerial lagoon intact. East retains a strong
continuous teal band. Oblique entrance still has a bright shelf patch and abrupt edge.
Water-hidden entrance keeps the bright patch; hiding shelf03 then removes it.
Thus the patch exists on the new shelf's lit surface; water is not necessary for it.
This does NOT identify the exact lighting/material cause or explain the oblique boundary.
8stills viewed,50native motion frames retained/005,025,047viewed. Capture client
reported session-cleanup202 after successful motion restoration; subsequent MCP worked.
ABAB600frames each compares original water+shelf hidden against03+ClearShelf04:
GPU medians10.491/10.622/10.506/10.608ms; p9512.381/12.514/12.367/12.466ms.
About.1ms median candidate overhead at this one mono camera,2additional draw calls.
First baseline includes a760.868ms frame/743.537ms GPU outlier; raw rows retained.
No VR90, whole-scene or gameplay performance acceptance.
2new packages (mesh and unused FBX material) saved/fresh-verified by23872, exact hashes.
Original594actor world/map restored.482unique protected files/501pin rows,31external
files and2selectors exact. Both native owners and Blender closed. Both launchers remain
AAA66 new-island-canopy-1. Jetty18.5m/82uneven split boards remains delivered.
**Next:** keep03 as the working shelf. At the retained oblique entrance camera, locate
the bright patch on the actual mesh; refine its exposed cap/depth and local shading
only after that inspection. Separately diagnose the abrupt entrance water transition
with03 and current ClearShelf04, preserving the transparent rock read elsewhere.
Do not repeat the earlier whole-water darkening controls or rebuild the accepted cliffs.
Then integrate/review the coast with the lagoon, beach and canopy; save/fresh/package
when coherent. Current trial is unassigned, no production map save or new package.
Read coast-fracture-v001/AUTHORING.md and
[review/evidence](../audits/new-island/2026-09-21-coast-fracture/README.md).
NI-V56-BED-01/NI-V56-CANOPY-01 and full NI-AAA remain OPEN/ACTIVE. PROGRESS, no blocker.

## Reproduction and limits

Source authoring used official Blender Lab MCP; native import/preview used serial
Unreal MCP. One GPU owner at a time. No C++, Blueprint or new shader changes.
Source03 and FBX are versioned new assets; source02 and accepted ShorelineForm01
remain rollback. Do not rerun prepare.py, prepare-source.py or author() over them.
Source uses irregular8.5m Voronoi rock domains,1-4m joints and deeper pockets, tapered
to the preserved shelf boundaries. The outer edge remains-46m. A profile corridor
is not a substitute for the aircraft's full moving collision volume.

Native03 uses existing MI_LagoonShore01, not the unused imported Island02_rock asset.
No new water graph: ClearShelf04 is inherited unchanged from AAA70, with original
production bathymetry. All retained water graphs/parents were compared on each verify.
IMPORT is one-shot; future owners INSPECT original world before APPLY. Restore before
CLOSE; diagnostic visibility and console overrides must be restored explicitly first.
Raw capture records identify the selected mesh even for diagnostic captures with that
mesh hidden. Use preceding SHELF_HIDE/WATER_HIDE receipts and image manifest flags.

Native motion is a finite editor camera move, not a flown or taxied aircraft. The
50raw frames are retained; only005/025/047 were actually inspected. Timing's baseline
keeps the trial actor present but hidden; it compares rendering, not collision/gameplay
cost or a packaged build.600frames per phase, same camera; raw baseline hitch retained.

The new coastal rock forms are progress, not final reference matching. The bright
entrance patch is geometry-lit even without sea rendering. Native debug only hides
visibility, then restores exact tracked component properties. Do not infer that the
whole entrance boundary is fixed or solely caused by shelf geometry. Above-water
cliffs are user-accepted and unchanged. All trees/beach/water integration, actual
arrival/taxi/escape, broad performance and final user visual refinement remain open.

Unreal logs retain the existing D3D11 CustomDepthWorldUnits debug-material compile
error during screenshots. No new shader was authored. Fresh MCP session discovery
recovered stale-session messages; logs and failure locations are retained.
