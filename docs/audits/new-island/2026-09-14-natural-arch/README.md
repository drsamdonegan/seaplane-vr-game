# Natural arch: V21 checkpoint

The compact island remains an enclosed lagoon reached through a roofed rock entrance.
V21 makes the seaward arch face more upright while retaining its substantial roof,
underwater bed and navigable passage. Matched Unreal entrance, aerial and passage views
support retaining this incremental massing change. It is not final AAA acceptance.

Dry vertex bounds are approximately260.37x258.41m (V15:260.37x253.98m). The upper arch
projects4.44m farther seaward; the existing shore, lagoon, jetty and aircraft dimensions
remain unchanged. The references guide composition and character, not scale.

## Retained source

- V21 terrain: `56c144fc1403f2eff7d224dc89f173ed495d2d601dcf89e135fdd8152b680010`.
- Canopy-v011: `bac61a227d244f34cf32f7dc77a3e2d435bd57c2e883eeeb5005b994ba747449`.
- Saved map: `945bc4050f048257a60d2ee830c30d985f54187f59c34eecc897d6b34d0556e6`.
- Eighteen manifold source solids,1162608triangles. Only16444arch vertices change,
  maximum11.88104248m. All X/Z coordinates and every vertex below4m remain exact V15.
  All17other meshes and actual shared endpoint vertices remain exact.
- All822plants retained;42translate and780keep their poses. Ten translate locally in XY.
  Tree438 required a measured6m/2.7m relocation to meet spacing and root support. Source
  slope, height, spacing, protected-prism and footprint criteria remain unchanged;
  maximum footprint relief.599807739m against the existing.6m limit.

The smooth broad deformation replaces V20's narrow joint/erosion deformation on coarse
crown faces. Source studies revealed that an angular fade did not pin all vertices in
the curved end profiles. V21 anchors actual coordinates shared with the adjacent cliffs
and fades the change over12m. The source audit now explicitly checks those shared vertices.

## Rejected trials and recovered operations

V16 produced visible spikes. V17's Boolean rebuild failed manifold triangulation. V18
changed submerged surfaces up2.33m; V19 still changed them.1344m. Neither was imported.
V20 passed clearance and native checks but actual images exposed jagged edges and broad
stretched crown fans. It was rejected. The unchanged saved V15 map was reloaded through
Unreal MCP and all822plants/home preservation verified. V20 assets remain unassigned.

V20 canopy APPLY-1 checked asynchronous HISM bounds too early and restored old poses with
no restoration errors. APPLY-2 caught double-precision quaternion/scale normalization:
locations were exact; maximum errors were3.89e-16/2.22e-15. Read-only comparison established
this. Metadata and locations stay exact; only dimensionless roundoff below1e-12 is allowed.
APPLY-3 then a separate full CHECK passed. V21 uses this two-call update/check sequence;
the original root, bounds and spatial-query verifier is unchanged.

V21 REPLACE-1 assigned the geometry before a missing trace-hash recipe field stopped the
contact check. The generated trace file was hash-verified and its metadata pinned; the
subsequent full CHECK passed. REPLACE was not repeated against already-swapped actors.
A preflight guard now rejects absent/mismatched trace provenance before future swaps.

V21 canopy's first two attempts stopped before saving at tree438. A6,561point diagnostic
found nearby support constrained by other trees; the explicit reviewed relocation then
passed all original criteria. Exact failed helpers and diagnostic receipts are archived.

One V20 screenshot request during shader compilation produced no PNG. Its receipt remains;
the successful second entrance request supplied the actual reviewed image.

## Evidence and remaining work

`raw.zip` preserves source trials/studies, native operations, rollback, editor logs,
fresh audit, moving camera captures and executed helpers. `archive-verification.json`
records ZIP CRC/hash checks; `checkpoint-files.json` pins source/native/helper bytes.
The arch passage image is a camera view, not evidence of a played taxi.

Fresh-editor audit20604 passed with the identical saved map hash. The41.3972239second
camera review produced59native PNGs and2651camera samples, with empty restoration errors
and dirty-package lists. Frames000/029/058 were inspected; separate STATUS/CANCEL calls
reported inactive. The editor then closed cleanly and host inspection verified its exit.

[Retained entrance](entrance-retained.png), [compact island](compact-island.png),
[lagoon from the arch](lagoon-from-arch.png). Rejected V20 comparisons are labelled
`entrance-rejected.png` and `island-rejected.png`; `arch-passage.png` is its historical view.

Current checks cover18source-matching native meshes,105terrain contacts,19depth samples,
7clear route sweeps,16jetty contacts and822native plant roots/bounds/spatial queries.
All529home actor records and1697protected packages remain unchanged. Surface_V3,
Lagoon_V1 and Water_V4 remain selected. No C++ or Blueprint change was needed.

Existing D3D11 CustomDepthWorldUnits shader errors, collision-export and CPU-access
warnings remain in the logs. Desktop mono images do not establish a clean engine log,
headset performance, stereo quality or a current played/package delivery.

The arch still has coarse regular bedding and a plain underside; its crown and adjacent
coast need finer material/geometry transitions. Most canopy remains coarse, shore/jetty/
camp are unfinished, and water boundaries/shadows remain visible. Keep the full NI-AAA
goal active. Next address the most visible close-range arch geology, preserving actual
shared seams, the exact underwater bed and the full16x8m taxi corridor. Before expanding
natural trees, correct the cost harness's HISM refresh in both conditions/restoration.

Versioned source directories use hash-verified junctions to D storage, retaining their
original repository paths and bytes. Their receipts record safe duplicate removal.
