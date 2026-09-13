# Fine-leaf canopy prototype — unassigned

AAA-05 progressed through source authoring, native import and a restored scene comparison.
This candidate is **not qualified for rollout**. The saved compact island, enclosed lagoon,
rock arch, Water_V3 and barrel jetty remain unchanged. NI-AAA is active.

The prototype has a more natural trunk and fine leaves than the current closed polygon
crowns. Its pale, sparse canopy leaves gaps in the wooded rim at distance. It does not
yet match the references' dense green canopy. The current planting was restored.

| Actual Unreal comparison | Current | Prototype |
|---|---|---|
| Close tree view | [Before](native-before.png) | [Prototype](native-prototype.png) |
| Whole island | [Before](aerial-before.png) | [Prototype](aerial-prototype.png) |

The prototype replaces only three existing groups during the comparison:12broadleaf,
9rim and198small trees. The remaining603plants use their original meshes. These are
monoscopic editor views, not played movement, headset evidence or final visual approval.

## Source and validation

- Three deterministic variants, four geometric LODs each. V3 counts:44,552 /20,876 /8,097 /
  3,380triangles. Each LOD fits inside its corresponding original all-LOD bounds, with
  the root origin retained. No planting, route, aircraft, water or jetty dimensions changed.
- Reuses the already archived CC0 Poly Haven IslandTree01 coastal-tree-v2 source and its
  original ten used textures. It does not distribute any user reference as a texture.
- V1 andV2 source trials retained. V1's global branch reduction retained thousands of
  tiny branch components at distance. V2 removed short components first but remained
  unnecessarily heavy. V3 uses that filter with stronger reduction.
- Source: `artifacts/islands/island_02/tree-prototypes-v003/DriftwoodCove_TreePrototypes.blend`,
  SHA256 `74b7b1fb0b24db6018c337c7dc6b3ee7cfd9330aad61f373f7dd19c216d3ee6f`.
- Twelve FBXs preserve source geometry, slots, exported normals and one UV channel.
  Native readbacks match all triangles, source corner positions and UVs. The later expanded
  native normal audit **fails**:348–408zero source normal corners and116–136zero native
  corners per LOD, plus large angular residuals requiring diagnosis. The updated verifier
  writes `TREE_SOURCE_NATIVE_NORMALS_FAIL` and exits1. Do not treat the earlier position/UV
  pass as complete normal qualification. This is an additional reason to keepV3 unassigned.
- Native folder `/Game/SeaplaneVR/Islands/Island02/TreePrototypes_V3`:three meshes and three
  island-only copies of existing materials. Four LODs, no collision, dithered LOD materials
  and explicit instancing usage. Source/home materials and packages remain unchanged.
- Python helpers compile. No C++ or Blueprint source was changed. No cost trial or package
  was justified for this visually unqualified candidate. No fresh-editor prototype approval.

## Native comparison and recovery

`aaa05-tree-v3-compare-1` is not a valid complete A/B. Setting the reflected material array
reinstanced Blueprint components and left retained component wrappers stale. Later baseline
labels therefore contained candidate trees. Restoration detected the wrong live bindings.
The saved map was never written. Only the known task-owned preview map and new material
packages were dirty. The materials gained instancing usage during first rendering.

Recovery saved only those three new material copies, then reloaded the original saved map.
The first strict Python dictionary comparison rejected ephemeral native colour-struct
addresses. The existing repository scene contract (which normalizes only those addresses
and retains its1e-6 numeric tolerance) subsequently verified the entire restored scene.
`aaa05-tree-v3-restore-verify-1` is the successful recovery receipt, with no dirty packages.

The corrected preview uses direct `SetMaterial` calls, retains the inspected four-slot
override-array length and validates live mesh/material readbacks after every switch.
`aaa05-tree-v3-compare-2` produced eight images in94.043seconds and reports
`TREE_COMPARE_RESTORED`:all219poses, bindings, full observed scene, camera and throttle
restored, no dirty packages. Original529home records and1697protected package hashes pass.
Editor15628 then closed cleanly; host exit verified. Blender25840 was saved/restored and
closed before Unreal started. Neither process nor a comparison callback remains active.

Saved map SHA256 remains
`4957c8170d7b343b19776d979a8b7620c1db57e827b141afb25933a8ccf7e965`.
The accepted foundation is260.37×253.98m with a cosy lagoon and a true navigable rock arch.

Minor retained execution errors:one source preview returned a list instead of the MCP
tool's required dictionary after rendering both images; a readback confirmed both renders
and clean source restoration. First native inspection returned an Unreal Array in JSON;
converting it to a list fixed serialization. FBX unit metadata is0.9999999776482582 from
Blender's floating scale; the verifier uses1e-7metadata precision and exact geometry arrays.

## Continue here

Compare the already licensed denser `island_tree_02` crown source, without rerunning its
historical home-island builders or parked impostor trial. Existing source previews were
reinspected and show a fuller spreading crown and darker green leaves:
`artifacts/environment/coastal-crown-v1/CoastalCrown.blend`, SHA256
`8bf55648b16716196eeed66fb7b0212b9443eb93523a464064ddeffc61da0e97`.
Its original concave leaf outlines and custom normals matter; do not replace them blindly
with rectangular cards or flatten strongly nonplanar leaves. Author a new island-only
derivative fitted to current envelopes, verify normals before import, and judge density
and colour in native lagoon/aerial views before population cost and rollout.

The raw ZIP retains source comparisons, native readbacks, both comparison attempts,
recovery, logs and owner/exit receipts. [Archive inventory](archive.json) pins every saved
prototype source/package and the verified ZIP hash. GAME-STATE owns the next active action.
