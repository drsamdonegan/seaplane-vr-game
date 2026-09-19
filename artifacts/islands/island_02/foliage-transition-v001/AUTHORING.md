# AAA-38 — foliage transition and leaf geometry pilot

Parent fc35bf3593b1f7c20b504c1363c658becbc3bf85 / AAA-37 Sediment03.
Diagnostic PROGRESS; **no production art change retained**. NI-AAA remains ACTIVE.
Current map, launchers, trees, beach, water and accepted cliffs/jetty are unchanged.
Do not repeat these unchanged LOD and leaf-collapse trials or promote their unassigned assets.

## Findings and decisions

Auto and forced-LOD0 close views look similar; coarse forced-LOD1 changes coverage and
looks clumpy close up. This does not establish that ordinary motion has a visible LOD
pop. The baseline motion contains 41 frames; only frames 3,20,39 were visually inspected.
Fine leaf/branch noise exists in LOD0 as well as normal automatic selection.
Current mature models have 258427/9891/8116/8116 triangles.

One A01 source was inspected through official Blender MCP. All 35885 disconnected leaf
components were retained. Boundary edges collapsed onto existing vertices of the same
leaf; all wood was exact. A 20mm source-only trial reduced triangle count by 18.4%.
The first 40mm trial reduced count to122976 but the independent audit found one final
geometry flip and784 texture-triangle flips. It is REJECTED even though native stills
look broadly similar. The original per-step orientation test was insufficient.

The corrected algorithm checks every candidate against ORIGINAL geometry and UV
orientation. Source02 has122823 triangles,0 geometry/UV flips, all leaf components, exact
wood, original full near model and three original distant models. All source files were
saved/reopened/exported. Native validation matches every oriented triangle, UV and normal;
original material slots, build settings, collision flags and bounds are preserved.

Three transition policies and one direct control remain saved but UNASSIGNED:

| Native asset folder | Policy | Decision |
| --- | --- | --- |
| FoliageTransition_V1Trial | First five-level40mm model | Reject: geometry/UV flips |
| FoliageTransition_V2Trial | Guarded five-level model, screens1/.6/.3/.1/.025 | Reject rollout: no demonstrated visual improvement or cost benefit |
| FoliageTransition_V3Trial | Four levels, screens1/.6/.3/.1 | Reject rollout: no demonstrated benefit; extra draw submissions persist |
| FoliageDirect_V1Trial | Guarded leaf geometry directly atLOD0, original distant levels/screens | Reject appearance: visibly sharper/simplified leaf edges close up |

Source03 proves original distant LOD2 and3 are identical in every exported array. It
removes the redundant last slot without changing retained geometry. That alone does
not solve the additional intermediate-model submissions. The direct control reuses
exact verified source03 exports through a separate explicit LOD mapping; it is not a
newly authored source blend. Its original bounds are restored with a small extension.

## Native evidence and limits

Official serial ART_ROCK_PATCH_FOLIAGE_TRANSITION1_* calls. Only the36-instance A01
mesh binding changed in previews. Whole593-actor observations remained exact apart from
that declared binding. Renderer ForceLOD controls and the component-only forced-mid
control were temporary and restored. No global quality downgrade was saved.

Four ABAB runs have600 measured frames per phase and restore the camera, original
preview, console settings and foreground-throttle setting. Paired GPU median changes:

| Run | Candidate minus original, ms | Draw-call change |
| --- | --- | --- |
| First five-level, pilot_mid | +.14585 / +.12440 | +9 |
| Guarded five-level, pilot_wide | +.16660 / +.11970 | +9 |
| Four-level, pilot_mid | +.04600 / +.09580 | +9 |
| Direct near geometry, pilot_close | -.19780 / -.25235 | 0 |

These are mono editor comparisons for one tree group, not package, played or headset
results. Different views/editor runs cannot establish absolute performance improvement.
RHI/PrimitivesDrawn stayed constant even in the direct control that visibly changes
geometry; do NOT use that counter to claim a model was absent or no work changed.
Actual foliage-frame logs show intermediate LOD submissions. Earlier commentary that
the first timing did not use that model is superseded by this stronger evidence.
No automatic-transition visual improvement is established by these stills. The original
near-model detail is retained despite the direct control's small measured saving.

Known failures are preserved: the first read-only component report needed NumPy-scalar
JSON conversion; the source verifier needed an explicit2D determinant with current NumPy;
the first source02 native import stopped before mutation on an old blend filename; its
corrected invocation succeeded. A Blender launch guard caught an editor still exiting
before creating a new owner. No overlapping GPU owners were started.

Native import receipts retain raw geometry. Source01/02/03 and direct control verification
receipts are versioned separately. Fresh asset serialization and original-world checks
are in fresh-verification.json and the audit preservation/evidence manifests. Four saved
trial meshes remain unassigned; the actual production map is still b13c0371... .
No new package is warranted for unretained previews. Both launchers continue to select
the verified new-island-sediment-mosaic-1 archive. NI-AAA is not complete.

## Next action

Move from leaf reduction to a bounded native tree-motion prototype. The current source
and materials have no wind. Inspect all current bark/branch/leaf material bindings and
per-instance root/height data first. Test subtle coherent branch-and-leaf sway on one
destination tree group, anchored at the root; avoid leaves moving separately from twigs.
Use copied destination-only materials, explicit displacement bounds, matched static and
moving views, and controlled GPU measurements. Do not alter home trees, accepted cliffs,
Sediment03, WeatheredStones, jetty, route envelopes or original water. Roll out only after
native visual and cost evidence; no wind or new motion model has been authored yet.
Shore join, arch reflection and integrated user/played review remain open.
