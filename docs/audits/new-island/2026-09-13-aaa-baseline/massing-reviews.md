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

V1 fresh audit PASS16948, identical saved hash. V2 full native import PASS17meshes, coordinate
error0cm. Replaced17existing terrain bindings;16cliff controls max0.000804cm,23depth samples,
4route sweeps, jetty support/contact checks PASS. Four matched actual native views inspected.
Rounded entrance is a useful improvement; column-like walls and long ledges remain unfinished.
V2 saved at art-native/aaa02-v2-save-1, map SHA256
`f8c551f80f0ffd33a4463bae638929629dad27a5f1924f6a3b613d29feff0583`.
The V1 before-map is retained in art-native/aaa02-v2-replace-1.

## First limestone surface prototype

Read-only native material inspection `aaa03-material-survey-1` preceded copies. Reused the
existing world-space CliffMaterialCost_V1 cliff and plateau instances through two island-only
copies in `/Game/SeaplaneVR/Islands/Island02/Surface_V1`, then32component material overrides
on16sectors. Existing parents/textures/home bindings untouched. No aircraft/water/light changes.
Recorded graph costs1800/1982pixel instructions and9/12samplers are shader statistics, not
runtime or headset performance measurements. This material is a prototype, not an optimized
AAA delivery.

Three actual matched native views inspected (aaa03-whole-island-1, inner-wall-1,
jetty-float-height-1): limestone surface reads, but repetitive horizontal lines, column-like
geometry and brown/speckled bare ridge remain. Clear lagoon water, canopy and shore detail
are still missing. Next substantive art pass must repair geology/relief, not just tint it.

Explicit `aaa03-surface-save-1` PASS32bindings, complete terrain/jetty/protection checks;
map SHA256 `a1a8f5f304aa504ffce4f048e6f45561168fc9c63b39067c316d6f71cefeb170`.
Editor16948 clean closed. Fresh combined reopen23004 PASS (`aaa03-surface-fresh-1`), identical
map hash and32bindings, geometry/contact/protection checks retained. Two fresh actual views
inspected: whole island and inner wall. Clean close23004 requested after verification.

Capture log reported an Unreal engine diagnostic material compile failure:
`/Engine/BufferVisualization/CustomDepthWorldUnits`, PCD3D_SM5 FDebugViewModePS, D3D11 X8000
uninitialized temporary-register bytecode. It is the only material path in the failed-compile
messages; no island material compile failure reported. Lit captures were inspected normally.
This is not a zero-warning log or an engine/compiler fix. Preserve the log with evidence.

## Next geology investigation

The project already contains CC0 Poly Haven `cliff_side` data with local provenance and
displacement SHA256 `5862340f3ac119c715e857ad858aaf2cdc10b7a8c4573c62ccb127c0e84a10d4`.
`scripts/game/author_cliff_bedding.py` demonstrates bounded source-face replacement and
sampling that field; it belongs to the old home work and must not be run unchanged on home.
Use a new island-only revision if adapting it. Replace regular ribbons/columns with irregular
sedimentary relief, ledges and weathered breaks at three scales. Preserve real source/native
collision and exact shore/jetty supports. Verify geometry in actual views before declaring a
stage pass. The wooded rim remains a critical later stage, not optional dressing.
