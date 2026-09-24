# Smaller lagoon, beach and gentle shore wash

Saved in the production Unreal map on 2026-09-12. Full environment goal remains incomplete. The user accepts the cliffs and reports physical PSVR2 testing complete.

The lagoon is a further 25% smaller horizontally (terrain cumulative XY scale .525). Aircraft and pier retain their size; berth placement, pier supports, collision roles, depth atlas coordinates and offshore seabed follow the revised layout. Three corridor sweeps are clear, all 111 departure-lane depth samples exceed or equal 6m, and the continuous pier walk has a maximum 1.995cm step.

ShoreWash_V1 adds thin, intermittent foam and matching shoreward wave normals with a 6.5-second cycle. Foam breaks up and fades as each crest arrives. Existing water optics, physical displacement and gameplay water provider remain. These are animated shading and foam changes, not a new physical wave simulation. The first overbright continuous bands were rejected and reduced before saving.

CosyBeach_V1 gives the beach finer pale sand and smaller gravel pockets, with gravel coverage recomputed around 39 current rock contacts. Tree litter coordinates follow the reduced layout. PlayerStart and Recovery_Shore were raised by 3.182cm and 1.203cm respectively to measured walkable support with 2cm capsule clearance.

Five selected lagoon views, five refined water views, five beach views and two beach contact details were inspected. Six sampled frames from the fixed shore camera show foam progressing toward the sand and fading between crests. Sparse mono frames are not continuous video or stereo evidence. Water was verified after a fresh editor restart on PID22404; beach and final spawn changes were saved cleanly in that editor. Native material compilation and route/contact checks passed. Paired mono GPU measurements are retained without a headset performance claim.

Selected evidence is in evidence.zip. Full original native receipts remain under D:/SeaplaneVR-Authoring/environment-gates/native. Image folders remain under gates/environment-art-next: lagoon2-final, shorewash1-refined2, cosybeach1-preview2 and cosybeach1-details. Do not use shorewash1-refined or cosybeach1-candidate as selected results: those captures followed failed refinements and show earlier materials.

Final clean close: cosyjourney1-close-1. Automatic approval review rejected the subsequent PowerShell editor restart with only “blocked by policy.” No replacement launch was attempted. The combined fresh-editor audit and updated package remain pending. Both public launchers still select ridge1-1. No new packaged, played-journey or overall AAA completion is claimed.

Resume with a permitted Unreal launch, COSYJOURNEY_AUDIT using a fresh run ID, and final scene inspection. Then close the editor, build a fresh package, inspect native startup, run the strict package checks, verify the controls executable remains unchanged, and update both launchers. Do not rerun completed cliff work.

## Packaged continuation

The supported finite build script succeeded from commit 9b3bc21b in221.97 seconds, native exit0. Current archive: D:/SeaplaneVR-Builds/cosy-shore1-1/archive/Windows. Strict post-startup verification passed51files/2522060549bytes/1595cooked packages. All1693 native content packages still match the saved combined scene. Required ShoreWash/CosyBeach materials and the reduced offshore mesh are present in the cook response.

Fresh packaged process2868 exited0; its diagnostic-camera image was inspected. The runtime logged one possessed explorer and one independent aircraft, with no spawn refusal. This proves the corrected production start loads in the cooked game, not traversal or boarding. The debug camera overlay belongs to this diagnostic capture; the controls executable is unchanged at SHA256 0f773d4c030adb518eba70bfa73d6dbc92c64b42525fa413b470260d5cbde39a. Both main/playtest launcher selections and DryRun checks pass at existing density0.7/MSAA4. GPU is free after the finite capture.

packaged-evidence.zip preserves these receipts and the actual screenshot. The earlier editor-restart rejection remains recorded; no alternate editor launch was attempted. A fresh cooked load now reproduces the reviewed scene, but the combined editor COSYJOURNEY_AUDIT and full affected gameplay journey remain unverified. FullAAA is not accepted.

2026-09-13 superseding result: the newly authorized editor launch succeeded. Actual native PIE revealed a stale runtime berth pin in cosy-shore1-1 that the earlier startup capture had missed. It is corrected and verified through native walking, boarding, sitting, exiting and returning to shore. Both launchers now select cosy-shore2-1, whose initial native gangway state passes a new startup check. See [the boarding correction and replacement package](../2026-09-13-cosy-boarding/README.md). The saved smaller lagoon, beach and foam assets are unchanged.
