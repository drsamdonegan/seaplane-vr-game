# Pine appearance under island lighting

The repaired pine removes the earlier tree's broad flat branch triangles in native island
views. A new saved opacity material also retains more foliage at distance. These are partial
improvements on one transient review tree. The production forest and all 333 saved actor
observations remain unchanged; the AAA visual gate is still open.

The user finished easy-start-1 testing and authorized Unreal previews. Root used serial
Unreal MCP in NoHMD editor40288, then fresh editor35788. Both exited normally; the final
exit was 01:39:25 Sydney on 8 September 2026. No permission question is pending.

## Native comparison

Repaired pine with the second opacity candidate, automatic LODs, 20m camera:

![Repaired pine in island lighting at 20 metres](pine-improved-20m.png)

Existing production forest asset at the same position, scale and camera:

![Existing forest asset at the same 20 metre camera](forest-original-20m.png)

Both use scale1.4 and upright yaw30 degrees at the same surveyed shore point. Their source
heights differ: approximately7.06m for the pine and8.49m for the existing tree after scaling.
The comparison holds the physical transform, not crown height. The pine has finer branch
silhouettes; the existing asset has conspicuous polygon canopy lobes. The pine remains dark
and relatively sparse. One tree does not establish a convincing forest composition.

Repaired branches with the second opacity candidate:

![Repaired branch detail](pine-improved-branch.png)

Earlier rejected pine, at the same native branch camera:

![Rejected broad branch triangles](pine-rejected-branch.png)

The 6m branch images intentionally crop the crown. Some 12m views also clip its top and are
detail/LOD diagnostics; complete-crown conclusions use the 20m views. All images are native
2038x788 Unreal captures with FOV90, Game View and a held-camera warm-up. No generated,
retouched or upscaled images are used as evidence.

## Distance diagnosis and saved candidate

The source material loses foliage at distance even with mesh LOD0 forced. A duplicate
material forcing only the opacity texture to mip0 restores some visibility. This identifies
texture mip filtering as a contributor; it does not establish the sole cause of distant loss.

Two coverage-preservation candidates were reviewed within a maximum of three visual cycles:

| Candidate | Native settings and outcome |
|---|---|
| Cycle1 | Scale mip coverage on opacity R at threshold0.33. Distant visibility becomes worse; rejected. Its saved package bytes and images remain archived. |
| Cycle2 | Scale mip coverage on R at threshold0.75; material clip stays0.33 and normal mip selection remains active. Distant foliage is more visible; saved as an unassigned partial improvement. |

The material's native `use_alpha_to_coverage` flag is false, so MSAA alpha-to-coverage
remapping was ruled out as this loss mechanism. The0.75 texture threshold is an artistic mip
adjustment, not exact Blender opacity parity. The original opacity texture/material are unchanged.

At the fixed80m camera, compared with a native hidden-tree background, the number of crown
ROI pixels whose maximum RGB difference exceeds10 is1,938 for the source,2,837 for the mip0
diagnostic,1,216 for cycle1 and3,249 for cycle2. The fixed cliff control region has zero pixels
over10. [Bound image and camera evidence](coverage-comparison-bound.json) retains the exact
metrics, image hashes and equal camera metadata. This measures contrast contribution,
not literal geometric coverage, visual acceptance or GPU performance.

Source opacity at80m, forced mesh LOD0:

![Source opacity at 80 metres](pine-opacity-before-80m.png)

Second candidate at the same camera and forced mesh LOD0:

![Improved opacity at 80 metres](pine-opacity-after-80m.png)

All four forced mesh LODs were inspected, plus automatic static views at20/40/80m. Lower
LODs, especially LOD3, lose considerable crown coverage; the lowest LOD is unsuitable for
close views. Actual automatically selected LOD indices, moving transitions, stereo aliasing
and GPU cost were not measured. Broad rollout is not accepted.

## Saved state and verification

Three new packages in `/Game/SeaplaneVR/Environment/PineDistance_V1`:

- `T_PineAlphaCoverage`:4096 grayscale opacity copy, coverage thresholds[0.75,0,0,0].
- `M_PineLeavesCoverage`:source foliage material with only the opacity texture replaced.
- `M_PineAlphaMip0_Control`:diagnostic material; never a shipping candidate.

The two materials compile with empty error lists and all three assets were explicitly saved.
Initial and fresh native audits reproduce material flags, opacity pins, mip modes, thresholds,
texture size/import source/compression and saved referencers. Both materials have no saved
referencers; the texture is referenced only by the candidate material. The preview actor was
removed, selection/Game View restored, and the scene is clean.

[Preservation receipt](preservation.json):1,214 packages total, all1,211 pre-preview package
bytes unchanged, exactly three new packages and six unrelated tracked files preserved.
The map remains `d4149cb770364d6d291dfbfb1181241fe66e822c96c2dba03bab0a011d6b254d`.
New saved facts persist after restart; final package hashes are recorded. Runtime C++,
physics, water, XR, input, flight and the separate controls checkout/package were not changed.
The unchanged four-LOD geometry/readback proof remains in the
[previous native checkpoint](../2026-09-08-pine-material-native/README.md).

## Excluded evidence and corrections

- The first preview used positional `Rotator` arguments and leaned the tree30 degrees.
  It is excluded. Keyword pitch/yaw/roll and independent native up/forward-vector checks
  verify the corrected upright pose.
- The first alignment lookup failed before mutation: EditorActorSubsystem omits transient
  actors. The full-world inventory finds the owned RF_Transient actor; the corrected call passes.
- The first40/80m diagonal cameras were below terrain and are excluded. Native ground and
  line-of-sight queries verify the replacement west-facing20/40/80m camera path is clear.
- The first enum inspection used an unavailable name. Native reflection provided
  `TMVM_MIP_LEVEL`; the corrected read-only inspection passes. No material was changed by
  that failure.
- Cycle1 worsened distance visibility and is explicitly rejected, not omitted from the review.

Raw receipts, complete world observations, excluded captures, pre-fix helper versions,
cycle1 native bytes, process records and executed scripts are in `evidence.zip` with
SHA256-indexed payloads. [Visual review](visual-review.json) records the bounded conclusion.

## Next work

Use the repaired mesh and cycle2 material in a separately recorded, limited forest trial
with a maximum of three visual change cycles. Select a representative near/mid-distance
group from the current scene, preserve its roots/route clearance, and compare identical
shore/pier/aerial views. Retain a scene change only if it improves natural silhouette and
coverage without new artifacts. Restore original bindings if it fails. Inspect moving LODs
and stereo cost before broad forest replacement; do not repeat completed source/import checks.

EF3, EF4 and EF10 remain parked3/3. This completed opacity review used2/3 and does not reset
those caps. Cliff joins, water/shore contact, grass distance quality, pier and aircraft remain
unfinished. Current combined packaging and actual PSVR2/Sense journey/native90 acceptance
are still required for the overall goal.
