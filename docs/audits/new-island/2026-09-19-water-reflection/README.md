# Current water controls and canopy baseline

2026-09-19, from verified0b5bfc1b. NI-AAA ACTIVE. Diagnostic progress;
**no production art change retained and no new build selected**.

The broad-ripple and filtered-variance roughness trials did not resolve the flat band
below the arch. The roughness version also produced a smooth patch. Both were rejected.
Refraction strength1, a black full-opacity lit surface, sea exclusion from captures,
capture height20cm, capture brightness0 and Sun specular0 controls left the band visible.
The exact cause remains unproven. The black surface control includes direct specular;
it is not proof that the local cubemap is the cause. Animated phases were not synchronized.

All eight diagnostic material packages are saved but unassigned. Two native reflection
builds changed only in-memory BuiltData; neither was saved. Geometry, atlas, physical water,
cliffs, foliage, beach, jetty and controls were untouched. Original light/capture settings
and material binding were restored. A separate editor re-opened the original scene.

Fresh PID23640 verified all584 actors, all1,162 plants, light/beach/canopy extra fields,
original water graph/parameters/capture and the saved ShoreFinish assets. The map remains
2635ee822201cf83c6f85a9fb4611b921a3b38f9984325a8de76b52f435bd4c8;
BuiltData remains148e438ff455bf0e38e27abe7cba44cdf4364ba0e2d22675b210fd6b03b11589.
The original Blender source is unchanged. Both editors7312/23640 closed normally and
the final owner/listener inventory is empty. Both launchers still select
`D:/SeaplaneVR-Builds/new-island-shore-finish-1/archive/Windows`.

Fresh canopy inspection covers21 groups and22 material graphs. The ten leaf materials
already use two-sided foliage shading, textured normal/base/alpha and instance variation.
This is useful starting evidence for the foliage pass, not a foliage improvement or cost
measurement. No performance, moving footage, played arrival or headset test was run here.

See [authoring and failed hypotheses](../../../../artifacts/islands/island_02/water-reflection-v001/AUTHORING.md),
[restoration](../../../../artifacts/islands/island_02/water-reflection-v001/restoration.json)
and [byte-verified raw evidence](evidence-manifest.json). The archive retains every executed
helper version, native receipt and editor log. The initial endpoint was not ready; retry
occurred only after the same launched process owned8000. A later Slate call found the
endpoint gone after a verified normal close. No duplicate editor or build was started.

## Actual Unreal images

Baseline from float height:

![Baseline](water1-baseline-water-water_detail.png)

Rejected broad ripple trial:

![Broad ripple trial](water1-candidate-water-water_detail.png)

Rejected roughness trial:

![Roughness trial](water2-water-water_detail.png)

Fresh restored production beach:

![Restored beach](water1-reopened-beach-beach_to_water.png)

Current canopy baseline:

![Canopy](water1-canopy-baseline-canopy_detail.png)
