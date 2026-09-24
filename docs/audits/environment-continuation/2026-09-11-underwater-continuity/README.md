# Underwater material continuity, 2026-09-11

The saved lagoon now gives submerged limestone a blue-green depth response and reduces the chalky appearance of the new marine rocks. The water-hidden diagnostic exposed pale dry-looking limestone beside sand that already had a teal/deep-colour response. The shelf shape remains angular, but its conspicuous pale boundary is reduced.

Two scoped native material passes duplicate the selected originals. SubmergedLimestone_V1 supplies two parents/two instances to108cliff/plateau components; SubmergedBenthos_V2 supplies four material copies to7HISM components. Wet factors are limestone0.55, marine rocks0.45 and plants0.85, blended below sea level over55cm, with RGB attenuation lengths220/650/1100cm. Dry limestone, normals, roughness, geometry, mesh defaults, collision, all86marine instance poses, plant wind, selected water3, aircraft and controls remain intact. No C++ or Blueprint changes.

Both passes were reviewed in five matching native views and closer inspections. Four frames(000/021/042/057) of58sparse limestone approach captures were inspected; no abrupt colour transition was seen in those samples. The original motion receipt inherited an incorrect standing-eye description: its recorded camera is17m to9m above water. This is an elevated editor-camera inspection, not played traversal, continuous video or stereo.

Fresh editor20584 verifies528actors and1607packages, exact saved-world bindings and zero unbuilt light/primitive interactions. All seven fresh views were inspected. Saved map SHA256:a3faf1d39b44ccb6d99485535b56073721697d6a7e11be34f4dd7bbdae9d1857. Both editors closed cleanly.

Mono RTX3070/D3D11/SM5 material timings retain all samples. Initial limestone beach sample33.18ms was an outlier; the repeat is13.75–13.79ms with candidate differences−0.053..+0.098ms. Close limestone differences−0.216..+0.080ms. Marine beach differences−0.034..+0.112ms; close includes an initial+1.084ms pair and later−0.256..−0.036ms pairs. These are noisy local comparisons, not a claimed performance gain or PSVR2budget pass.

FullAAA remains incomplete: angular shelf outline, sparse underwater coverage, strong close-view sparkle, broad cliff shelves/repetition and broader scene fidelity remain. Physical PSVR2 testing is user-reported complete. Current launchers select the earlier verified shallow-water3-1 until this combined package passes its checks.

Evidence ZIP retains receipts, initial/outlier and repeat timings, before/after/fresh images, source recipes, original baseline, editor logs and four inspected motion PNGs. Every payload length/SHA was verified. Eight native materials are versioned separately. Full58motion PNGs remain in local gates.

Playable integration: source8146248f built in182.50s/exit0 as D:/SeaplaneVR-Builds/underwater-continuity-1/archive/Windows. Strict post-startup source/cook/stage/archive checks PASS:51files/2423182894bytes,1583cooked headers. Diagnostic startup9576exit0, one explorer/aircraft,7switches/3handles and unchanged runtime executable. Actual PNG inspected; not played/stereo proof. Both launchers select this build and DryRun passes. FullAAA remains unfinished. Next inspect/reduce the dominant high-frequency water normal layer (SparkleAmount1.9), then deepen seabed variation.
