# Fine sand retained; natural tree replacement preserved

NI-AAA progress, not final environment approval. All 822 original bulky plants remain
replaced by the approved natural models. Their geometry and poses were unchanged in this pass.

The new island's rear beach now uses finer, paler sand, a gradual wet band and a broad
transition toward rougher banks. The material is confined to the existing 17 sand slots.
Terrain, collision, seabed and water bindings, jetty, aircraft and home actors remain exact.
Only the two serialized material fields for each of those 17 slots changed in the world.

The source texture is [Damp Beach Sand](https://polyhaven.com/a/damp_beach_sand), by
Dimitrios Savva, under Poly Haven's [CC0 licence](https://polyhaven.com/license).
Publisher metadata, original downloads, byte counts, MD5 checks and SHA256 provenance
are in `artifacts/islands/island_02/damp-beach-sand-source`. Three 4K source maps are
retained; Unreal limits them to 2K. The physical tile is two metres.

## Result and verification

- Map: `dc54c48010805a6311b8033dcec48a897c2da311d9e4a3c4c03a025f3cd7442d`.
- Previous map: `dfe4a6b702d3f9427a402080290893cb8b2fd3233819c24729cdaf370082de6e`.
- V30 terrain and canopy-v021 Blender sources remain byte-identical to the previous checkpoint.
- Five new ShoreDetail_V1 packages saved. Material compilation had no errors.
- Saved map reopened with the exact reviewed world. 529 home actors and 1697 protected
  home packages preserved; 41 destination actors remain.
- Final lagoon pipeline audit passed: 35 shore/seabed bindings, 34 cliff/ground bindings,
  all 822 plant roots, terrain meshes, seven clear route sweeps, 19 depth samples,
  105 cliff contacts, 16 jetty contacts and pinned water/reflection assets verified.
- Final four-stage comparison captured 240 frames per stage. GPU medians were
  9.90415/10.11945 ms for the candidate and 9.94150/9.85500 ms for the previous material;
  median difference +0.11355 ms. GPU p95 was about 13.5 ms. This is flat D3D11 SM5 editor
  evidence on RTX 3070, not VR or full performance acceptance.
- All four final moving-camera samples were inspected. Screenshot capture stalls leave
  roughly eight-second gaps, so these do not establish smooth continuous motion.

Reproduction, asset pins, exact saved world and rollback details are in
`artifacts/islands/island_02/shore-detail-v001`. Its `retention.py` verifies the stored
material before the lagoon pipeline binds it. Native requests, responses, failed attempts,
all comparison images and cost CSVs are preserved in `raw.zip`.

## Decisions and failures

The first fine-sand colour was too dark/brown. The lighter version exposed the continuous
smooth collar under the cliffs. A strict slope mask then made bright strips on uneven
ground. The retained version uses a broad slope transition within the sheltered rear
beach footprint. Close and inner-wall views show a useful beach improvement; this is
not acceptance of the surrounding cliff geometry or lighting.

The initial APPLY check counted 17 fields, but the observer exposes both effective and
override materials. Read-only inspection found exactly the 34 expected fields; recovery
verified their exact declared paths without further scene changes. Desaturation's first
input is unnamed, not `Input`; its actual pins were inspected before connecting the two
existing unconnected nodes. The CSV parser excludes the metadata footer before requiring
exactly 240 frame rows. A pipeline path check was corrected to support the project's
versioned source junctions on D:. Failed receipts remain archived; tolerances were not relaxed.

The earlier intact cliff-patch-v001 was rejected after actual local and wide source views:
its two attached slabs do not match the retained wall's geology. It is source-only and
was never imported or retained in Unreal. The closed crop and context preserve every
original source object and all 822 plants. Details are in that version's manifests.

## Remaining work

Uniform cliff-foot strips, repeated cliff beds, vertical joins and blurred arch faces still
need coherent geometry work. The water edge is hard and large angular dark regions are
visible in the moving-camera samples. The jetty needs weathered wood/barrels and the
small camp. Full-rate moving review, final performance/VR evidence, current packaging,
played arrival and user visual review remain open.

The public launcher still selects the older lagoon-ripples1-1 package. No current playable
package was produced by this beach pass. Resume the single NEW-ISLAND block in GAME-STATE.

C: reached zero free space during the pass. Three workspace directories were moved with
hash verification and junctions preserving their original paths: the pre-V28 map backup,
the MCP Python runtime and old build-cliff-join27-1 package. The last move freed about
2.3 GB. No files from those directories were discarded and the public launcher was unchanged.
