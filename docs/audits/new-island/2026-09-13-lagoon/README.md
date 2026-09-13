# NI-AAA lagoon materials and joined shelf

AAA-04 progress, 2026-09-13. This is a saved art intermediate, not final AAA acceptance.
References 1 and 6 guided the clear water, pale shore and underwater shelf relationship;
references remain NOT TO SCALE. The accepted jetty, routes and home environment are retained.

## Appearance and source

Actual Unreal inspection found the island's flat blockout sand/seabed materials were
responsible for much of the chalky lagoon floor. Two island-only instances in
`/Game/SeaplaneVR/Islands/Island02/Lagoon_V1` now use the inspected, unchanged home
`ShallowBed_V2/M_CoastSand` parent and its existing sand/gravel textures, wet roughness
and depth absorption. Sixteen sand plus seventeen seabed bindings are verified. Existing
32 rock/ground bindings in Surface_V2 remain. The shared water actors, water shader,
physical water height, lighting and home asset bytes were not changed.

The first material-only result removed the milky floor but exposed a circular floor edge
and a narrow shallow band near the jetty. Blender V5 raises only the submerged first shore
row near the beach to a 6.8m-deep shelf. A five-ring floor joins the actual shoreline edge,
retains the 18m centre depth, and extends/blends down to 46m through the entrance.
The other three shore rows and every dry cliff vertex at or above 3.5m are unchanged.

- Source: `artifacts/islands/island_02/massing-v005/DriftwoodCove_Massing.blend`.
- Source SHA256: `3d6ea2e59ea071ecfbbece08fdec498161ea005a080564716b6bae1d6ec294b6`.
- Config: `scripts/game/new_island_massing_v5.json`; geometry module V5 delegates dry
  geology to V4. Seventeen closed manifold meshes, 1,122,066 triangles.
- Fresh saved Blender readback passed. Shelf check: 2,320 joined boundary controls at
  0.01cm rounding; zero added/missing dry points across all sixteen sectors; source route
  depth checks meet the 6m requirement. The y=150m route sample is about 11.675m deep.
- Native expectations SHA256:
  `e792d2eaea3a76087615b733cce3763c54b17b1424d29ec11e3eca8097f21bd7`.
- Native terrain: `/Game/SeaplaneVR/Islands/Island02/Massing_V5`, tag `island_02:massing_v5`.

## Native verification and persistence

Editor19616 imported all seventeen meshes with zero source/native coordinate error,
then replaced only the existing terrain bindings and tags. The unchanged floating jetty
remains the eighteenth destination actor. All 529 protected home actor records and 1,697
non-map home package bytes remain exact.

The native check passed 96 actual cliff contacts (maximum error 0.004448633cm), 23 depth
samples and four clear route sweeps. Jetty source/native geometry and sixteen contacts
passed. Shore hinge stays 10.9498cm above ground; closest barrel stays 70.8033cm above
the seabed. These are static checks, not a new played flight, taxi or moving-jetty test.

`ART_LAGOON_SAVE` explicitly saved V5 + Surface_V2 + Lagoon_V1. Current map SHA256:
`1590caecfcbcaacc2cdf0631816d36e08926643af08a0ee0c068436f477dc7b7`.
The nested pre-save massing check records the previous map hash by design; the outer
save result records the saved bytes. Fresh editor3416 `ART_LAGOON_AUDIT` passed with the
same map SHA, all 65 material overrides and all native geometry, route, jetty and home
preservation checks. Receipt: `art-native/aaa04-shelf-fresh-audit-1/result.json`.

Receipts under `D:/SeaplaneVR-Authoring/new-island/`:

- `aaa04-shelf-author-result.json` and `aaa04-shelf-check-result.json`: saved source and
  read-only source continuity/depth checks.
- `art-native/aaa04-lagoon-inspect-1`: actual water, seabed and material graph inspection.
- `art-native/aaa04-lagoon-preview-1` and `aaa04-lagoon-save-1`: first material-only pass.
- `art-native/aaa04-shelf-import-1`, `aaa04-shelf-replace-1`, `aaa04-shelf-save-1`:
  imported geometry, reversible placement, protected scene/contact checks and explicit save.
- `native/aaa04-shelf-reopen-close-1`: clean close request for editor19616; host exit verified.

Rollback V4 + Surface_V2 + Lagoon_V1 map SHA256:
`cddb64aa501260ec2cefe95a73766533d663d89274e57898b62197e4df95b56d`, with the before-map
copy and original actor bindings in `art-native/aaa04-shelf-replace-1`.
Earlier V4 geology and source provenance remain in the [geology checkpoint](../2026-09-13-geology/README.md).

## Actual visual review and remaining defects

Unaltered 1280x900 Unreal images were inspected at fixed cameras:

- `art-native/aaa04-lagoon-overhead-1/lagoon_overhead.png` and
  `aaa04-lagoon-jetty-1/jetty_float_height.png`: V4 with new materials.
- `art-native/aaa04-shelf-overhead-1/lagoon_overhead.png`: V5 joined floor; old circular
  boundary no longer crosses the mouth; the jetty-side shallow band is broader.
- `art-native/aaa04-shelf-jetty-1/jetty_float_height.png`: blue/turquoise water around the
  barrels, with visible sand/gravel variation and the existing small ripples.
- `art-native/aaa04-shelf-taxi-1/entrance_taxi.png`: entrance waterline context. This is a
  static viewport, not played taxi footage.

A04 is improved, not closed: thin shoreline-end edges remain visible from overhead;
shallow stones and natural breakup need more work; water is strongly sky-reflective at
grazing angles and cliff shadows dominate part of the lagoon. Moving optics, wave/contact
coherence, final reflections and cost still need review. A05 remains an even pale beach
strip requiring talus, wet contact and grading detail. A06 remains pale regular jetty
surfaces and absent camp. A01/A02 still include a broad horseshoe, bare speckled brown
ridge and soft-looking rock in places. A03, the absent wooded rim, is the largest missing
reference trait and is the next art pass; judge geology again with that canopy in context.

No C++ or Blueprints changed in this pass. Known Unreal SM5 CustomDepthWorldUnits debug
shader X8000 errors remain in screenshot logs; no island material compile failure is
reported. Frame timings, memory/streaming, headset performance, final played arrival,
current package and user visual refinement remain outstanding. Public package remains
the previous home-island build. NI-AAA stays active.

## Continuation and archive

Editor3416 clean closed after the successful fresh audit; host process exit was verified.
No Unreal/Blender process remains owned at this checkpoint. The next stage is the wooded
rim. Read-only native discovery in `art-native/aaa05-canopy-inspect-1` inspected 70 HISM
prototypes across 92 groups (28,057 existing home instances), including the 21 four-LOD
CanopyNormals variants and PineMaterial_B. No new-island foliage was placed. Those records
provide actual bounds, LODs and material overrides; they do not establish visual suitability.
Inspect the retained Blender sources and native appearance before selecting a palette.
The old low-poly pine primitives have off-centre pivots and should not be selected by name.

The [evidence archive](evidence.zip) contains 75 receipts, source/recipe records, unaltered
images and completed editor logs, including the supporting canopy discovery. ZIP integrity
and every listed file SHA256 were verified. Size: 14,349,041 bytes. SHA256:
`c7ea5d931284ad489b72f6eafce24d6de7daff61a0adb2dcd8071c69c680b491`.
