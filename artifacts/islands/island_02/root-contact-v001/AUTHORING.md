# Root contact revision 1

Parent: cliff-topology-v011/DriftwoodCove_CliffTopology.blend, SHA
3d2e601022b6a5a6f51bdda3bc17a20c5edcad9ab08773092144c0cb16f642e7.
Saved: DriftwoodCove_RootContacts.blend, SHA
9263c3ec44b0d84fd0141f2d94a9965f4cc3dd9c1b3fb962c53d7bf52b766119.

Base meshes and all 822 poses remain identical. A shared procedural modifier adjusts
231 root bases; 591 plants remain unchanged. Upper geometry at local Z >= 0.65 m is exact.
Accepted terrain is unchanged. Source normals use the inverse transpose of the smooth
deformation derivative. Current native map remains LagoonLight01; this is not integrated yet.

Read smooth-config.json, proposal.json and contact-verification.json. The proposal's four
sparse parity failures belong to unchanged plants with less than 2 cm exposure. The later
verification checks every changed sample against actual terrain volume: no failures across
137,528 samples, no new degenerate affected triangles. Do not reinterpret the old 233
highest-ray gaps as the current repair count or repeat its failed placement search.

Blender 5.2 node modifier inputs use
`modifier.properties.inputs.<socket_identifier>.value`. The old modifier ID-property
syntax is unsupported in this runtime. Inspected RNA and preparation failures are preserved
in the control archive. Direct nearest/radial projection was rejected for collapsed geometry
or visible folds; smooth-fit.py is the retained method.

Reproduction through Blender MCP: open the exact parent, run propose-all.py and
verify-contacts.py, then author-source.py in a fresh versioned output. The author script
refuses to overwrite the saved source. It saves and reopens; closure verifies saved modifier
values, mesh/pose signatures and terrain. Render evaluation is enabled for all 231 modifiers.
Viewport evaluation defaults off to retain shared-mesh authoring memory; enable one isolated
plant for inspection. Do not apply all modifiers destructively or duplicate whole crowns
as individual native assets.

## Next native action

1. Confirm no owner/listener; launch Unreal. Use serial official MCP list_toolsets,
   describe_toolset, then call_tool. Inspect saved LagoonLight01 and match
   lagoon-light-v001/study-world.json.gz and its five package hashes.
2. native-instance-map.json maps all 822 plants uniquely to 21 saved HISM components,
   with exact positions and <= 1.03e-6 basis error. Source IDs, instance indices and proposed
   width-delta/local-depth-in-centimetres are included. Inspect live components and all 22
   material graphs before mutation; the archived world has empty custom data.
3. Prefer the same analytic root deformation through per-instance parameters, retaining
   shared meshes and all LODs. This is a proposed implementation, not a completed runtime
   path. Check custom-data APIs, source-local position and instance vector transforms.
   All material sections must agree, including the five changed small plants. Preserve
   existing wind/material outputs. Correct normals and confirm WPO bounds, shadows,
   collision policy and LOD behavior. A shader edit does not change collision.
4. Local engine source confirms InstancedStaticMeshComponent has Blueprint-callable
   SetCustomDataValue and SetNumCustomDataFloats. MaterialTemplate.ush's vertex-stage
   TransformLocalVectorToWorld uses InstanceLocalToWorld for instancing. Inspect exact
   node classes and pixel interpolator requirements before authoring.
5. Capture matched native roots 0/131/329 and canopy/water-level views, review movement,
   measure cost, save/reopen an isolated root study, then integrate with LagoonLight01.
   Continue natural ground cover, beach/jetty/camp and playable delivery. Preserve NI-D09's
   accepted cliffs and flight/taxi/berth routes. NI-AAA remains active.

Controls: gates/mcp/aaa05-root-contact-source-1. PID 5960 closed cleanly; no owner/listener
remains. No Unreal session was launched for this source stage.
