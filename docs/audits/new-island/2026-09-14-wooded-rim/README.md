# Compact wooded rim — AAA-05

Canopy V2 places822trees and small trees onto the compact V7 island:233larger trees and
589small trees across21inspected prototypes. The existing four LODs are retained. The
placement uses varied height, width, rotation, local density and exposed-rock openings;
all-LOD bounds stay outside the declared landing, arch, turning and jetty volumes.

Source `artifacts/islands/island_02/canopy-v002/DriftwoodCove_Canopy.blend` was authored
through Blender MCP, saved and reopened, then pose-verified. SHA256
`16cd96b5eb53f85515b22d630afa93453301509340272486fd847eb8b9629039`.
It embeds the18verified V7 terrain meshes and822linked plant objects. Four Workbench
views were rendered; whole-island and entrance were inspected before native placement.
The old2182plant V1 source is retained as a parked experiment for the superseded large
terrain. It was never placed in Unreal.

## Native results

Editor9788 loaded the saved compact map after clean source inspection and verified exit
of Blender17040. `aaa05-canopy-v2-preflight-1` found that Unreal's internal built-instance
counter is not exposed to Python. This read-only attempt changed no actors or assets.
The frozen home C++ audit was left unchanged; its restricted actor tags/counts do not fit
this destination. Preflight2 verified the supported native spatial query and bounds path.
This does not claim an internal tree-build counter or frame-time measurement.

`aaa05-canopy-v2-place-1` added21HISM actors and copied four destination-specific material
instances. All822saved transforms, material bindings, spatial-query indices and aggregate
all-LOD bounds passed. Positive ground traces for every tree matched source support within
0.005567cm. Geometry is render-only vegetation with the existing four-LOD prototypes.
The native inventory is exactly18terrain+1jetty+21canopy actors.529home actor records and
1697non-map package hashes remain unchanged.

Actual Unreal whole-island, overhead and arch entrance images were inspected. The green
rim and tree silhouettes improve enclosure and scale. Large canopy gaps expose bare soil;
leaf clusters remain too coarse for the final close-quality target. The lagoon remains
dark with a thin turquoise edge, and the uniform beach strip needs shaping and detail.
These defects remain in the active AAA goal. No final art, moving, performance or package
approval follows from this composition/static checkpoint.

`aaa05-canopy-v2-save-1` explicitly saved the map. Fresh editor9428 then passed
`aaa05-canopy-v2-fresh-audit-1` with the same map SHA256
`3617af8ff316a6863384bfc2af4c40734c2c5679088a648c5a236eb7c5388361`.
The822plants/21groups,69terrain material overrides,105cliff/arch contacts,19depth checks,
seven landing/taxi/arch/turning sweeps and16jetty contacts all persisted. All529home records
and1697non-map hashes remained unchanged. No Blueprint or C++ assets/code were changed.
The older current package was not replaced during this art stage.

Receipts are under `D:/SeaplaneVR-Authoring/new-island/art-native/aaa05-canopy-v2-*`.

Both native editors closed cleanly and their host process exits were verified. No
Blender/Unreal owner or pending native operation remains at this checkpoint.

The [evidence archive](evidence.zip) contains 74 evidence files plus their hash manifest,
15,664,844 bytes. SHA256:
`3494db7ec91210053a2ff0ba228ad519b4fbcfa0c7449037778d8c4171bc5fe8`.
Every member hash and ZIP CRC was verified. Versioned Blender sources and native material
assets are retained separately in the repository.
