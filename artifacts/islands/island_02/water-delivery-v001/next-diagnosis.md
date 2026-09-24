# NI-V57-EXIT-01 — read-only handoff notes

Observed in original and Exterior04Live editor pairs and the AAA58 packaged exit view:
a pale, nearly rectangular reflected sky area appears beneath the arch opening. The
candidate also introduces a dark wedge outside the opening. Neither is a final-quality
result. Correct this against the saved AAA58 material, preserving its exterior benefit.

Read-only graph inspection during package verification located the original interior
reflection in Custom27, with Cube=T_LagoonReflection10. It uses an ellipsoid centred at
world[243669.6,324892.8,100]cm, radii[7500,9500,8000]cm, takes the far ray intersection,
then fades to uncorrected reflection direction at normalized XY radius0.95–1.25.
Custom25 is a smooth elliptical spatial mask with radii[9500,10500]cm and transition
0.7–1.15. These nodes and the cube are unchanged by Exterior04Live. Full original graph:
water-band-v001/inspection.json. Exterior04 adds its own separate entrance mask/projection.

Inference to investigate, not a diagnosis: the sharp opening may come from cube content
or the ellipsoid's approximation of the arch rather than the smooth spatial mask alone.
Inspect the actual cube and isolate parallax correction versus sampled reflection content
from the same exit camera and moving path. Compare any proposed join against the retained
exterior reflection and warmed home view. Do not globally soften/refill all water to hide it.

No new control, shader revision or asset mutation was made for this defect in AAA58.
AAA57's failed foam/normal/refraction controls addressed a different exterior sky strip;
do not repeat them as if their evidence were forgotten. AAA49's interior-light cube refresh
also remains a rejected historical attempt, not permission to rerun it without a new reason.
