# Joined limestone study — technically verified, visually not retained

All 822 natural plants remain in the saved game. Terrain V25, canopy-v018,
SurfaceV7, WaterV5 and map
`77b3bdf87843677445d481ddfaec8e445bdd762433f454182ee4e8437c1b9386`
remain authoritative. No playable package changed.

The seventh source study joins a repaired Rock Face 02 surface directly into
Sector 08. Its finer horizontal ledges survive in Unreal, but the close comparison
still shows a distinct patch against the coarse surrounding wall. It is not
retained as an environment-art improvement. The saved world was restored exactly.

| Saved wall | V7 comparison |
|---|---|
| ![Original wall](native-before-detail.png) | ![Joined rock study](native-after-detail.png) |

The original CC0 Rock Face 02 source is unchanged. Its original 4.870 × 4.734 m
face was rigidly aligned and uniformly scaled by 3.4 before cylindrical fitting.
Source boundary repair removed 0.202682% of original surface area, filled small
holes and omitted one disconnected 10-vertex fragment. See the preceding
[donor review](../2026-09-15-cliff-scan/README.md) for provenance and rejected sources.

## What failed and what worked

1. V1 was closed topologically, but had a smooth triangular frame around the scan.
2. V2 retained the old grid in the join and blended the scan perimeter over 2.2 m.
   V3 restored surviving original sharp-edge flags. The geometry still contained
   2,114 finite crossings involving new faces; the repaired donor baseline had four.
   These versions must not be exported or promoted.
3. V4 clipped a local volume and remeshed it at 0.08 m. The local volume was closed,
   but Boolean self-intersection processing damaged the retained outside and union.
   The failed union had 2,747 nonmanifold edges. Its arrays and local remesh survive.
4. V5 preserved a valid outside shell by disabling that processing. A Manifold union
   left five four-face edges. V6's Exact union left two. Numerical welding probes
   did not qualify either result. These are failed unions, not saved game revisions.
5. V7 clipped only the rebuilt exterior between angles 93.075–106.675 degrees and
   Z 12.5–35.5 m, discarded six tiny detached components, and stitched its
   single 2,091-vertex perimeter into the original terrain with constrained
   triangulation. This removes the almost coincident overlap surfaces that caused
   the union slivers. No tolerance or acceptance gate was relaxed.

![First source join](source-v1-wall.png)
![Seventh source join](source-v7-wall.png)

V7 contains 193,310 vertices and 386,620 triangles in the edited sector, with closed,
consistent winding and positive volume. All 47,216 original triangles outside the
authored opening remain exactly present. The new surface has no zero-area triangles
and no nonadjacent finite crossings involving changed triangles in the recorded BVH
review. That review excludes shared-vertex neighbours and coplanar containment; it
is not a complete mathematical self-intersection proof.

The other 839 objects match the canonical source in geometry, UVs, sharp flags,
materials and transforms. All 822 five-point source root supports pass. Custom
corner normals were not separately hashed. The full 840-object scene was saved and
reopened with exact vertex/triangle readback.

## Unreal comparison

Unreal 9080 inspected all 18 retained meshes and the protected home state first.
The import initially stopped because Interchange used the Blender mesh-data name
`SM_Island02_Sector_08_StitchedVolume`. The five imported assets were inspected;
the helper resumed that exact FBX import, saved its build/collision settings and
verified all 386,620 triangles and positions with zero coordinate error.

Only one actor's mesh reference changed during the unsaved comparison. The complete
represented state of every other actor, and every other represented property on the
target actor, matched. Existing material overrides were retained. Checks passed for:

- 12 new source-derived cliff contacts, maximum error 0.0006958434 cm;
- seven landing/taxi/arch/turning clearance sweeps;
- all 822 natural plant instances and native ground controls;
- both jetty meshes and 16 jetty contact controls;
- 529 home actors and 1,697 protected packages.

Matched inner-wall, close-detail and aerial views were captured and inspected.
The patch's layers are finer, but its perimeter and change in geological scale
remain conspicuous. No motion, performance or package qualification was performed
for this rejected visual result. The extra 318,764 sector triangles are not a
production performance acceptance.

| Saved aerial | V7 comparison |
|---|---|
| ![Original island](native-before-aerial.png) | ![Pilot island](native-after-aerial.png) |

RESTORE reloaded the map, compared the entire represented world and every package
hash, and cleared the owned preview state. The map hash is unchanged. Unreal then
closed cleanly; Blender 19524 had already reopened the canonical 840-object source
cleanly and exited before the Unreal handoff. Both listeners/processes are absent.

## Continuation and evidence

Keep V7's direct exterior stitch as the working geometry method. Before another
native comparison, develop a fracture-shaped footprint and align major ledges with
the surrounding wall through a wider, deliberately authored transition. Start from
canonical canopy-v018 in a fresh version; do not promote or tile the current panel.
Preserve the natural plants, compact lagoon, arch, home island, water and jetty.
Massing V28 remains unused. NI-AAA and final delivery remain open.

V7 source SHA256:
`c954cd1be2db2fa4d9d71b97dc493952387dde1f39cbf2c5f718c973c51cdf33`.
FBX SHA256:
`3f7c363b6e73eed4bf0fd2ecef23c8671753a69a8a3e53e9046264e93bd74ba3`.
Native expectations SHA256:
`b608e24440197eeaa2fa9acaba16a8da0b95682f6d59c8d388e82cbbe24f1ea3`.

`manifest.json` pins every study asset and every `raw.zip` payload. The raw archive
contains the source requests/results, failed attempts, native comparisons and exact
restoration evidence. Files live on new D-drive storage; old caches and archives were
not moved or deleted. The Git index was re-encoded in supported format 4 with exact
entry/flag equality and a backup, documented in the checkpoint directory. This is
PROGRESS toward the active goal through a working geometry method and a concrete
visual diagnosis, not a retained cliff change or final AAA acceptance.
