# Limestone bedding material checkpoint — 2026-09-10

**Replacement package complete:** After the authorized cleanup recovered 22.73 GiB, `gates/journey-package/build-limestone-bedded-2/archive/Windows` built successfully from `55cd21a3` in 247.66 seconds. All 51 archive files (2,284,449,583 bytes) match the complete sealed staging inventory; 1,571 cooked packages and clean build/copy logs pass the strengthened checker. Package receipt SHA256: `04c43cb43d9561c146e492585e4ebd330f5df43a6fe434074a688e283defac16`. Current scene startup `startup-limestone-bedded-2` passed with one explorer, one aircraft, seven switches, three handles and lowered gangway. Both launchers select this package. Startup is offscreen initial-scene evidence only. The legacy observer in `boot-limestone-bedded-2` failed its obsolete prompt/paused-physics expectations and is retained as a failure; it is not an acceptance result. The earlier disk-full package and blocked-cleanup history below are superseded by this completed replacement.

The saved compact lagoon now uses clearer sedimentary limestone bedding on 128 cliff/cave components. This is a material improvement, not acceptance of the cliff geometry or the AAA environment. Large smooth terraces, continuous dark recesses, repeated entrance shelves, distant texture repetition, coarse canopy and water boundaries remain visible. The next art work must address the larger cliff forms.

The user's smaller-lagoon change is preserved: 70% horizontal terrain scale, unchanged heights, full-sized aircraft/pier, and the moved berth. The 23 previously disabled repeated outcrops remain disabled. The user reports physical PSVR2 testing complete; it is no longer a prerequisite for this continuation. No headset timing is inferred from that report.

## Selected material

`CliffMaterialFinish_V7/M_CliffFront` and `MI_CliffFront` are the only two added native packages. Existing CC0 `cliff_side` base/normal textures from V4 are sampled using world-facing vertical planar projections at a nominal 4 m physical scale. Horizontal ledges/roofs preserve the V3 graph. Normal strength is 0.55; roughness 0.86; specular 0.25. The warmer pale albedo is restrained from the earlier over-white trial. The reviewed graph was copied independently into its production folder, compiled without errors and explicitly saved through Unreal MCP. `build_limestone_bedded_material.py` reproduces that graph through the supported MCP builder.

The profile records six earlier material reviews and three further coherent-bedding reviews (nine total). The first new version was too white; the second preserved ledge shading but cylindrical coordinates stretched the entrance; the third uses the selected planar projection. Geometry was held fixed for the material cost comparison.

## Discarded scan geometry

Three continuous sections from CC0 Coastal Cliff 04 were authored through Blender MCP and inspected in actual Unreal. All were rejected. Trial 1 had reversed winding after its curved mapping; trial 2 corrected the winding but produced a heavy overhang and intrusive scan apron; trial 3 trimmed the base and compressed depth to 40% but retained an unconvincing large recess. Trials 1/2 had 126,757 triangles; trial 3 had 99,156. Native/source position differences were zero, with UV error under 3e-8 and normal component error under 0.003938. Accurate transport did not make these shapes visually acceptable.

All trial actors were removed and original geometry restored. Thirteen rejected native assets were archived locally and deleted through Unreal MCP after checking external references. The 298,319,640-byte rollback archive SHA256 is `b5d6c3baae7164d9c6bab5fa558f7902908136adf4fbb4b3b697e9fcde3bff38`; its individual asset hashes and purge receipt are retained in this audit's evidence ZIP. The large rollback ZIP and failed Blender sources remain local under `gates/cliff-continuous` and `artifacts/environment/continuous-cliff-v*`.

## Verification

Fresh editor PID 11780 reopened the saved map after save PID 18288 exited. Full world comparison verifies all original state except the declared material bindings: 514 actors, 1,546 native packages, clean dirty-package list, zero lights and primitives with unbuilt interactions. Saved map SHA256: `2ec96434e74bc5ef45f7379a514d56caf358087f4998e2a766adecf3bd173462`. Geometry, collision, routes, aircraft and controls are unchanged by this material checkpoint.

All eight fresh compact player views were captured and inspected. Exterior/aerial views were also inspected. Fifty-three sparse native mono frames sampled a 30.46 m beach-to-wall camera approach; frames 000, 026 and 052 were inspected and retained here. These samples are not continuous video, player traversal or stereo evidence.

Three balanced candidate/previous pairs per view used 240 CSV frames per stage (230 after trimming five at each end). Beach candidate GPU medians were 13.2331, 13.21315 and 13.1512 ms, with paired changes +0.08855, −0.04565 and −0.02970 ms. Close-cliff medians were 15.06455, 15.04615 and 15.1875 ms, with changes +0.05235, +0.06620 and +0.20690 ms. These are mono RTX 3070/D3D11/SM5 editor comparisons at 100% screen percentage, not PSVR2 budget acceptance. Callbacks restored the complete world, camera and measurement settings. Python syntax and diff checks passed; no C++ or Blueprint changes were made.

The ZIP retains 105 hashed payloads. Packaging `limestone-bedded-1` is **rejected**: disk full. Despite native exit 0 and a PASS receipt, comparison against all 51 staged files found missing `SeaplaneVR-Windows.ucas` and `onnxruntime.dll`. No startup or launcher change occurred; the previous compact package remains selected. Automatic policy blocked cache deletion; compression failed at zero free bytes. Free disk space, then fix archive-completeness validation before rebuilding. The saved source/material checkpoint is intact.

![Saved beach](beach.png)

![Cliff foot](toe-overview.png)

![Close limestone](close.png)

![Departure shelves still need work](departure.png)

![Cockpit outward](cockpit-outward.png)
