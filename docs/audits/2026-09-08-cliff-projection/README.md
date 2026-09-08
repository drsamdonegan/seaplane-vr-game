# Main lagoon cliff material: diagnosis and prepared inspection

The next art pass targets the cliffs seen from the beach and pier. The current
saved beach view still shows repeated horizontal bands, smooth ledges and abrupt
joins around the scanned patches. The grove is adequate as background for this
stage, following the user's latest instruction. Further forest work is deferred.

No cliff candidate has been authored, imported or previewed in this checkpoint.
The last saved art change remains the [beach gravel pass](../2026-09-08-beach-detail/README.md).
The production world is an improved prototype and remains below the AAA target.

## Evidence and interpretation

The previous native beach inspection finds five main cliff components using
`MI_Rock_Island`, with the same generated limestone colour and normal textures
in each of their A/B channels. The original `build_rock_ws.py` recipe explains
those channels: A and B are XZ/YZ projection directions, not two intended texture
variants. Identical images there do not establish a binding mistake.

The recipe scales world position by `RockWorldScale`. The observed instance value,
0.0005259999889, corresponds to about 19.01 m per repeated tile. This is a mapping
period inferred from code and native parameter evidence, not a measured physical
size of the generated image. There is no active XY projection for horizontal
surfaces; the recipe explicitly accepts stretching on plateau tops under canopy.

An earlier native graph inspection agrees with the recipe's normal path: blend
the two sampled normal vectors, multiply the whole vector by `RockNormalStrength`,
then feed a material with tangent-space normals enabled. It contains no transform
that aligns those sampled normals to the world projection directions. Multiplying
all components also does not independently adjust surface slope. These are specific
mapping concerns to inspect and correct; their visible contribution has not yet
been isolated in a native comparison.

The historical graph read does not prove every edge's output channel, and this
checkpoint has not recaptured the graph. Current saved material bytes and the
recent native parameter/node inventory are pinned in `findings.json`. A new
read-only `review_cliff_projection INSPECT` operation is prepared to confirm the
current graph, five target bindings, texture settings, selected actors, clean
world and existing foliage policies before any mutation. It has not run yet.

## Headset handoff and launch checks

Editor 47152 started at 15:12:26 Sydney while the controls task was launching
a newly requested headset test. The environment task discovered the overlap and
closed its editor through Unreal MCP without a visual change. Native closure
checks passed for 344 actors and all 1,295 package hashes, with clean assets.
The log records normal exit at 15:14:25 Sydney, and the exact process was absent.

Both authoring launchers now refuse to start when a `SeaplaneVR*` test process
exists. Blender also checks for an existing Unreal/Blender authoring process.
A live probe verified both refusals while renderer 28768 and bootstrap 42600
remained alive and no authoring process was created. The first Unreal probe omitted
the required EngineRoot and stopped before launch; the corrected probe passed.
These are process preflight checks, not an atomic ownership lock. Coordination
with the controls task is still required before launching.

The controls task subsequently closed that game normally to replace it. It
confirmed the user's test session was still in progress: focused
validation and fresh packaging would be followed by an immediate headset launch.
The absence of a game process between builds is therefore not a GPU handoff.
Environment authoring stays closed pending the controls task's verified release.

## Next execution

1. After the test handoff, inspect process identity and launch the production
   project with `Start-UnrealMcp.ps1 -EngineRoot 'C:/Program Files/Epic Games/UE_5.8'
   -NoHmd -EvidenceDirectory <fresh directory>`. Discover and describe the builder
   toolset, then call `review_cliff_projection` with `INSPECT` and a fresh run ID.
2. Use that graph to specify one correction: consistent world projection for colour
   and normals, including exposed ledges. Preserve the existing colour/depth
   treatment while evaluating the projection. Review source material on the
   existing cliff geometry through Blender MCP before native application.
3. Compare the candidate with the saved material from held beach, pier and close
   cliff views using the runbook's warmup/capture procedure. Review repetition,
   bedding scale, ledge stretching, lighting and visible patch boundaries together.
   Shader correctness alone cannot pass the visual gate or resolve geometry joins.
4. Save only a visible improvement, record incremental rendering cost and verify
   after reopening. Preserve terrain, collision, routes, water and background grove.

The new projection study has used zero of three source cycles and zero of three
native visual cycles. Earlier cladding, edge-extension, scan-assembly and
heightfield campaigns remain parked at their existing caps. Completed beach
comparisons do not need repeating. Full AAA, stereo performance, current combined
packaging and the complete PSVR2 shore-to-flight journey remain open.
