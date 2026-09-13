# AAA-02 limestone massing iterations

These are intermediate art revisions, not AAA quality acceptance. Preserve the originals,
source manifests and failed/unfinished comparisons. References are not to scale.

## Revision 1

`scripts/game/new_island_massing.json`, `new_island_massing_geometry.py`, Blender MCP2228.
Source `artifacts/islands/island_02/massing-v001/DriftwoodCove_Massing.blend`, SHA256
`e2bb65cb27b3428bc4448a1c85e1287ee562b5bf8cd46c3434ec59de0141d473`.
17 manifold meshes / 64064 triangles / 32066 vertices. Source saved and reopened exactly;
four Workbench previews inspected. Maximum ridge elevation about185.51m. Original first
four shore-profile points are interpolated from the exact old angular mesh; the lagoon
floor remains the original geometry. This retains the hinge/support and deep route.

Native editor20156: pilot then full import PASS, source coordinate error0cm, new Massing_V1
namespace (25assets). Swapped only17 existing owned terrain bindings/tags, retained actor
identities/transforms and jetty. Before-map and previous bindings saved in
`D:/SeaplaneVR-Authoring/new-island/art-native/aaa02-replace-1/`.
16cliff contacts max0.001317cm; 23depth samples and4route sweeps PASS. Jetty source, pose,
16contacts, hinge support and barrel/seabed clearance PASS. 529home records and1697home
non-map package bytes unchanged.

Four actual matched native views inspected: aaa02-whole-island-1, offshore-approach-1,
inner-wall-1, jetty-float-height-1, all under art-native. Simple material/light deliberately
matches AAA-01 to isolate geometry. Better height, ridge variation and lagoon enclosure;
entrance faces look like large green ramps, bands read as continuous ribbons, faceting and
large smooth surfaces remain. The beach/water/canopy are still plainly unfinished.

Explicit save PASS at `art-native/aaa02-massing1-save-1`, map SHA256
`666859bc62748a113254d50d35e5e9fda942a2a4bb0eba30588b3e505799868c`.
Saved as a useful intermediate and rollback, not a visual stage pass. Clean close20156;
fresh reopen still pending at this record. No new flight/performance/package claim.

## Revision 2 source

`new_island_massing_v2.json` and `new_island_massing_geometry_v2.py` preserve V1 intact.
Raise entrance endcaps, bow them outward into rounded steep headlands and classify steep
ground faces as rock. Interrupt inner faces with irregular large joints/bed offsets;
these are massing fractures, not final detailed limestone. Host geometry checks found no
folded radial profiles. Blender MCP22492: 17manifold meshes /126272triangles, source
SHA256 `8a599c4ea098eea7d3989ef2d4b3afe0a2b3ab55c3210aef08524237fc474779`.
Saved/reopened clean, exact array readback; four source previews inspected. Headland form
is substantially better, inner faces now have breaks but still vertical columns/ribbons.
Geological relief needs further art; do not claim photo-real surfaces.

Next: fresh V1 native audit, import candidate into Massing_V2, preserve route/jetty, judge
matched native views and save only if it is a useful improvement. GAME-STATE owns progress.
