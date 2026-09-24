# Wider limestone transition — source rejected

All 822 natural plants remain in the saved game. Terrain V25, canopy-v018,
SurfaceV7, WaterV5 and map `77b3bdf87843677445d481ddfaec8e445bdd762433f454182ee4e8437c1b9386`
remain authoritative. No Unreal assets, map or package changed in this continuation.

The V8 study moved the repaired V7 surface into the original wall's broader curve.
It sampled both walls in a shared cylindrical chart, separated their broad shape
from the fine scanned relief, and extended measured bedding into an irregular
transition. The wider join creates smooth horizontal framing around a still-visible
inset. This is a source-level visual rejection; it was not exported to Unreal.

| V7 | Rejected V8 |
|---|---|
| ![V7 source wall](source-before-wall.png) | ![V8 source wall](source-v8-wall.png) |

The full 840-object source saved and reopened with exact vertex readback.
Only Sector 08 changes: 193,310 vertices and 386,620 triangles, as in V7.
172,548 vertices move radially by -2.096 to +2.229 m. The mesh remains closed,
consistently wound and positive-volume, with zero zero-area faces. All 39,908
original triangles outside the expanded authored region remain exact.
The recorded finite edge/face crossing review found no new nonadjacent crossings;
it excludes shared-vertex neighbours and coplanar containment, so it is not a
complete mathematical intersection proof. All 822 five-point plant support checks
pass; the other 839 objects match geometry, UVs, sharp flags, materials and poses.
Custom corner normals were not separately hashed. These checks do not qualify the
rejected art or establish native collision, motion, performance or package results.

Source SHA256: `c89d6e00df9bfae0cc6cab70fb1c6663ec090395c5d92b7ff2e13e0c858654e5`.
The authoritative source is reopened clean and exact; Blender PID20812 was then
terminated after its queued timer quit did not exit the background MCP server.
No editor processes or 8000/9876 listeners remain. Unreal was not opened.

## Broader source review

Public Sketchfab metadata and creator previews were read on 2026-09-15.
The API reports these assets as CC BY 4.0; no model payload was downloaded:

- [Sea cliff rock face, axonite](https://sketchfab.com/3d-models/sea-cliff-rock-face-e4bf57abe35f4df3b6f4c0f32507091f): horizontal ledges and irregular fractures look closer to the references. Size, geometry, usable coverage and suitability remain unverified.
- [Beach cliff rock face, matousekfoto](https://sketchfab.com/3d-models/beach-cliff-rock-face-cceaa2c8a2f04e91953765e47790f02a): diagonal bedding and incomplete boundary are less suitable for this wall.
- [Cliff Face V2, James Tubbritt](https://sketchfab.com/3d-models/cliff-face-v2-2c744dd10d0341a685276d3f1f3849eb): strong vertical slabs differ from the required horizontal limestone layers.

Creator thumbnails and exact public metadata are archived in `raw.zip` for source
review with attribution above, under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
The sea-cliff download endpoint returned HTTP401 requiring authentication. The CUA
browser failed to initialize; no browser/account actions occurred. Do not bypass
that access requirement, request credentials in chat, or make this optional asset a
blocker for the goal. A thumbnail is not a source-geometry suitability check.

## Next action

Stop widening or tiling the isolated scan patch. Author a complete reference-led
hero face, including its upper shoulder and lower rock/beach transition, in a fresh
`hero-wall-v001` source from canonical canopy-v018. Shape connected unequal limestone
beds and terminating fractures across the full face before adding scanned fine relief.
Use explicit large geological shapes rather than another noise-amplitude or radial
blur adjustment. Keep the verified V7 stitch method only as a technical option.
Do not introduce a new third-party asset until its licensed source is accessible.

Start with the rear wall visible from the inner-wall camera: a roughly 45–65 m wide
section reaching from the existing cliff foot to the wooded rim, dimensions adjusted
to the actual source. Preserve the arch/shore/outer boundary. Retain the 822 natural
plant assets; if reshaping the shoulder requires local root reprojection, record and
verify those changes rather than masking full-height columns of old cliff. Inspect
neutral close and wide source views before native import. A qualified candidate then
needs the established native, motion and cost checks. GAME-STATE owns the live queue.

NI-AAA remains active. This turn provides a rejected-art diagnosis and a concrete
change of method; it does not deliver a retained cliff improvement.
