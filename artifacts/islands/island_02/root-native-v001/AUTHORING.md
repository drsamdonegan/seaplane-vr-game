# RootContact01 native integration

Retained working map: `/Game/SeaplaneVR/Islands/Island02/RootContact_V1Trial/L_Island02RootContact01`.
The final study-manifest.json pins seven packages (six bark materials and map).
Source remains the exact saved root-contact-v001 Blender source. This is progress on NI-AAA.
Do not resume the old 233 highest-ray placement search or replace the approved trees again.

231 of 822 plants receive the saved smooth source deformation. Two floats per instance
store width delta and local depth in cm; identity values are zero. Native mesh and every
instance pose remain exact. Original cliffs, beach/water materials, jetty and aircraft remain
exact. All plants retain the existing NoCollision policy. Shader deformation is visual.

`root-offset.hlsl` matches smooth-fit.py in centimetres. `root-normal.hlsl` corrects the
normal map with the inverse transpose of the deformation Jacobian and actual nonuniform
instance basis. Positions at or above local 65 cm are unchanged. The native readback covers
21 meshes, all four LODs and every section. Only bark has vertices below the cutoff, so
leaves/branches use their original materials. No additional texture samples or meshes.

The original all-material/600 cm bounds trial is rejected. Excessive WPO bounds changed
HISM LOD selection and removed visible canopy. The final bounds are calculated from actual
native vertices, weights and all instance scales, with 2 cm margin (maximum displacement
norm bound 182.234 cm). HISM LOD distance scale compensates for bound expansion using the
engine's transformed sphere radius, including the box-extent minimum. Instance cull distances
remain original. `geometry-readback.json` and `lod-retained.json` record this.

The deformation is static. `world_position_offset_writes_velocity` is false only on these
21 HISM components. Engine documentation explicitly permits this for static WPO. All original
plant materials had no WPO. If animated wind is later added, revisit this setting. Editor
property DEFAULT notification reconstructs Blueprint components: an attempted edit failed
the full-world comparison and was discarded by reopening the exact saved map. The retained
edit uses PropertyAccessChangeNotifyMode.NEVER and SetLODDistanceScale to refresh rendering.
No Blueprint logic or C++ changed. The final save/reopen verifies custom data, LOD scales,
velocity setting and full world. Never accept a changed component inventory as harmless.

Serial authoring used ROOT_CONTACT1 OPEN/INSPECT, versioned PREPARE/APPLY, SCAN_GEOMETRY,
OPTIMIZE_BINDINGS, MEASURED_BOUNDS, STATIC_VELOCITY and SAVE/RESAVE. The scripts and raw
receipts include rejected diagnostics. They intentionally refuse overwrites; reproduce in
a new destination with the final measured data, or open the existing saved map for further
art. Do not replay intermediate diagnostics on the retained map.

Final performance evidence is aaa05-rootcontact1-perf-2-performance.json. Fixed-camera
editor median GPU time: 13.992 ms baseline, 14.107 ms root revision (+0.115 ms); 678/673
measured frames. The first trial added 1.685 ms, primarily the unnecessary velocity pass;
that trial is superseded. Second-run detailed GPU pass counters were zero/unavailable;
global GPUTime and draw counters were populated. This is a short desktop editor comparison,
not packaged, headset, stereo, statistical equivalence or 90 Hz acceptance.

Two clear native root closeups, canopy and beach views were reviewed. Root0's source-matched
native camera is foliage-obstructed and is not contact evidence. Saved moving canopy review
has 40 actual frames (~3 fps), exported losslessly; frames20/39 inspected. It predates only
the static-velocity optimization; final same-camera stills and save/reopen follow that change.
No major canopy removal remains. Some contact transitions still need natural ground dressing.

Continue ground-cover transitions and pale beach/jetty/camp detail from this map. Keep NI-D09's
accepted cliff geometry/material and the water/beach corrections. Do not restart completed
root/canopy replacement work. Integrated performance, moving arrival and a current playable
package remain later delivery work. Public launchers still use lagoon-ripples1-1.
