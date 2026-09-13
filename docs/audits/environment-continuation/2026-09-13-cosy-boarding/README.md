# Resized lagoon: live movement and boarding correction

The renewed user-authorized Unreal launch succeeded. Fresh editors 17500 and 8512 reproduced the saved cosy lagoon, ShoreWash_V1 and CosyBeach_V1. All five fresh views were inspected. No saved scene assets were changed during this continuation.

Actual PIE movement exposed a runtime regression missed by the previous startup capture: the gangway still pinned the old berth translation (-2389.5cm), while the saved reduced-lagoon assembly had moved to -4383.375cm. Boarding correctly refused the inconsistent binding. The layout header now uses the current berth translation; the native and host spawn expectations use the measured saved spawn height. No flight, input mapping, cockpit, overlay or physics implementation was changed.

The editor build passed in 408.10 seconds. The two focused GangwayMath and MooringBinding automation tests passed in cycle 2; all 46 package-checker selftests passed. In rebuilt editor 8512, the native gangway reports BOARD and valid dock access. The real PIE character resumed, walked 37.3m along the pier, approached the aircraft, boarded, confirmed sitting, exited onto the pier, and walked back to the beach. Final state is ON_FOOT / MOVE_WALKING at [3581.640772, -18992.134678, 213.912625]. Actual Slate screenshots show the pier, seated view and returned beach without the removed product overlay.

The review helper supplies ordinary native movement input and calls existing journey actions. It does not teleport, bypass focus, change collision/physics or save PIE. An initial diagonal approach cut the water-side corner of the L-shaped pier and lost walking support; that failure is retained. The successful repeated journey follows the deck centreline before turning. This does not claim the water-side corner is walkable.

Final clean close cosyjourney1-final-play-close-1 verified the saved world and all 1693 packages remained unchanged after PIE. Evidence includes the failure, successful native action/movement receipts, focused tests, fresh audits and actual rendered images. Original detailed receipts remain under D:/SeaplaneVR-Authoring/environment-gates/native.

The previous cosy-shore1-1 package contains the obsolete runtime berth pin. A replacement package is required before this fix is delivered. The executable hash must change for the layout fix; requiring the old executable hash would preserve the defect. Preserve the unchanged controls sources and demonstrate the replacement's source/cook/archive identity instead.

The packaged-startup capture now requires a native initial BOARD gangway state and one possessed explorer/independent aircraft, and rejects the stale pinned-binding fault. The retained cosy-shore1-startup-1 log fails that gate as expected. This checks actual native startup behavior; a screenshot and zero exit code alone no longer count as a successful capture contract.

This is desktop native PIE traversal and boarding evidence, not a full packaged flight journey or new headset measurement. Physical PSVR2 acceptance remains user-reported. User-accepted cliffs are preserved. Full AAA environment completion is not claimed.
