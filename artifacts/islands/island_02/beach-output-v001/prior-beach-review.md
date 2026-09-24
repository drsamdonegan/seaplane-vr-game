# AAA174: beach-bank controls; no production change

The narrowed ShoreWash01 wet-sand treatment does not convincingly remove the broad dark shoreline strip or the deeper bank boundary. It remains saved, unassigned and rejected for delivery. Current H173 CoherentVolume01 water, cliff caustics, source, terrain, jetty and both playable selectors remain intact.

## Native observations

All 25 final native2038x788 originals were opened across four serial editor sessions. Every final and its three warmups has verified camera position (<.02cm), rotation (<.001deg) and FOV90:100captured poses. These are stationary diagnostics with unlocked water/caustic phase, not continuous motion or a performance/playtest claim.

- Original versus WaterHidden at three beach views retains the broad shoreline dark strip. Hiding the sea does not neutralize the terrain's own depth colour, caustics or lighting.
- Original/NoWet/ShoreWash01 at three matched views does not convincingly resolve it. NoWet removes the wet brightness/roughness response through a transient MID. ShoreWash01 changes only CoastWetTop55->26cm, Fade65->56cm, Brightness.68->.82 and Roughness.36->.50. No parent shader change or new shader program. This study is not approved for integration.
- Original/NoCavity/NoContactAO at two views likewise retains the strip. The latter two are transient diagnostic MIDs; each changed scalar is read back before capture. NoCavity sets SandCavityAmount0; NoContactAO sets BeachContactAO0. Neither is an art candidate.
- The final WaterHidden/UnlitHidden attempt is NOT a valid lit/unlit isolation. Both supposed unlit images visibly retain directional sun/shadow shading. The console command did not establish unlit rendering in CaptureViewport; the exact reason is unproven. Do not infer a material-versus-lighting cause from this pair or repeat this unverified command method.

All four editors (21988,1588,11236,23804) restored/reloaded the complete canonical625actor world and verified original map/BuiltData/30package hashes before close. Final helper explicitly requests lit mode on restore. Actual owner absence and normal exit logs verified; no8000/9876listener remains. Client session-termination warnings followed successful native close and exit. The first fourth-session connection attempt occurred before server readiness and failed without any operation; retry used the same owner successfully. No Blender session, C++ change, Blueprint edit, production save or recook occurred.

## Shader and source inspection

Current beach parent graph34d10774 is identical to the prior contact candidate. Current full scalar/vector/texture values and explicit texture bindings are retained in beach-inspection-1588.json and subsequent inspections. Sand slots1and3 share MI_DepthBalance01Beach. The cavity chain uses VertexColor output A, not RGB. The read-only current export survey finds alpha1 throughout all selected sand vertices (local abs(x)<40m, y198..243m, z-10..3m), consistent with no cavity effect in those sampled areas. This is not a new native import/geometry proof.

The source-array crop/profile survey covers63603vertices/124917faces. It removes upper cliff geometry above6m; topmost retained hits behind cliffs can be underside hits. Do not use those peripheral profiles as true beach surface proof. No source geometry changed. H143's deeper near-bed silhouette/depth-tint finding still applies; preserve its450cm depth balance and do not restart broad fairing or washed-out absorption sweeps.

Graph tracing leaves additional contributors unresolved: Custom18/Custom3 submerged irradiance and their depth/region blends; Custom28 ambient contribution fades in over30..180cm depth; scene lighting and slope normals. Wet darkening, vertex alpha cavity and contact AO individually do not explain the persistent band in these controls. This is narrowing evidence, not proof that all geometry or all lighting is correct.

## Delivery and next action

312 raw editor/native evidence files are archived and every archive member rehashed. Preservation checks cover69pins,19unrelated files,31external files,2selectors,30selected packages, the current Blender source and all51payload files. H173 production-world.json.gz / production-manifest.json remain authoritative. The current package remains new-island-coherent-volume-1. No new visual improvement is claimed this turn.

Next: inspect exact beach base-colour/emissive/surface-normal contributions using a bounded, explicitly verified material-output diagnostic, since CaptureViewport did not honor the unlit command. Use the current graph and two retained bank views. Qualify the diagnostic's actual output before drawing a lighting-versus-material conclusion. If a localized submerged irradiance transition is responsible, correct that single transition and compare normal water-on views; preserve H143 depth tint and H173 water. Do not promote ShoreWash01 or diagnostic controls, do not repeat wet/cavity/AO scalar sweeps, and do not globally change lighting or terrain without cause evidence.

Current down-view non-row0 runtime hitch remains unresolved. User visual acceptance, played arrival/taxi/berth/escape and stereo/performance remain open. NI-AAA is ACTIVE.
