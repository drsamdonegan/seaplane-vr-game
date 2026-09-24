# Scanned cliff suitability — source studies rejected

The accepted tree replacement is preserved: all 822 new-island plants use natural
families. No Unreal asset, saved map or playable package changed in this study.
Terrain V25, canopy-v018, SurfaceV7 and map
`77b3bdf87843677445d481ddfaec8e445bdd762433f454182ee4e8437c1b9386` remain authoritative.

## Why the fitted Coastal Cliff 04 was rejected

The original CC0 scan has an actual width of 86.772 m and height of about 11 m.
Blender MCP inspected its mesh, face direction, connected components, original UVs
and licensed textures before fitting the LOD1 surface around the rear lagoon.
The original source file and textures were not edited.

The first fit used disconnected foreground boulders in its front datum. This pushed
the main cliff outward; cropping at the existing outer ridge removed upper faces,
leaving a large gap below the wooded rim. The second fit used only the principal
connected component and reduced depth scale from 3 to 2.2. It retained all 346,541
vertices and 690,774 triangles of that component. Saved/reopened vertex coordinates
and original corner UVs match exactly.

![Second fit in clay](scan-wall-v002-clay.png)

The original scanned colour and tangent normal maps were then inspected in a
temporary Cycles daylight render. The fitted face reads as tall, rounded slabs,
with insufficient horizontal bedding for the reference limestone. Exposed upper
joins remain. This is a geological-shape rejection; lightening the brown scan
colour would not establish the required layered structure.

![Second fit with original scan material](scan-wall-v002-material.png)

These are Blender source studies, not Unreal comparisons. Their water, lighting
and other context materials are temporary and do not represent the runtime scene.
Both studies remove reference inner-wall faces from 12 sectors and therefore have
open terrain. Their manifests explicitly say `retention_ready: false`. The 822
plants are unchanged reference placements, not reprojected or validated against
the new surface. No collision, motion, cost, save or package gate was claimed for
these rejected candidates.

## Other existing licensed sources

Three local CC0 assets were surveyed without modifying the originals:

- Coastal Cliff 02: 40.928 m wide, about 10.054 m high. Long, low proportions and
  broad cracked/eroded structure do not solve the height/stretching problem.
- Namaqualand Cliff 02: 20.228 m wide, about 7.187 m high. Strong angular masses,
  but large blocks and sparse bedding. This is a rock-form scan, not verified
  limestone. Its first image was blank because LOD1's view-layer collection was
  excluded. Enabling the review layer and rendering again revealed the surface;
  the blank image is retained as a failed preview, not suitability evidence.
- Rock Face 02: 4.870 m wide, about 4.734 m high. Its horizontal ledges are closer
  to the references. The older home-island assembly campaign already showed that
  enlarging and burying overlapping sheets creates exposed modular joins.

![Rock Face 02 source bedding](rock-face-02.png)

Next test one modestly scaled Rock Face 02 section, preserving its aspect ratio
and actual ledges. Join its boundary directly into a closed terrain surface,
including the upper and lower transitions. Do not repeat a large overlapping
sheet assembly or wrap a low scan around the entire lagoon. A source comparison
must justify native integration; plant reprojection and route/contact checks
must accompany any eventual retained geometry change. V28 remains unused.

## Persistence and evidence

- V1 source SHA256: `a0a3359d05bf5154bb39c0dadbe882af360c43b6de010fd0b0de90cea51db76f`.
- V2 source SHA256: `822f262695264692723cc6f5b848776871314c6d1366a9a41d822fe0408e0790`.
- Each revision includes its executed source-author snapshot. The current helper
  adds a stricter D-drive guard and a temporary material-preview operation.
- Blender 25588 reopened the canonical 840-object canopy source cleanly, with
  exact source/map hashes, then closed. No scene process or MCP listener remains.
- `raw.zip` preserves MCP requests/results, donor geometry surveys, source views,
  failures, provenance and helper snapshots. `manifest.json` hashes every payload
  and study asset. New storage is on D; existing caches were not moved or deleted.

GAME-STATE owns the exact continuation. NI-AAA remains active; this study does
not deliver a new retained cliff or establish final environment quality.
