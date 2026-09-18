# Local limestone feet — working revision 3

2026-09-18. Continued `d483023aeb295dbcec4fdc6c324846df6258a5f3`; classification **PROGRESS**.
The 589 bulky original trees are already replaced; all 822 improved plants are preserved.
NI-AAA remains active. This is a retained shape study, not final visual approval or a new playable package.

## Visual outcome and next action

Larger scanned-rock groups were rejected: they still looked like separate tips attached to the smooth backing.
The next trial changed two bounded strips of the continuous terrain into six irregular limestone feet.
The actual inner waterline views now show connected forms that interrupt that strip. Outer improvement is smaller.
Original photo 1 and compact-arch photo 6 informed the reviews; references were not treated as dimensions.

**SF3-V1 remains open:** the new feet have conspicuous triangular facets, visible in source clay and native inner/foot views.
Start from saved source3/map03 and refine the local surface and tessellation before adding more shoreline props.
Inspect the most rotated faces, preserve the silhouette gains and the rest of the scene, then compare matched clay and actual
inner/outer/foot views. Do not repeat either rejected scatter layout, freeze crude geometry, or weaken the 8-degree normal gate.
SF3-V2: plain exterior/deeper angular shelf. N70-V1: long repeated beds/coarse lips. N70-V3: local root-footprint defects among
the 233 retained plants. Beach, jetty/camp finish, lighting, motion, cost and current packaged delivery remain unfinished.

![Working inner shoreline](aaa04-shore3-water-inner.png)
![Close foot, with unresolved facets](water-foot.png)
![Saved and reopened lagoon](reopened-overhead.png)

## Rejected grouped scans

`shore-blocks-v002/DriftwoodCove_ShoreBlocks.blend`, SHA256
`369c0f6286e12371600f4634ef7ec9f86a4b6997a605d15bb8e6c3747f77e6c1`, 333,203,723 bytes.
Four formations, 28 reused scan pieces, 14 emergent; maximum top 2.0935 m. Original 823 source objects and all 822 plants exact.
56 native source-contact probes pass, max error 0.001296189 cm: transform mismatch did not explain the weak visual result.
Two clays and three actual native views were inspected. Complete saved02 and canonical worlds restored; no native package or map saved.
The per-mesh signature cache reduced author time to 34.9 seconds; the prior unchanged timeout path was not repeated.

## Retained source and native persistence

- Source: `artifacts/islands/island_02/shore-foot-v003/DriftwoodCove_ShoreFoot.blend`.
- Source SHA256: `fe170b9b81e88054bbe2e5c2ef81e037b2f4bfcedb9fd75ce1f54d95524b5df7`; 329,595,174 bytes, saved and reopened.
- Native working map: `/Game/SeaplaneVR/Islands/Island02/ShoreFoot_V3Trial/L_Island02ShoreFoot03`.
- Map SHA256: `f392cf67b87520ca228ed90056957bc11973484f48c9943008ded10037660190`.
- Nine new packages: terrain mesh, four unused importer materials, three copied water assets and the working map.
  The terrain continues to use the prior assigned materials. `study-manifest.json` lists every package hash.

7,240 vertices moved laterally, 15,384 affected triangles, maximum projection 2.779835 m. No topology/count, UV, material role,
vertex elevation or plant change. Local support is -9 to +7 m. Positions above +7 m stay exact; 452 crossing faces can have
changed corner normals, so the author manifest's `upper_cliffs_above7m_exact` shorthand must not be read as whole-face identity.
Minimum changed area 0.0015902 m2; affected area ratios 0.54038..2.70032. Face rotations: median 9.4305 degrees,
max 85.3980 degrees, 336 above 45 and two above 70; no reversed tested face. No exhaustive self-intersection claim.
Corner normals rotate with each changed face while preserving the prior maximum 8-degree deviation; unaffected-face normals exact.

All 1,625,076 native triangles match source positions/material roles; all 4,875,228 corner UVs match after the expected V flip.
Maximum normal error 0.3862944 degrees. 30 native contacts pass (27 hits, three clear arch controls), max 0.000378599 cm error.
19 sampled depths and seven static route sweeps are clear. These are sampled controls, not a played flight or headset result.
The saved map changes only the terrain mesh binding and declared water material bindings. Whole-world Save As/reopen matches;
an independent saved-map helper opens it again and produces inspected overhead and foot images in the same editor process.
This is not a cold-restart or packaged persistence test.

## Matching optical depth and home review

1024 R8, 500 m square, 48.828125 cm pixels. Atlas SHA256
`1ad94c0e33ce147f2b5755cfa545e8f6d0c00fc603e7953ef6590c288a31ac7c`.
1,087 changed R8 pixels, all within the two authored patches plus the 3 m filter margin.
The largest filtered depth transition is 42.6109 m near native [105.713,151.689] m. Diagnostic rays show that the sample moves
inside projected rock: the new exposed top is above water and the negative-facing bottom is below. It does not establish
42 m of new usable water depth. This raster diagnostic is not an exhaustive solid or optical proof. The first diagnostic's
reflected-Y winding label was corrected; both attempts remain in the controls archive.

Only the copied texture sample differs from source2's water graph; parameters, waves, settings and home branch are exact.
The three copied assets save; project-material compile errors are empty. The separately logged existing engine
CustomDepthWorldUnits D3D11 SM5 X8000 diagnostic is not represented as a clean engine compile.
Inner, outer, foot, overhead and home water views were actually inspected, alongside the before-water home control.
No evident new water regression or home atlas spill. Home images are not pixel-identical: aircraft and branch material
readiness differs. Whole-world and package checks independently establish preservation. Water does not resolve source faceting.

## Ownership, preservation and evidence

Blender18680 -> Unreal17672 (rejected groups) -> Blender5948 -> Unreal5796 (source3) were serial sole owners.
Blender sessions restored canonical C26; Unreal sessions restored the complete canonical world. All are now closed and fresh
inventory has no authoring/game process or 8000/9876 listener. Shutdown transport ReadError, if present, is resolved by the
terminal close receipt and empty owner inventory; no duplicate close call.
Original sources, canonical map, source1 five packages, saved70 six packages, source2 nine packages, public selectors and
the seven unrelated tracked edits remain exact. New large sources/assets, controls and this audit are D-backed.
Public package remains `lagoon-ripples1-1`; no production promotion, cook, played arrival, cost or current headset claim.

`manifest.json` inventories scoped artifacts and hash-verified `raw.zip`, which contains all four control directories,
native review/contact/route/material/save receipts and editor-close receipts. Source/config/replay helpers and comparison
arrays are retained beside both source files. The scoped commit preserves these and updates GAME-STATE in place.
