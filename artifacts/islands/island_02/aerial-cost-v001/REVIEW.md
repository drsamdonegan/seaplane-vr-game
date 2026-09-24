# Aerial cost diagnosis — AAA134

Production is unchanged. This stage identifies where to optimize the delivered
island, using a fixed overhead view and temporary component visibility changes.
The complete scene was restored between comparisons and at the end. Before and
restored native screenshots were opened; the accepted appearance is retained.

The live world matches AAA132: 625 actors, map6e835473 and current material assets.
Inspected groups are 21 canopy components (1337 instances), 33 ground components
(7775 instances), one shared sea component and one continuous terrain component.
The sea ablation therefore hides the shared sea, not just a destination-only object.

Nine 600-frame phases were planned, each with an 8-second warmup and baseline
bracketing. The first run reached its 300-second watchdog in the final baseline.
Restoration succeeded. Its first seven complete phases support the canopy, ground
and sea comparisons. The unbracketed terrain phase and partial final baseline are
excluded from conclusions. The failed receipt and all CSVs remain available.
A separate three-phase baseline/terrain/baseline run completed in 48.2 seconds,
with all 600 frames per phase and exact restoration. No failed gate was relabelled.

| Hidden group | Bracketing baseline GPU ms | Hidden GPU ms | Difference ms | Baseline drift |
|---|---:|---:|---:|---:|
| Canopy | 13.283 | 9.513 | 3.770 | 0.61% |
| Ground detail | 13.259 | 13.065 | 0.194 | 0.97% |
| Sea | 13.214 | 12.581 | 0.633 | 0.29% |
| Continuous terrain | 13.286 | 8.903 | 4.384 | 0.48% |

These are diagnostic marginal costs, not additive costs, attainable optimization
gains or a proposal to remove scenery. Hiding a group also changes occlusion and
shadow work. Ground's small difference is close to baseline drift. Camera position
and rotation were checked at each phase start/end. No screenshots were taken while
timing. This is mono editor evidence, not packaged stereo, 90Hz or played acceptance.

Terrain contributes 2.808ms of the measured base-pass difference and 1.262ms of
shadow-depth difference. Fresh native inspection finds one terrain LOD with
3,028,866 triangles. Its current rock/beach/volume materials are unchanged.
Large canopy meshes have 258427/9891/8116/8116 triangles; screen sizes1/.3/0/0
hold the middle model. Small canopy meshes have 31907/22874/3513/1587 triangles
at screen sizes1/.2/.065/.02. Component scales, culling and all 22 material graphs
are retained in canopy-lods.json. No LOD or shadow setting was changed.

Next test render-only distant terrain LODs in a new copy while retaining original
LOD0, source and collision. Measure both cost and silhouette error, including the
arch, shoreline, material boundaries and moving transitions. The current water
atlas and caustics must remain coherent. See next-optimization.json for scope and
required evidence. Canopy is the next priority if this does not produce a useful,
visually acceptable improvement; removing trees or their shadows is not acceptance.

Both launchers retain new-island-shallow-colour-1. No asset save, package rebuild or
new performance claim is warranted for this diagnostic-only stage. The overall
NI-AAA goal remains active; played arrival/berthing, stereo and user review are open.
