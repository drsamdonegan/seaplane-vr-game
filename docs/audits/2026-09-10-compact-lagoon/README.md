# Smaller lagoon — saved environment revision

The user requested a smaller, cosier lagoon in addition to natural limestone cliffs. The saved production terrain now has a 70% horizontal footprint in each direction: 30% shorter and narrower, with 49% of its former plan area. Heights, aircraft dimensions, cockpit controls and pier dimensions are preserved.

The full-size pier, berth, shore spawn and recovery point move together 23.895 m west. This keeps the reduced entrance centred on the existing flight lane. The first beach-centred shrink and the intermediate narrower variant were restored after clearance failures; the axis-centred candidate with relocated gameplay is selected.

192 terrain components and matching collision receive the same horizontal transform. 36 vegetation instance components and 54 coastal prop roots follow the terrain. 49 gameplay actors move by a common translation with their local poses preserved. All 1,540 original non-map packages are unchanged. Three copied deep-seabed meshes extend the far offshore boundary only, beyond the island, so the original 900 m departure lane retains a physical seabed after shrinking the island.

Native checks on the selected candidate:

- A 35 m wide departure sweep and the water taxi / beach approach sweeps are clear.
- All 111 depth samples hit the bed; minimum depth 6.2297 m, above the existing 6 m requirement.
- 152 ground samples at 25 cm spacing cover the shore-to-pier centreline. All are supported and walkable; maximum adjacent rise is 6.6845 cm at the timber ramp, approximately its plank thickness.
- Captured world comparison allows only declared transforms, tree-root translations and the three seabed bindings. Native transform readback and all other captured world state agree.

Eight player views and two context views were captured. The tighter enclosure is an improvement, but this is not AAA completion: broad regular cliff terraces, large smooth faces, coarse canopy and underwater material boundaries remain visibly weak. No new physical PSVR2 acceptance or stereo timings are claimed; the user's reported headset testing remains accepted separately.

Runtime pins for the production gangway and startup observer follow the translated berth. Legacy gangway fixture maps retain their original hinge location. The editor target built successfully (442.57 s, native exit 0). GangwayMath and MooringBinding both passed without warnings. Fresh editor 16124 loaded 514 actors / 1,544 packages clean, retained the exact saved map hash, and passed the source-vertex offshore extension audit (maximum position error <0.008 cm), preserved LOD/UV/build settings and repeated route checks. Three fresh player views were inspected. The editor is closed. The combined package built successfully (409.54 s, native exit 0), and the complete source/cook/archive check passed again after startup. It contains 1,569 cooked headers and all three new seabed dependencies. Packaged PID 21120 started one explorer and one aircraft, initialized seven switches / three handles, and reported the translated gangway in its normal lowered state. No error/fatal/assert lines were logged. This proves startup and the moved hinge definition, not a new physical headset or complete simulated journey test. Both launchers select `gates/journey-package/build-lagoon-compact-1/archive/Windows`; dry-run passes with no busy GPU owner.

An independent comparison checks all 100 affected gameplay component world poses and every attached local pose, beyond the scene-difference allowlist. All agree with the common translation to less than 0.002 cm.

Future art work must use `scripts/game/lagoon_compact_views.json` and the latest compact-lagoon world baseline. Existing cliff source meshes remain in their original local coordinates; their production actor transforms now apply the 0.7 horizontal scale and -57 m Y translation. Do not reapply old identity transforms or old absolute berth pins.
