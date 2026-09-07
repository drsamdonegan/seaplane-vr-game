# Canopy conversion diagnosis — 7 September 2026

Follow-up: the [matched source comparison and branch repair](../2026-09-07-pine-branch-repair/README.md)
now reproduce the large triangles before Unreal, locate them in reduced bark geometry and
remove them in a saved source correction. Native import/rollout and shader parity remain open.

**The existing pine derivative does not preserve its source shading.** Blender MCP reads
of the original pine, saved derivative and original coastal tree identify specific omissions.
This supplies a correction brief; it does not prove which omission caused the rejected
Unreal image, and no new tree was authored or assigned to the production scene.

## Observed differences

| Property | Original source | Existing conversion |
|---|---|---|
| Pine twig shading normals |183,365 smooth polygons; median corner-to-face angle20.50°, p9035.58°. |6,665 flat cards; zero smooth twig polygons and effectively face-aligned normals. The authoring code explicitly sets foliage smoothing off. |
| Pine proportions |Variant B is14.88m high. |Saved derivative is5.00m high after axis scales(0.76,0.76,0.336). Its vertical proportion relative to width changes; this was a prototype fit, not source-shape preservation. |
| Pine bark texture mapping |UVMap scaled(1.2,0.1,1). Dead-branch material uses identity mapping. |Native builder samples both roles directly and combines them into one bark material; the bark mapping distinction is lost. |
| Pine twig reflectivity |Principled IOR1.45, Specular IOR Level0.01. |Derivative Blender material uses new-node defaults IOR1.5/level0.5; native builder does not reproduce the source-specific specular input. These values are not a brightness ratio or cross-engine equivalence claim. |
| Pine twig translucency |An additive translucent branch uses the source twig mask, multiply0.8, invert/multiply colour and a half-weight mix. Alpha separately mixes transparent with the completed shader. |Derivative replaces the shader with one Principled node; native foliage uses a uniform diffuse-times0.35 subsurface approximation. The source mask branch is absent. |
| Pine trunk |A vertex-colour factor mixes UV trunk maps with object-coordinate box-projected bark maps, scale(1.4,1.4,0.7), and distinct specular values. |Native builder uses only the UV trunk texture set. It omits the blended bark branch and vertex-colour factor. |
| Coastal tree |Branch mapping scales(15,3.4,1). Leaf group has colour variation/darkening, specular0.3 and translucency1. |Native builder uses direct texture sampling and a uniform subsurface factor; the source branch mapping and leaf group are not reproduced. |

The pine's alpha link order is now unambiguous: black selects Transparent, white selects
the combined surface shader. **Do not invert the source alpha.** The earlier UV-union atlas
fix addressed a separate coverage fault. The broad pale branch triangles remain unresolved.

Wood corner-normal distributions also change after reduction. Different topology and
anisotropic scale prevent treating those distributions as a vertex-correspondence test.
Native draw normals/tangents and actual per-draw LOD were not captured in this inspection.

## Scope and evidence

Background Blender5.2.1LTS processes31756 and19264 opened the three files with scripts and
UI loading disabled. All source bytes stayed fixed and each file remained clean. No render,
asset authoring, Unreal operation, build or new visual change/review cycle occurred. Both
owned processes were closed and exit-verified; controls retains the native editor/GPU slot.

The first observation logged only one graph per file because embedded material node trees
share the display name `Shader Nodetree`. It is retained as **partial**, with valid mesh
observations. The corrected call keys actual tree identity and records material association,
socket indices/defaults and links: four pine graphs, four derivative graphs and three coastal
materials plus their nested leaf group. Source paths and image colour spaces are retained.

This is not a complete serialization of every shader property. In particular colour-ramp
elements, box projection blend and the vertex-colour node's chosen layer were not captured.
Inspect those when reproducing their branches; do not assume defaults. The first executed
helper was reconstructed from the subsequent patch, not independently hash-captured. The
corrected executed helper is retained byte-for-byte with both raw replies in `evidence.zip`.

## Next useful comparison

Prepare a controlled CPU source render of original and derivative with the same camera,
lighting and physical size when the engine slot permits. Preserve the original shader and
geometry in the reference side, identify whether the visible branch fault exists before
Unreal import, and record the omitted shader properties above. Then design source-preserving
LOD geometry/material conversion from that evidence. Near foliage needs its curved surface
shading retained or correctly transferred; efficient distant geometry remains necessary.

The EF10 pine pilot and EF4 coastal-tree tuning remain **parked3/3**. Do not run a fourth
current-pilot import, material adjustment or production assignment. A new supported source
approach/work pass must be explicitly recorded before rollout, with close and distance native
review and measured VR cost. Preserve the saved EF9 canopy until a replacement improves it.
Meanwhile, the independently unfinished cliff-patch integration remains a large visual gap.
