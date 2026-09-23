# AAA169: specialize the submerged arch shader

The material now avoids evaluating dry-beach and above-water branches on the submerged arch patch. The smooth transition introduced in H168 remains visible in the reviewed images. The candidate reduces base-pass median time by .3102 and .3185ms in the paired native comparison; total GPU savings are .2064 and .2897ms. This is a measured improvement, not 90Hz acceptance.

## Change and domain

H168's complete mesh, three LODs, UVs, collision and source remain byte-identical. Only component material slots5/6 are overridden during preview. The new parent M_ArchShader01 and two instances are saved unassigned under ArchShader_V1Trial. Graph signature71e2f717; all old Custom code and recorded node properties remain unchanged. Ten inactive branches are bypassed by18 edge changes, adding five constants and one Normalize expression. This lets the compiler discard their unused inputs.

The source graph's above-water ripple branch has Rise10..65cm, whereas every render vertex in the two specialized sections is below -21.816cm across all three LODs. Dry tint, beach AO and dry gravel effects therefore have exact zero influence. The northern beach mask is zero throughout the measured domain (largest localY141.915m, versus its177m lower reach). The wet-edge expression is fully saturated: its conservative minimum ratio is1.0587. The original world transform is verified and WPO is absent. Bounds encompass every triangle by convexity. The compiler may still change arithmetic/derivative behaviour, so this reasoning is supplemented by native visual and timing evidence.

The graph rewrites preserve active wet rock, sediment, fine normals and the continuous UV1.y selector. The ordinary above-water cliff materials, including the user-requested moving caustics, are untouched. The specialized material must not be reused on other geometry, raised vertices or a changed world transform without recomputing the domain proof. Further soffit pruning was rejected: native wet normals include Z near -1, so that branch is active.

## Visual evidence

All six native2038x788 finals were opened: H168 Previous versus specialized Blend at frame20,inside,down. All24 actual warmup/final camera poses, rotations and FOV passed. The smooth submerged seam, rock texture and visible caustics persist. The pre-existing rectangular water reflection and occasional near-water facets remain; this pass does not claim to fix them. Water/caustic phase is not locked, and the images are not pixel-identical. Full-frame mean absolute byte differences were3.9774,5.4716,1.7385 respectively; do not interpret these as a phase-isolated material error.

The bounded motion run completed and restored camera/world/settings. Forty native captures and405 callback poses follow the40m route. Captures cover fraction0 to.9966817; maximum gap.476011s. The eight-sample contact sheet and full-resolution frame20 were opened. The continuous material remains smooth in the reviewed samples; this is sampled editor motion, not played taxi, continuous video, or stereo. H168's64 affected-foot rays and648 static arch sweeps remain applicable because this pass does not alter mesh, placement or collision; they were not redundantly rerun.

## Cost

Same geometry/world/camera, H168 versus H169 slots5/6, ABAB600frames each. Base-pass medians2.0009/1.6907/2.0163/1.6978ms. GPU medians34.4139/34.2075/34.57575/34.28605ms. All2400 rows retained, including start rows and outliers. Shadow depth remains26.7..26.9ms in this editor view. The candidate is consistently cheaper, but total GPU time is still above the90Hz budget; packaged and stereo performance must be judged separately. Do not subtract independent runs to claim an exact H169-versus-production increment.

## Persistence and handoff

Initial editor24528 inspected before mutation, explicitly saved all3new assets, restored/reloaded the canonical625-actor world and closed normally. Fresh editor16708 verified parent graph, loaded both instances and checked all scalar/vector/texture parameters plus candidate and H168 package hashes. It then closed normally. No native owner/listener remains. All prior production/study packages, original/source candidate bundles, current package payload, selectors and unrelated work are protected by the final preservation audit.

The initial inspection attempted unavailable MaterialEditingLibrary.get_material_stats and failed before any mutation. That optional statistic was marked unavailable; measured native CSV timings are the authority. Both completed CLOSE operations produced benign client termination messages after successful native receipts and normal process exit. No C++ or Blueprint changed.

## Next: deliver the tested combination

Use H168 source9d67657d / FBXf0270d68 / mesh997982fc (three already-verified LODs) with H169 graph71e2f717 on slots5/6. Keep the five accepted production component overrides0..4. Make a versioned delivery and rollback using the established water-facet-delivery-v001 lifecycle: inspect current world; save only the terrain mesh and two material overrides; prove the full-world difference; reopen; cook/package; verify dependency closure, startup and native runtime views. Bind the authoritative source manifest to H168's saved Blender bundle. The source geometry already contains the correct UVs; no new remesh/export/LOD build is required.

Keep water-facet-1 selected until its replacement passes delivery checks. Then address the rectangular reflection and beach defects with fresh runtime evidence. User final visual review, actual arrival/taxi/berth/escape, broader performance and stereo remain open. The full NI-AAA goal stays active.
