# Horizon water filter

NI-V114-HORIZON-01 is a dotted dark band on distant water. Reversible native tests
isolated the final wave normals: the artifact survived hiding terrain/deep ocean,
disabling refraction, and removing the shoreline normal term. Flattening the final
normal removed it. This establishes a useful rendering attribution, not an exact
GPU arithmetic diagnosis.

HorizonFiltered01 preserves the existing water graph and texture bindings, changing
only Custom17. It fades unresolved normal detail as the pixel world footprint grows
from 150 to 600 cm. Geometry, physical water, displacement and gameplay are unchanged.
NoNormals01 and NoShoreNormals01 are saved diagnostic assets and remain unassigned.

Four matched native comparisons, sampled actual moving frames and a four-phase
600-frame ABAB timing comparison support integration. Near water remains detailed;
the distant speckles disappear. The first soft home capture was superseded by a
warmed pair. Desktop GPU cost is comparable; this is not a headset performance pass.

Fresh editor17440 verified all six saved material packages and their explicit
TextureObject/TextureSample bindings. The production world changes only GEN_Sea
material slot0/override0 across625 actors. The previous map has a byte-exact external
rollback. See production-manifest, world-delta and runtime-retention for delivery.

The broader NI-AAA goal remains active. Requested flowing cliff light remains intact.
Played arrival/taxi/escape, headset performance and final user visual review remain
open; the submerged arch support edge is still a separate known art issue.
