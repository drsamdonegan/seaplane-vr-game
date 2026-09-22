# AAA143: softer lagoon depth transition

The left dark boundary is the projected silhouette of the near seabed shoulder,
accentuated by a large difference in depth tint. Retained rays use the captured
2038x788 camera, horizontal FOV90 and exact terrain quaternion. Native projection
roundtrips agree within0.000126pixel; nearest native solid hits agree within8.703cm.
At x800, y440 and450 cross from7.559m to3.738m depth on the same seabed section.
The corresponding deep-colour weights were0.859 and0.344. Water-hidden and normal
captures at the identical camera both retain the edge. This is sufficient evidence
to stop blind broad geometry changes. Rays omit refraction, and native hit results
do not name the actor; the correspondence is explicitly limited to sampled points.

The reviewed trial changes SandDeepDepth from850 to450cm, retaining absorption160cm,
all colours, textures, parent shaders and the H141/H142 smoother geometry. At those
same depths the weights become1.0 and0.785, reducing the contrast at the silhouette.
The clean exact-camera comparison shows a much less conspicuous boundary while
retaining textured sand and turquoise shallows. The overhead and opposite waterline
views were opened alongside their H142 counterparts; the central lagoon remains
turquoise with a darker margin near the beach. Camera matches, water phases do not.
This is a preferred candidate for integration, not final user art acceptance.

Two material instances are explicitly saved, unassigned in production:
ShoreDepthBalance_V1Trial/MI_DepthBalance01Beach and MI_DepthBalance01Volume.
`depth-balance-manifest.json` records all before/after scalar/vector/texture values,
equal parents and base overrides. Only SandDeepDepth differs. No new parent graph,
shader instructions, C++ or Blueprint changes. Existing source materials are exact.
The first save stopped because the scalar setter returns no truthy success value;
inspection proved the Beach candidate had the correct450value and only that package
was dirty, while Volume did not yet exist. Recovery reused that inspected candidate,
checked complete parameter equality, saved it and created/saved Volume. Both were
then assigned transiently for motion capture. Fresh-editor reopen of these two
new instances remains pending. The older nine H142 trial assets were hash-checked
and loaded successfully in this fresh editor; source fidelity checks were not rerun.

41actual moving native frames are retained; frames000/020/040 were opened. The
reduced edge contrast holds across the sampled nearshore camera positions. This
is sampled-frame inspection, not continuous smoothness, frame-time, stereo or played
arrival/berth acceptance. Geometry/collision were not changed in this stage; H142
4644sweep evidence remains applicable to the same mesh but is not a played-route pass.

Known capture issues retained: an initial request omitted optional nullable arguments
and was rejected before capture; the corrected call passes explicit nulls. The first
depth450 image had editor overlays after a map reload. `depth450-clean.png` follows
explicit game-view restoration and is the valid exact-camera comparison. Client
session teardown reported202 after successful calls; outputs were complete and
native state verification/restoration succeeded. Initial connection failed during
the same editor's startup; no duplicate editor was launched.

All transient scene changes restored; editor25656 closed. Current production map,
23selected packages, prior nine trial assets,19unrelated and31external files and
both package selectors are checked by preservation.json. The current playable
delivery remains canopy-distance-1. This stage adds no source Blender revision.

Next: integrate the retained H141/H142 geometry/392stone shifts/matching water atlas
with these two depth450instances in a new delivery candidate. Preserve current
terrain distance-LOD benefits using a versioned mesh; LOD0/source/collision must stay
exact. Reopen saves, review near/far native and moving packaged views, measure affected
performance and berth clearance before changing production/launchers. Do not repeat
the same boundary diagnosis or washed-out absorption tests. Final visual acceptance,
normal played arrival and stereo performance remain unproven; NI-AAA stays active.
