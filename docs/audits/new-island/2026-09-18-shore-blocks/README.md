# Shoreline scan placement trial — rejected

Continues `ab93cc2f147288f1c859e8f58a8d73282080669c`. AAA-04 remains active.
Tree replacement remains complete: 589 bulky originals replaced plus 233 retained,
822 improved plants total. This trial changed no original terrain or plant object.

## Decision and actual views

**Reject the placement layout.** Thirty small scanned rocks, in ten groups of three,
do not create a convincing broken limestone shore. In the actual Unreal inner view
they read as isolated pale specks; the smooth strip remains dominant. Outer pieces
are barely visible through the water, and the angular shelf remains. The overhead
view shows no meaningful improvement. Source clays independently show the sparse
placement and broad smooth backing; water occlusion is not a cure.

The fixed inner, outer and overhead Unreal captures were actually inspected. The
inner view was compared directly with the retained ShoreFoot02 baseline. Original
photo 1 and compact photo 6 were re-viewed: their stone/sand transitions and connected
rock feet remain missing here. No native map or new asset was saved for this trial.
The former saved ShoreFoot02 world was restored exactly, then canonical was restored.

![Rejected inner placement](native-inner.png)
![Rejected outer placement](native-outer.png)

## Source and reuse

`artifacts/islands/island_02/shore-blocks-v001/DriftwoodCove_ShoreBlocks.blend`
is preserved as the rejected trial source, SHA256
`1355529e5b77c86d6f36370f089252890ecc78e16a27332d542bad2af17c5969`.
Its 853 objects comprise the exact original 823 plus 30 new linked rock instances.
All 822 plants and terrain signatures survived save/reopen unchanged.

Existing guarded `SM_ShoreLedge_01` and `SM_ShoreBoulder_01` scans were reused from
`artifacts/environment/shore-rock-lightmaps-v4`, with their existing native assets in
`/Game/SeaplaneVR/Environment/ShoreRockLightmaps_V1`. Each has four LODs and complex
collision at LOD0. Local source provenance records identify the CC0 Poly Haven
`coast_rocks_05` and `boulder_01` sources; no new asset download or license inference.
Native transforms match the saved source placement list, and all original actors
match the saved map before and after removing the trial's added records.

Sampled source bases embed at least 0.0507 m; nearest axis distance is 39.64 m and
the recorded turning-square guard is 43.38 m. These are placement diagnostics, not
an exhaustive physical qualification. Native rock-contact, route and performance
tests were not run: the visual trial was rejected before retention. No played,
packaged, headset, performance or final AAA acceptance is implied.

The trial kept the existing source2 terrain depth atlas; the individual new rocks
were not encoded. A viable retained formation will also need geometry/optical-depth
coherence review, rather than assuming that the underlying-terrain atlas is sufficient.

## Execution and recovery

One owner at a time: Blender 14668 authored and rendered, then restored canonical
C26 and closed; Unreal 18816 performed serial official MCP inspection and placement.
The Blender author client timed out at 300 seconds, but its terminal source manifest
and subsequent readback proved successful save/reopen and clean parent restoration.
It was not retried. Rehashing the same linked plant geometry for every instance was
unnecessarily slow; use a per-mesh signature cache in future source checks.

Unreal RESTORE verified the whole ShoreFoot02 scene. Preview CLOSE verified canonical
and all package pins. Main CLOSE wrote `CLEAN_EDITOR_CLOSE_REQUESTED`; transport ended
with `httpx.ReadError` during shutdown. Terminal exit and empty process/listener
inventory confirm closure. No retry, live preview handle, Unreal, Blender, game,
8000 or 9876 owner remains. No C++ or Blueprint change. The seven unrelated edits,
saved native packages, source baselines and public package selectors remain exact.

The pre-existing `shore-detail-v001` name was discovered before mutation and left
untouched. This trial uses a distinct `shore-blocks-v001` scope. Its empty D-backed
native destination `ShoreBlocks_V1Trial` contains no retained package.

## Next action

Start from retained `shore-foot-v002` and `L_Island02ShoreFoot02`, not from this rejected
source. Author a much smaller number of connected shoreline formations on the same
short viewed strips: a few larger, partly emergent limestone masses with grouped
smaller stones at their bases. Survey their actual shelf contact and preserve the
arch, depth, turning and taxi envelopes, all 822 plants and original terrain. Avoid
regularly spaced three-piece rows, isolated tiny deep props, or opacity changes that
merely conceal the backing. Judge matched source clays and Unreal inner/outer views
before extension, then qualify contacts, routes and cost only for a viable layout.
If the continuous backing still dominates, correct that local form rather than
adding more barely visible props. The long cliff beds, bare rim/root defects,
beach/jetty/camp, lighting, optimization and current playable delivery remain open.
