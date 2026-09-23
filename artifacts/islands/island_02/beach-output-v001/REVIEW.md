# AAA175: softer shallow-sand transition

ShallowBlend01 reduces the broad dark stripe immediately below the beach waterline in three matched native views. The sandy bank now grades more softly into the turquoise shallows. This is a preferred visual candidate, saved and freshly reopened, **not yet assigned to production or included in the playable package**. The deeper diagonal bank silhouette is still visible and is a separate unresolved art issue. Full NI-AAA is active.

## Cause and change

The explicit BaseOnly01 unlit material retains the dark shoreline band while removing directional lighting from the beach. NeutralLit01 uses constant0.5 base colour, the current normals/roughness and zero emissive; the dark stripe disappears. AmbientOnly01 shows the existing ambient contribution beginning below the waterline and fading in over30..180cm depth. Unlike AAA174's invalid console-viewmode attempt, these controls have verified shading-model/output changes and visibly different lighting behavior. They identify a base-colour/depth-transition contribution; they do not prove all geometry, lighting or normals are correct.

The original submerged mineral colour switches toward a0.38 irradiance factor just below the waterline. ShallowBlend01 changes only Custom3 and Custom18 in the copied beach parent. Within the existing beach region, that factor tapers smoothly from1.0 at zero depth to the original0.38 at180cm depth. The mask is a soft local ellipse centred at(0,232)m with75/55m axes. Outside it and below180cm the factor remains0.38. Existing Custom0/Custom14 blend weights are zero above water, so the changed branches do not alter the dry output. Depth tint450cm, absorption colour, normals, roughness, wet-sand parameters, textures and ambient expression remain unchanged. No water, cliff, geometry, collision, source or jetty change.

Graph signature: ba7b1487a139c3fb4264bd3776f3cfa9bfcde1f5b0dc6b3c8a099d0f69c2a6ec. Full graph equality checks allow only those two declared code edits. All effective scalar/vector/texture parameters, explicit texture bindings and base overrides match the current beach material. The four copied parent materials compile with zero errors; all eight new packages are explicitly saved. BaseOnly01/AmbientOnly01/NeutralLit01 are diagnostic controls and must never ship. AAA174's ShoreWash01 remains rejected.

## Visual and fresh-load checks

Eight output-control originals, six normal-water Original/ShallowBlend01 originals and nine fresh lateral camera samples were all opened at2038x788:23finals. Each has three warmups, giving92actual camera position/rotation/FOV checks. The fresh samples cover12m laterally in1.5m steps, with matching saved graph/parameters/textures checked before selection. The softer shallow strip remains visible across those samples; the deeper diagonal edge remains. Water and cliff-light animation phases are not locked. These sparse stationary samples do not establish continuous motion, stereo, played access or smooth frame pacing.

## Performance evidence

Compiled pixel instructions2671->2693 (+22); vertex instructions357 and texture samplers10 unchanged. Native D3D11SM5 editor ABBA profiling covers two cameras, eight240frame stages,1920rows with none removed. No screenshots were taken during profiles. Average candidate-minus-original median GPU time is-0.008775ms at beach level and-0.007375ms overhead: effectively unchanged in this run, not an improvement claim.

Overhead total-GPU p95 is13.5075/13.4594ms for candidate versus12.2705/12.3247ms for original. This higher tail remains unexplained. Corresponding basepass medians are1.6661/1.66965ms versus1.6589/1.66505ms, only about0.0059ms mean difference; basepass p95 is also nearly equal. Do not attribute the total tail to the changed shader solely from aggregates, and do not call this a clean pacing or90Hz pass. All pass distributions and the12slowest GPU rows per overhead profile are retained. Frame maxima reach25.4335ms. Camera/material are held by the native callback; editor CSV lacks pose columns, so there is no per-row camera proof.

## Preservation and recovery

Editors15328,6956,15032,15920 restored/reloaded canonical625world, released ownership and exited normally; no8000/9876listener remains. First BaseOnly creation stopped at an overly strict base-override comparison: Unreal updated inherited ShadingModel toUnlit with bOverride_ShadingModel=False. Read-only inspection showed only the new MI dirty and all parameters exact. Recovery checked that exact partial asset and allowed only the inherited field difference; it then saved successfully. The failed close attempt before recovery and client teardown warnings are retained. No C++ or Blueprint change; no Blender session, production map save or recook.

325raw native/editor files archived and every member rehashed; eightCSVfiles retained separately with SHA256 in performance.json. Preservation confirms69pins,19unrelated files,31external files,2selectors,30production packages, source9d67657d and all51current payload files unchanged. Three existing native folders (Massing_V4, LeafPolish_V1Trial, RockyShore_V1) were moved byte-identically to D-backed junctions to free working space; every file rehashed. No unrelated deletion.

## Next action

Retain this exact visual candidate. Resolve the observed overhead GPU-tail difference with one longer overhead-only original/candidate comparison, preserving all rows/pass timings; do not change the shader speculatively. If no material regression is established, integrate ShallowBlend01 only into terrain slots1and3 in a versioned delivery with rollback, saved/reopened/fresh world verification, current package and matched packaged beach/home views. Recheck packaged timing, including the existing H173 non-row0 hitch, before making performance claims. Do not ship diagnostic materials or repeat wet/cavity/contact-AO sweeps. User review, deeper-bank appearance, played arrival/taxi/berth/escape and stereo remain open.
