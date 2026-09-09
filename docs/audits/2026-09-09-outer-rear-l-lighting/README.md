# Rear-left outer-cliff lighting preparation

The production Rear_L surface now uses 20 lighting sections at 1024 while retaining all 30,449 original triangles. Native winding, full shading basis, UV0/UV1 and colours match the prior surface exactly. The new lighting channel passes overlap, collapse and four-pixel padding checks with a minimum 4.3252 texels/m. The unused UV3 channel prevents chart welding during import.

Three paired measurements per view add zero beach draws and 35 aerial draws, with a largest paired GPU increase of 0.03385 ms. Full candidate medians are 9.32-9.35 ms beach and 16.98-17.15 ms aerial in the RTX 3070 D3D11/SM5 editor. This supports the bounded one-mesh LOD0 exception; it does not establish PSVR2 performance. Coefficient-pair full-mip scenarios are 26.67/53.33 MiB for 8/16-byte blocks, excluding atlas overhead, other lighting layers, VLM and runtime residency.

Explicit save and fresh-editor audit pass: 499 actors, 1,484 packages, map SHA 9ee7ab4bc70de12d719ffefb49aeec29714fd60e0e8e8d64d5ffa5682576837a. Exactly 20 mesh packages were added; all 1,463 prior non-map packages remain unchanged. Every section is bound once and all unrelated world/collision properties are preserved, including the latest cockpit-fit aircraft and controls.

The matched beach, cliff-foot and aerial preview PNGs were opened and inspected. No new surface, material or silhouette regression is visible. Regular terraces, broad dark bands, plain pier, flat grazing water and canopy repetition remain below the AAA brief. This is lighting preparation; no bake or art-cap reset occurred. Flat-surface integration, the one remaining C-L1 bake, current combined package and moving stereo/PSVR2 verification remain open.

Fresh beach and aerial PNGs were also opened after reopening; they reproduce the reviewed preparation without a new visible regression. The raw readbacks, paired CSVs and comparison captures are retained in evidence.zip with a verified SHA-256 index.
