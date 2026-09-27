# Next environment work

Keep NI-D15: both islands, reference-led environment art; no flight testing.
Finish H216 delivery first if GAME-STATE says BUILDING. Do not launch a new owner
or edit Unreal Content/Config while the package build owns the project.

1. Compare current `home_water`, `small_beach` and both aerial views with the
   reference water/beach images. The compact-island beach has a conspicuous
   diagonal triangle in the shallow-water transition. Home outer shallow bands
   also show polygonal edges. Inspect the actual water, seabed and beach meshes
   and their materials before deciding whether each discontinuity is geometry,
   depth treatment, a material boundary or overlapping surfaces.
2. Author a continuous natural shore-to-seabed transition using the compact
   island's clear turquoise shallows and pale sand as the benchmark. Preserve
   its accepted cliff/arch silhouette, small lagoon and barrel jetty. Carry the
   successful treatment to the home lagoon. Review water-level and oblique views,
   including the moving water, without flight inputs.
3. The reconstructed home upper coast is more continuous, but its soil boundary
   still has small angular facets and its bedding is rather regular. Make local
   art corrections after the larger shoreline discontinuities. Source17/18 and
   their exact geometry arrays are the current basis. Avoid restarting the old
   536-point normal matching or bulk fitting all3785trees.93affected placements
   were corrected in H216; any new terrain change needs only affected roots.
4. Save/reopen Blender and native assets, review the actual result, keep static
   scenery contacts coherent, then package the accepted art increment. Record
   remaining limitations accurately. No full-AAA or headset acceptance inferred.

H216 sources01..16 and trial12 are studies, not delivery sources. Their failure
modes and observed fixes are in REVIEW.md. Source18 adds a native pose recipe to
the unchanged source17 meshes; existing tree geometry/materials remain separate
production assets. Export17 uses the two geometry17 arrays with saved component
frames and versioned FBX normals. Do not reimport a rejected trial.
