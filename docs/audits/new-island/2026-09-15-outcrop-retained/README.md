# Retained outer shoulders and supported natural canopy

V30 terrain, canopy-v021 and SurfaceV8 are saved in the production island map and
verified after a fresh Unreal reopen. All822 original bulky plants remain replaced by
the approved natural models. This is a bounded improvement within the active NI-AAA goal.

The two revised outer shoulders use unequal inclined outcrops, finite bedding and
irregular buttresses. GroundFeatherV2 derives the soil-to-stone transition from their
actual new ground footprints, removing the former hard brown cap polygons. Thirty
plants move only to preserve ground support; their models, rotations and scale remain
unchanged. The other16 terrain meshes match the previous source exactly.

## Saved revisions

- Map SHA256: `dfe4a6b702d3f9427a402080290893cb8b2fd3233819c24729cdaf370082de6e`.
- Complete18-mesh terrain: `78ce37dfc7b5e2158f75ba3c04d8653a110fe342ec8f9a897ceeebb40972dbb8`;1,981,118triangles, closed solids.
- Complete840-object canopy: `b2d43575d3e058c6a36f4003a7db7dcce4ce3b780ddd43e1842a4cfd8d2f7b37`;822plants/21prototypes.
- Canonical native packages: Massing_V30 and Surface_V8. Ground parent is the qualified
  GroundFeather_V2; rock parent remains Surface_V6. Water_V5 and Lagoon_V1 remain current.
- Runtime selectors: massing-v030, canopy-v021, SurfaceV8; previous terrainmassing-v029.
- Qualified preview: `aaa03-rim-v25-bind-1/world-qualified-preview.json.gz`.
- Native retention: `aaa03-v30-save-1`; fresh audit: `aaa03-v30-fresh-audit-1`.

## Evidence and limits

Source save/reopen verifies full geometry, UV, sharp-edge and corner-normal signatures.
All822roots, spacing and protected prisms pass;9269shared terrain controls are exact.
Fifteen passage rays,9arch contacts,19depth controls and the shore hinge pass. Complete
1024px depth, filtered depth, coverage and encoded PNG are byte/numerically identical
to V29, preserving the V25 bathymetry provenance through WaterV5.

Native checks verify all18meshes against the exported arrays;822plant roots; collision,
jetty contacts and protected routes;529homeactors/1697protected packages. The integrated
world is compared to the qualified combined preview, allowing only canonical asset
paths and terrain tags, and separately to the saved baseline for the declared changes.

Two native camera passes produced54 and55PNGs. Frames0/20/40/final of each were reviewed;
the sequence is sparse mono evidence, not full-rate video, played flight or VR proof.
Six balanced240-frame stages per view measured the whole mesh/pose/material change.
Close candidate GPU medians10.739..10.938ms, paired delta+.010..+.079ms; aerial medians
9.661..10.373ms, paired delta-.171..+.283ms. Same mono D3D11/SM5 editor at100% resolution;
both asset sets loaded, so these do not establish added resident memory or native90VR.

The first two timing attempts failed because native quaternion round trips changed
text hashes despite satisfying the existing1e-6 numeric contract. The second was
recovered exactly with the original source transforms. The successful recipe verifies
all numeric rows before normalizing only the redundant digest for the previous control;
candidate stages/restoration retain strict full-world hash checks. Failed recipes and
raw receipts are preserved. No numeric thresholds changed.

## Visual review and next work

Actual native close and outer comparisons improve the rocky silhouette and remove
hard brown cap polygons. Some broad pale facets, straight ledge outlines, sparse canopy
gaps, regular lower bedding and abrupt shoreline contacts remain. The retained source
is an incremental improvement; it is not a claim of finalAAA quality.

Fresh aerial, arch-passage and inner-wall PNGs from Unreal7536 were actually reviewed.
The aerial preserves the irregular rim and all natural plants, but still shows wide
pale bare caps. The arch frames the enclosed lagoon correctly; its near faces remain
smooth and blurred compared with the reference. The inner view exposes repeated small
beds, vertical transitions and a straight, uniform beach band. The visible jetty remains
intact; these images do not establish final contact-detail quality.

Next prioritize the inner-wall/arch defects visible from the aircraft, using the newly
captured inner and arch views as the baseline. Stable defects: NI-AAA-INNER01 (repeating
beds and vertical joins), NI-AAA-ARCH01 (smooth, blurred near arch faces),
NI-AAA-SHORE01 (uniform beach band/contact), NI-AAA-CANOPY01 (bare caps and canopy gaps).
Do not spend another unchanged pass qualifying the retained outer-shoulder patch.
Prioritize the largest visible remaining cliff/shore defects;
continue lagoon/shore appearance, beach/jetty/camp detail and integrated lighting.
Preserve all822natural models, current compact footprint,16x8m arch, actual aircraft
and jetty dimensions and the approximately one-minute journey. Do not restart the
completed bulky-tree replacement or repeat this unchanged qualification.

Current package, played arrival and final user visual review remain outstanding.
Existing D3D11 debug-shader, CPU-access/navigation and EOS warnings remain historical
limitations. NoC++ or Blueprint changes were made in this pass.

The manifest pins sources, native assets, map/selectors and every raw ZIP member.
`raw.zip` includes serial MCP requests/results, both motion sequences, successful and
failed cost receipts/CSVs, recovery, source authoring, integration and fresh readback.
