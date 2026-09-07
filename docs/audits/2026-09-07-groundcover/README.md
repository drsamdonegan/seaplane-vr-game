# Low grass source preparation

Five grass clumps are authored and saved through Blender MCP. They are ready for native
import and visual evaluation; **no Unreal grass assets or placements exist yet**. This work
advanced while the separate controls task retained the serial Unreal test/cook/GPU slot.
EF11 shore rock placement remains the first native environment action on that handoff.
The full AAA environment and PSVR2 acceptance remain open.

## Source and geometry

[Grass Medium 02](https://polyhaven.com/a/grass_medium_02), Rico Cilliers,
[CC0](https://polyhaven.com/license). The complete 2K Blender source, declared dependencies
and publisher DirectX normal EXR are pinned by published MD5/length and local SHA-256.
Files are retained under `artifacts/environment/polyhaven-source/grass_medium_02`.

The file includes five individual static clumps plus a geometry-node scatter demonstration.
This derivative uses the five static clumps, whose original heights are 15.7–40.3 cm. It does
not evaluate or import the demonstration sphere/scatter. Four LODs retain whole connected
blades, original blade geometry, source UV coordinates and source corner-normal directions.
A deterministic hash thins the distant LODs while retaining silhouette extrema.

| Variant | Source blades | LOD0 | LOD1 | LOD2 | LOD3 |
|---|---:|---:|---:|---:|---:|
| A |18|714|560|478|330|
| B |46|1760|1232|717|355|
| C |27|1215|874|487|200|
| D |55|2489|1568|921|558|
| E |45|1664|767|531|417|

The authoring file is `artifacts/environment/groundcover-v1/ShoreGrass.blend`, accompanied by
20 FBX exports. Blender explicitly saved/reopened the file and checked every LOD triangle
count. Original source bytes are unchanged. Surviving UV coordinates match exactly;
reconstructed custom normals have a maximum component difference of 0.00336 from source
(variant B). This is recorded, not a claim of bit-identical normal storage.

An independent binary FBX check verifies all 20 exports: triangle counts, centimetre units,
one UV channel, one source material role, finite unit normals and source bounds within
0.000002 cm. These checks do not prove native tangents, masked edges, LOD transitions or
stereo quality.

## Material and visual evidence

The source shader contains a nested group. Its active defaults include a Value multiplier
0.49999991, specular IOR level 0.28102189, IOR 1.45 and translucency 0.30. Dead Amount and
Wetness are both zero. Native material construction must account for these values and the
inspected links; directly wiring the diffuse texture omits the source's brightness adjustment.
Unreal foliage shading is not mathematically identical to the Blender translucent shader, so
matching source parameters will still require native visual review.

`source-contact-sheet.png` is an unedited, CPU-only Blender render of the five LOD0 assets,
left to right A–E. A temporary neutral floor, camera and soft light were discarded by reopening
the saved source immediately after rendering. Four CPU threads, 48 samples, AgX, no GPU use.
The image shows distinct sparse clumps and intact narrow blades without visible rectangular
atlas patches. This is **source inspection only**, not an Unreal environment or VR visual pass.
No native visual cycle is consumed; no source correction followed this first source preview.

## MCP and failures retained

Owned Blender process 42656 was inspected before loading source, then exited after source
reopen and preview restoration. The first call arrived before the addon listened; reconnecting
to the same live process succeeded. Two inspection calls found that Blender 5.2 modifiers no
longer expose their geometry inputs through modifier IDProperties. A diagnostic also proved
`GeometryNodesInterfaceInputs` is not iterable. The final inspection uses its RNA property
inventory. Returned interface objects were recorded by name; they are not a numeric override
readback. The scatter's group-interface default density 90 is separately recorded. Individual
static clumps have no modifiers, so no uninspected scatter setting enters these exports.

Raw requests/replies, API diagnosis, source/material inspection, render settings and export
checks are in `source-evidence.zip` with per-file hashes. No C++ changes, native build,
unchanged runtime suite or package claim applies to this source-only step. Prior parked
pine/other experiment caps remain closed.

## Next

EF11 rock placement is now saved in G214a1d5b; its fresh reopen waits for the controls cook.
`import_groundcover.py` and `place_groundcover.py` are prepared and Python syntax-checked,
but **unexecuted in Unreal**. Their fixed `groundcover_assets` and `groundcover_scene` MCP
wrappers were added without changing existing tool bodies. The asset recipe preserves the
inspected source Value/IOR settings and adds a35–45m per-instance alpha fade. The placement
recipe proposes at most590 clumps in eight irregular patches, split among five HISM groups,
with0.85–1.3 scale variation. It resolves all ground roots and rock exclusions before spawning,
uses the existing verified HISM construction order, disables plant collision, reads every
generated pose back with float-instance tolerances and retains full existing-world observations.
These are intended controls, not passed native evidence. Native grass visual cycles stay0/3.

After the controls task explicitly returns the native slot, complete EF11 fresh AUDIT first.
Then import the grass with source-aware
masked foliage shading and explicit LODs, inspect the existing HISM Blueprint, and place
small deterministic groups around the new rocks and existing tree roots. Use actual ground
queries, preserve the clear dock approach, disable plant collision and inspect the native
close/player-height view, distant transition and fresh persistence before acceptance.
