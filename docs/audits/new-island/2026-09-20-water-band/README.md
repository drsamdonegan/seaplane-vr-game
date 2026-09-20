# AAA57 — exterior reflection prototype

**Progress, not delivery.** The saved, unassigned `Exterior04Live` prototype replaces the
pale sky-only strip in front of the entrance with reflections of the actual exterior
cliffs. The current production map and both launchers still use the verified AAA55 build.
NI-AAA remains active. Parent: `5ca179552984cebcafc90b1bf2423086cf00a52a`.

## Evidence-led diagnosis

The previous AAA56 moving review supplied NI-V56-WATER-01. Fresh inspection confirmed
the current 593-actor world. Compact reference photo 5 was reinspected.

Same-camera, water-time42 controls compared original, foam off, bathymetric normal depth,
refraction off and engine specular off. Only the last removes the pale strip, but it also
removes realistic reflection. It is a diagnostic, not a finish. Only one sea surface is
rendered. The old raw-depth hypothesis is not supported for this particular band.

An offline 1024-face cube captures the existing coast at island-local [0,-35,1]m. Sea is
hidden only from that temporary capture; no runtime capture, global renderer switch or
shared reflection rebuild. Its actor is removed. Original interior Reflection10 is intact.

| Revision | Outcome |
| --- | --- |
| Exterior01 | Restores frontal reflections, but assumed25m projection leaves a join. |
| Exterior02 | 35 actual complex-collision coast traces inform a curved projection. Front and oblique improve, but away-facing aerial water receives inappropriate captured sky. |
| Exterior03 | Direction/height filtering preserves away-facing sea. Moving entry reveals a sharp cutoff at the reflection proxy boundary. Not ready to ship. |
| Exterior04Live | Continuous handling of the near intersection removes that cutoff in the inspected approach samples; original animated wave links preserved. Saved for further validation. |

There are five diagnostic comparators, four exterior revisions and an additional live-time
copy of03. No counter reset. All versions, compile results, recipes and failures are retained.

The first reloaded Frozen oblique screenshot had missing water during first-use shader
readiness and is invalid for comparison. `aaa57-frozen-outer-repeat-1` replaces it. Do not
claim the missing surface as a candidate improvement. Interior matched02 views agree.

## Moving review and preservation

Four actual editor-camera sequences retain 259 frames:03 approach59,04 approach60,
04 exit70, original exit70. Fifteen representative motion frames were inspected, plus17
stills. This is sampled monoscopic camera evidence, not full-rate flicker, aircraft play,
collision, stereo or performance acceptance. All callbacks restored camera/settings/world.

The exit comparison also records **NI-V57-EXIT-01**, the pre-existing rectangular sky
reflection patch seen through the arch (original exit004 and04 exit004). This remains a
separate defect in the interior/exterior reflection transition; don't confuse the new
frontal improvement with a complete water finish. Side/rear coastal coverage also remains.

Native graph scope checks preserve all115 original nodes' enumerated fields, original
texture pointers, instance values and outputs other than specular/emissive. Five added
nodes include an unused authoring constant. `live04-scope.json` explains coverage limits.
No source geometry, collisions, physics, C++ or Blueprints changed. Accepted cliffs and
the half-length jetty are preserved. This is not an exhaustive hidden-property audit.

Production map remains `5be8b5fdfacf5684fd1e4b2f0036ac99f7408f81403c5a47bb60d21ddcf302fd`;
BuiltData remains `148e438ff455bf0e38e27abe7cba44cdf4364ba0e2d22675b210fd6b03b11589`.
Owners24824 and23968 closed after restoring the original map. No active editor or capture.
`prototype-manifest.json` records all saved trial package hashes. `protected-after.json`
verifies268 protected,31 external files and both launcher selectors unchanged.

## Storage recovery

C ran out of space saving the exterior cube. The same captured texture was saved after
moving the trial directory to D-backed storage. A partial unassigned material from a
dependent call was inspected and removed through MCP. A locked historical render target
interrupted WaterBake directory relocation; after editor close it was completed, with all
four files verified against HEAD LFS. Three older island trial directories were also moved
after both editors closed to release roughly470MB. Logical paths and every byte are retained.
The receipts identify exact directories/hashes; this involved no unrelated data deletion.

## Next action

Fresh-open and verify `Exterior04Live`, then home-water comparison and bounded ABAB GPU/
draw/memory measurements in arch/oblique views. Reinspect the04 aerial/oblique view with
live animation and the exit transition. If it remains an improvement within budget, save
only the sea material binding with a rollback, reopen, package, verify dependencies/startup
and review the packaged arrival before selecting a new build. Do not claim delivery yet.
Keep NI-V57-EXIT-01, canopy distribution/edge breakup and connected seabed detail in queue.

![Original frozen entrance](aaa57-frozen-arch-1-arch.png)
![Exterior03 frozen entrance;04 preserves this appearance](aaa57-pairs03-exterior03-arch-arch.png)
![Exterior04 moving entrance](aaa57-exterior04-motion-1-native-029.png)
