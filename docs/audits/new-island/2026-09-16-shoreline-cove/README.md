# A smaller beach pocket and connected rock shoreline

The qualified candidate removes much of the level pale bank around the lagoon, bringing
the side cliffs through the water and preserving an asymmetric beach beside the jetty.
All 822 approved plants and their transforms remain unchanged. This is **visual progress
toward NI-AAA**, with movement, material cost and canonical integration still to do.
The saved production scene was restored exactly after comparison.

The design follows compact references 1 and 6: an intimate beach surrounded by rock
meeting the water. Reference dimensions were not copied. The actual arch and jetty
dimensions, protected beach attachment and flight/taxi layout remain intact.

## Matched views

| Saved baseline | Qualified shore + matching depth + V2 blend |
|---|---|
| ![Baseline lagoon](before-wide.png) | ![Smaller beach pocket](blend2-wide.png) |
| ![Baseline flank](before-flank.png) | ![Continuous rock-water contact](blend2-flank.png) |
| ![Restored baseline aerial](restored-aerial.png) | ![Qualified aerial](blend2-aerial.png) |
| ![Restored baseline beach](restored-beach.png) | ![Qualified beach](blend2-beach.png) |

These are actual Unreal D3D11 SM5 captures at matching camera definitions, not generated
concept images. Water animation varies between captures. The complete 18-image review,
camera definitions, source paths and hashes are in [visual-review.json](visual-review.json).

## Two material problems were corrected during review

Lowering the shore exposed angular substrate transitions in the first close view.
Hiding the water showed those patches directly on the terrain. Extending the existing
shared mineral blend removed them, but the first broad field also put a repeated texture
across the centre of the lagoon. That version is preserved as rejected evidence.

| Geometry with old blend | First broad blend | Qualified shore-following blend |
|---|---|---|
| ![Angular underwater patches](after-flank.png) | ![Patches removed](blend-flank.png) | ![Continuous narrower blend](blend2-flank.png) |
| ![Water-hidden diagnosis](hidden-flank.png) | ![Unwanted central repetition](blend-aerial.png) | ![Deep centre preserved](blend2-aerial.png) |

V2 follows a fitted profile of the actual cliff foot. Its maximum error over 2,305 guide
samples is 1.707 m; full coverage extends 6 m inward and fades to zero 20 m inward.
The dry cliff output remains unchanged above sea level. The pale beach is still simple;
camp, jetty wear, cliff detail and lighting remain unfinished.

## Verification and limits

- The complete source saved and reopened: 840 objects, 822 exact plants, 18 closed solids,
  positive volumes, 9,269 matching shared positions and passing root support checks.
- XY coordinates, the arch, protected beach and upper terrain above 10 m are exact.
  Only 16 low-shore meshes change; internal closure caps were repaired where required.
- Native imports match source coordinates exactly. All 361 collision samples pass
  with maximum error 0.0018 cm, seven route sweeps remain clear, and the jetty passes.
- The 18-mesh depth atlas was regenerated. The copied water graph changes only its
  depth texture; instance parameters and other settings remain exact.
- V2 changes 52 declared local material bindings. Each copied parent changes one custom
  field; remaining graph fields and instance parameters stay exact. Compilation passed.
  Limestone reports 2,131 pixel instructions/11 samplers; sediment 2,039/16 samplers.
- Both material previews, depth and terrain were restored in that order. The complete
  canonical world and map hash `44979cc7…` match the saved baseline. All 529 protected
  home actors and 1,697 home packages remain intact.

These checks do not establish moving appearance, frame time, headset performance or final
AAA quality. The finite crossing check excludes shared-vertex neighbours and coplanar
containment. The existing reflection capture was not rebuilt. Existing cliff repetition,
thin fragments, pale crests and outer-coast streaks remain open. The public package is
unchanged. No final user visual approval is claimed.

## Resume

Use the single NEW-ISLAND block in [GAME-STATE](../../../goals/GAME-STATE.md). The qualified
combination is `shoreline-cove-v001` geometry, `ShorelineCoveDepth_V1`, and
`ShorelineCoveTransition_V2`. Do not retain the unconfined `ShorelineCoveTransition_V1`.
Run focused movement and paired material-cost review, then integrate, save and reopen
the exact qualified combination. Preserve all approved trees and SurfaceV9 ground.

Source hash: `a936cbff06ae3ea2e8a3a94e293503f91f2f1c62b5101efd159b9d1ebdfd35ce`.
Blender 2128 and Unreal 6020 closed normally; no owner/listener or preview remains.
The source failure history is in `shoreline-cove-v001/DECISIONS.md`; exact native
receipts, executed helpers, logs and original captures are archived in `raw.zip`.
