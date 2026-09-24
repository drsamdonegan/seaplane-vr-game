# Continuous cliff trials 4 and 5

Both comparisons were rejected, removed and purged through Unreal MCP. The saved compact lagoon remains at 514 actors and 1,546 packages with the selected V7 material. The complete limestone-bedded-2 build remains selected in both launchers.

Trial 4 cropped the central Coastal Cliff 04 scan and removed its apron: 42,562 triangles across 45 metres, with face scale 2.5 and depth scale 1.25. It was mostly hidden by the existing lower wall. Source rays confirmed the lower profile projects several metres farther into the lagoon than the 20 m profile used for placement.

Trial 5 used the measured 2.5 m profile. It exposed the section, but its abrupt cut edge and slab-like appearance failed the visual review. Its matching scanned material was also rejected for brown, soft detail and a conspicuous material boundary. Three geometry views and two material views were inspected in actual Unreal. Neither trial changed the playable map or collision.

Native source/render comparisons verified every triangle, winding, position, normal and UV in both trials: zero position error, UV error under 3e-8 and normal component error under 0.003938. These checks proved transport only. Restored full-world checks and exact original package hashes passed before closing each editor.

The evidence index retains 92 hashed file records in 56 deduplicated ZIP payloads (aliases identify identical files), including renders, native readbacks, restoration/purge receipts and source exports. Separate verified native rollback ZIPs remain local under `gates/cliff-continuous/rejected-native-assets-4.zip` and `rejected-native-assets-5.zip`. Failed Blender sources remain local and are not production assets.

The next source is Poly Haven's CC0 [Namaqualand Cliff 02](https://polyhaven.com/a/namaqualand_cliff_02), authored by Dario Barresi and Rico Cilliers. Its clay review shows stronger angular structure. This is source suitability work, not visual acceptance. The new trial fits its complete open boundary into the actual wall, addressing the cut-edge failure explicitly. Full AAA completion remains unproven.
