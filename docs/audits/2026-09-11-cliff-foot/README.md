# Connected limestone cliff foot

The central beach-facing rock face now reaches into the sand instead of ending above the smooth original apron. Source10 replaces source7 on the same actor, retaining both steep ends and all 4,775 vertices above 25 m exactly. The scene still has 515 actors. Existing limestone V9, sky ground-bounce, compact lagoon, pier, aircraft and controls are preserved.

This is a local improvement, not completion of the AAA brief. Original side slopes, broad terraces, oversized rock forms, surface repetition, canopy and water remain unfinished. The user reports physical PSVR2 testing complete; no additional headset dependency or invented headset measurement is introduced.

The Blender MCP recipe is `scripts/game/author_jointed_cliff.py`, revision10. It uses the existing CC0 Poly Haven Namaqualand Cliff02 source as rock-form reference, not a verified limestone scan. A conservative envelope follows the actual lower perimeter; the central boundary is at least 0.75 m below the source beach datum. Smooth side transitions retain source7 at both steep ends. The authored source, exact export, source arrays and provenance manifest are in `artifacts/environment/continuous-cliff-v10`.

Two preceding attempts were rejected after actual Unreal approach inspection: source8 exposed pointed gaps and stretched lower creases; source9 removed those gaps but stretched the steep ends into curtain-like forms. Both were restored without saving their map previews. Their unbound native meshes remain as rollback evidence. The source8 preview verifier initially read the old on-disk transaction stage after applying the mesh; it was corrected to use the in-memory stage, and a subsequent native CHECK verified the actual preview before further work.

Every imported source/render triangle, position, winding, UV and corner normal matches the source export: 97,039 triangles, zero position error, UV error 2.98e-8 and normal-component error 0.003938 or less. Complex-as-simple, double-sided collision matches 360 independent low/mid/high ray predictions, including 144 misses; maximum impact error 0.001653 cm. Four candidate-collider box routes remain clear: beach-to-pier, wall approach, taxi and departure. These queries do not claim a played or stereo journey.

Eight distinct candidate cameras were reviewed, including beach, wall, close, end, upward, pier, cockpit and water-level views. A 20.88 m editor-camera approach produced 24 sparse mono captures; samples 0, 12 and 23 were inspected. This is not continuous video or stereo footage. Original camera and scene state were restored.

Paired source10/source7 mono GPU checks use the same actor, material, lighting and camera on RTX3070/D3D11/SM5 at 100%. Close-view candidate medians were 15.222–15.288 ms, with paired differences -0.017 to +0.129 ms. The first beach run included one 11.759 ms candidate outlier. A quiet repeat gave stable candidate medians 10.961–11.114 ms; two pairs differed by -0.014 and -0.007 ms, while one slow previous-mesh sample produced -1.715 ms. That outlier is retained and is not an optimization claim. These are desktop editor measurements, not PSVR2 timing.

Saved map SHA: `393e024131c0df01eea0a29710d4a2d5e10e63d70ff3b11c417ec85569ee734a`.
Selected mesh SHA: `1203c02e448607981050f815395f6eeb5e857150f9eceab051d6de5db0e7ffb1`.
Source FBX SHA: `13d436d882e7aaf93cd0f552d1af87598ff805c2b07b7dd26b3cbc45c1d6670f`.

Fresh Unreal Editor PID14188 reloaded the saved map cleanly. Source/render payload hashes match the initial import, the full world audit passes, and there are zero unbuilt lighting interactions. The reopened beach, wall-study and face-close images were inspected. The editor then closed cleanly. The new `cliff-foot10-1` package now contains this source10 checkpoint.

## Playable package

Build-cliff-foot10-1/archive/Windows, source18629ba2, completed BuildCookRun in168.09seconds with native exit0. Complete source/cook/archive/staging checks passed before and after startup. There are1572cooked package headers and51archive files totalling2,288,831,373bytes. ReceiptSHA c574cc13f2a19751dc7c4d1736b92d6cf75699435466b0f80e3e694b9e0ac177. Runtime executableSHA0f773d4c030adb518eba70bfa73d6dbc92c64b42525fa413b470260d5cbde39a remains unchanged, preserving controls.

Offscreen diagnostic startup PID1344 exited0 and verified one explorer, one aircraft, seven switches and three handles without native errors. Its888x500debug-camera environment image was inspected. This is packaged art and startup binding evidence, not a played route, normal HUD or stereo test. The previously established flat foreground/focus safeguard remains unchanged. Both main and playtest launchers now select this archive; both dry runs report no busy processes. Package evidence is retained with hashes in package-evidence.zip.
