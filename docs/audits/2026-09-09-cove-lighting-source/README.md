# Cove lighting source checkpoint

Five source-identical cave/inner-cove meshes are prepared as29lighting sections, retaining122,051original triangles. Blender MCP inspection, authored/fresh source, full overlap/density/four-pixel-padding checks and independent FBX original-field comparisons pass. Original geometry, material assignments, normal/tangent/binormal fields, colors and UV0/UV1 are preserved; UV2 is the lighting channel and unusedUV3 guards against native near-UV welding. Source: `artifacts/environment/cove-lighting-v1/CoveLighting.blend`.

Editor32872 imported all29assets in five bounded groups but none was bound or saved. On continuation at18:33 the process was absent and port8000 refused connection. Its log ends after import without a normal exit record; the reason is unknown. The destination has no files. Native triangle/color readback, layout acceptance, combined geometry cost and scene review remain **unverified**. Do not treat import receipts as those checks.

All1,353saved packages match the fresh381actor Cliff01 baseline exactly: mapSHA2c7940aeac909e99d711f19e66fbde7702aa5877596f6dd47b377c1cb9652ac2. GPU ownership was explicitly transferred to controls for the user-requested aircraft nose correction. See [handoff](handoff.json). The cove profile blocks native actions until its final aircraft baseline and explicit GPU release are pinned, then uses fresh `cove-lm-v2` receipts. The prepared combined-cost and scene helpers have not run.

CPU-only remaining allocation diagnosis identifies RearRidge face3491 as a584.7:1 UV distortion outlier. An isometric chart for that face in the proposed new lighting channel yields11bounded1024sections, minimum predicted density4.213texels/m and full calculated overlap/padding pass. No source asset or original UV0/UV1 has changed. [Diagnosis](ridge-outlier-diagnosis.json) and [calculated layout](ridge-layout-prediction.json) are preparation for Blender authoring, not native proof. The first bounded ridge calculation failure is retained.

No bake occurred. One C-L1 remains; all parked art caps, fullAAA, current final package and actualPSVR2 acceptance remain open.
