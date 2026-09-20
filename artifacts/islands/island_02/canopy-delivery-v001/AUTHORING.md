# AAA66: rooted woodland delivery

This integrates AAA64 CanopyFill03 and AAA65 MidHold01 into the production map.
The source remains the linked Blender CanopyFill03 file; no geometry, materials,
lighting, flight code or controls are edited in this delivery pass.

Exactly 175 rooted tree instances are appended to six existing groups and 18
mature mesh references use MidHold01. There are 1,337 plants across the same 594
actors. All 1,162 original plant transforms and all other recorded actor values
remain exact. `verify-scope.py` compares the complete recorded world, stripping
only transient Unreal struct addresses; `scope-proof.json` names every changed
field. Initial raw JSON comparison found differing light-color memory addresses;
the actual color channels and intensity were identical, not edited.

Native12704 applied the existing source transforms and root custom data, then
compared the entire scene against the normalized saved AAA65 trial. Production
map saved and reopened, SHA256:
5a708f1c4dcf489d1563ee6ce19b29302ab48872d32b4949816de3c8bedb6491.
Fresh25596 verified the same world, 40 retained trial package hashes, 18 assigned
LOD policies and materials. Both editors closed. BuiltData remains unchanged.
The old AAA63 map is preserved in JourneyBeforeCanopyDelivery.umap.rollback;
its original version also remains in Git. Do not replay APPLY or SAVE.

## Visual review

Reinspected compact-arch reference photo4. An 18-second approach moves from local
[150,100,75] to [77,196,72], looking at [65,224,48]. The baseline sequence has 62
frames, the candidate 59. Four baseline and nine candidate frames were inspected;
all raw frames are retained. Matching path is not synchronized pixel-for-pixel.
Denser woodland improves upper coverage while preserving irregular rock openings.
The baseline's distant dotted crown patch is absent in the early candidate view.

Candidate056/057 still show a brief near-crown dotted transition at the lower-left
outline, cleared by058. This is an explicit remaining NI-V56-CANOPY-01 defect,
not evidence that all transitions are solved. The unchanged near LOD0→1 transition
and hard close leaf edges need further refinement. The improvement is delivered
as a working iteration, with full NI-AAA requirements still active.

## Runtime delivery

Build/control: gates/mcp/aaa66-canopy-delivery-package-1/build.ps1, PowerShell7.
Archive: D:/SeaplaneVR-Builds/new-island-canopy-1/archive/Windows.
Only one Unreal/build/runtime owner at a time. Source/cook/archive hashes,
dependencies, normal player/aircraft/gangway/rival startup, seven packaged views
and 600-frame timings per view must pass before select-build.py updates launchers.
The initial package build remains live until its actual process/session terminates;
poll the same owner, never restart on a tool observation timeout.

Packaged review cameras: home_water, arch, inner, jetty_shore, aerial,
canopy_detail and leaf_close. These are monoscopic diagnostic cameras, not actual
flown arrival, boarding, taxi, turning, escape or headset performance proof.
Read GAME-STATE and the delivery receipts for the current build/selection status.

The accepted cliffs, 18.5 m rickety jetty, entrance apron/water and unrelated
combat work remain protected. No C++ or Blueprint changes were made here.
Connected seabed structure, near foliage transition, played routes, broader
performance and user visual review remain part of the full active goal.

## Delivered checkpoint

**Delivered AAA66 — denser rooted woodland and improved distant foliage.**
175 rooted additions in six groups plus18MidHold01 mesh bindings now in production;
1,337plants/594actors. All1,162original plant transforms and other recorded actor values
exact. Root source03 and existing geometry/materials preserved. Scope proof normalizes
only transient Unreal struct addresses; no lighting changes. Saved12704/fresh25596
verified exact reviewed world and40trial package hashes. Map5a708f1c4dcf489d1563ee6ce19b29302ab48872d32b4949816de3c8bedb6491;
BuiltData148e438f… unchanged. AAA63 rollback map and previous archive retained.
412unique protected files/431pin rows/31external files exact.
Before/after approach62/59frames retained;4/9actually inspected. Distant dots improve,
but candidate056/057 STILL show brief near-crown dither, clearing058. Hard close leaf
edges also remain: NI-V56-CANOPY-01 OPEN; no all-frame or final AAA acceptance.
Both launchers select **D:/SeaplaneVR-Builds/new-island-canopy-1/archive/Windows**.
Package SHA29a6a8a54176145c4ba25c6815d31f56dda566ec91e52bd1c9ff6b334cf4d9f4; full current source/cook/archive, island dependencies,
normal player/aircraft/gangway and rival startup verified. Seven packaged views inspected;
600frames/view: home_water 12.6464ms; arch 10.282ms; inner 10.2523ms; jetty_shore 9.9753ms; aerial 13.6387ms; canopy_detail 12.3044ms; leaf_close 14.2541ms. These are1600x900mono D3D11 SM5 diagnostic cameras,
not flown/taxied/played/headset/90Hz proof. Against the previous package at identical
cameras, GPU medians rise +1.30145ms aerial, +1.1162ms arch, +.5289ms inner and
+.4183ms jetty; home differs -.0328ms. Sequential runs, not ABAB or isolated attribution.
This measured cost remains part of the open performance work; see timing-comparison.json.
327raw records/21actually viewed images retained. All owners released.
Read canopy-delivery-v001/AUTHORING.md and
[review/evidence](../audits/new-island/2026-09-21-canopy-delivery/README.md).
**Next:** refine connected seabed shelf NI-V56-BED-01 and remaining close foliage
transition/leaf edges using current delivered views; preserve accepted cliffs,18.5m jetty,
entrance water, rooted placements and normal controls. Played arrival/turning/escape,
broader performance and user visual review remain required. NI-AAA ACTIVE; PROGRESS.
