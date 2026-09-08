# Forest floor and trunk contacts — 8 September 2026

The second native preview improves the forest floor: physical-scale scanned leaves
replace the stretched pale ridge texture, and the saved grove's pale root skirts blend
into the surrounding litter. This is a partial environment improvement, not AAA acceptance.

The scope is four existing plateau/ridge material slots and the trunk-role material on
the existing 64-crown HISM. No tree or terrain geometry, placement, collision, lighting,
foliage material, LOD policy, route, aircraft or runtime implementation changes are intended.

## Source and colour transfer

Blender MCP inspected the accepted LagoonReshape source without saving it. Fifteen
downward samples beneath the grove all hit `SM_NAV_RearRidge`; its native binding was
`MI_Rock_Island`. The earlier ground material only covered three plateau meshes.

[Forest Leaves 03](https://polyhaven.com/a/forest_leaves_03), photographed by Dimitrios
Savva and processed by Rob Tuytel, supplies the 2.3 m scan. The source is
[CC0](https://polyhaven.com/license); provider file sizes/MD5 and local SHA256 are retained.
Three 4K maps provide diffuse, OpenGL normal and packed AO/roughness/metalness. Two
Blender source previews compare leaf scale and the root-contact blend. Their plane is
preview geometry only and was never imported. Original terrain and crown sources remain intact.

Native material preparation encountered two recoverable API errors before scene changes:
the `CustomInput` constructor requires property assignment after construction, and
`PreSkinnedPosition` needs a vertex interpolator before pixel-shader use. Unassigned
partial material copies were inspected, checked for referencers, and replaced. Both final
materials compiled successfully; their assets were explicitly saved.

Native visual cycle 1 fixes stretching but makes the ground too pale. The imported
diffuse is logged as `TSF RGBA16`. Installed Unreal 5.8.2 `ImageCore.h` states that only
G8/BGRA8 use gamma-space settings, while 16/32-bit formats are treated as linear. The
Blender-loaded source, by contrast, is decoded from its sRGB colour space.

Blender MCP exports an 8-bit sRGB diffuse without a colour grade. An initial comparison
incorrectly compares Blender linear float pixels against encoded byte-image pixels;
the corrected comparison decodes the latter. All pixels then agree within maximum
0.002517 and mean 0.000328 linear error. Unreal reimports only the diffuse texture at
the same asset path. Native cycle 2 corrects the colour; it retains the same material
graph, normal/ARM maps, geometry and lighting. This format correction is not an additional
source art iteration. Source art is 2/3; native visual review is 2/3.

## Appearance and limits

Eight matched baseline views and both sets of eight candidate views were inspected:
pier, aerial, grove near/edge/distance/overhead, and plateau ground/overhead. The corrected
candidate has distinct leaf litter and integrated root skirts. Its brown substrate is
more natural than the former pale streaks and provides sharper close detail than the
earlier procedural plateau litter. Cliff faces and the pier view retain their prior appearance.

The broader forest still contains coarse crowns and plain trunks. Deep shade, exposed
cliff texture/joins, sparse ground vegetation and distant ground/canopy balance remain
unfinished. No continuous motion, headset, stereo, native 90 Hz, current combined package
or complete shore-to-flight journey acceptance is claimed by this work.

## Verification

Twelve 240-frame native CSV captures compare candidate/previous material assignments
in the order C/P/P/C/C/P at each of two held cameras. Each stage warms up for four seconds;
the analysis excludes five frames at each end. All runs complete and automatically
restore the candidate bindings, camera, editor settings and console variables.

| View | Candidate minus previous GPU median, three pairs | Whole candidate GPU median |
|---|---|---|
| Close grove | +0.1725 / +0.2959 / +0.14085 ms | 17.344–17.488 ms |
| Plateau ground | +0.26525 / −0.08090 / +0.07830 ms | 8.182–8.465 ms |

The base pass adds 0.151–0.185 ms at the grove and 0.054–0.067 ms at the plateau;
paired draw-call medians are unchanged. Whole-scene variation includes editor/UI effects.
These are RTX3070/D3D11/SM5 monoscopic editor measurements at screen percentage 100.
The grove's whole-scene cost still exceeds a native 90 Hz budget.

Unreal MCP explicitly saves the production map. Fresh editor 25876 verifies all 336 actor
observations, all HISM LOD policies, 1,271 Content package hashes, clean assets and the
three texture encoding settings. Three fresh images confirm the ground, root and aerial
appearance. The only changed pre-existing Content file is the map; all 1,264 other files
and six unrelated working-tree edits are preserved. Six new assets are in `ForestFloor_V1`.

Saved map SHA256: `a60cdfbe50a5a20456764d0e1a635f068260d0aac8f80992ee48c90faecd7d4a`.
Both owned Unreal editors exit normally, last at 13:34:17 Sydney. Blender source authoring
and encoding processes are explicitly stopped after completed outputs. No engine is left
open. Raw MCP results, source colour checks, captures, CSVs and retained helper versions
are in `evidence.zip`; `index.json` records every archived payload hash.

![Previous ridge floor and root skirts](before.png)
![Saved leaf litter and root contacts](saved-ground.png)
![Saved aerial view](saved-aerial.png)
