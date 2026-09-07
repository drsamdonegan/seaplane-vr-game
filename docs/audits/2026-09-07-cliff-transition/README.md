# Cliff transition — rejected; original scene restored

The final EF3 native visual cycle (3/3) closes the scan-to-backing gaps but makes the
cliffs look worse. Broad dark underside strips and hard vertical patch sides remain
conspicuous in matched Unreal views. **No new cliff appearance is accepted.** The prior
LagoonReshape_V1 scan bindings are saved again and verified in a fresh editor.

## What was tried

Blender MCP read the current EF7 source and extended only open scan boundaries behind
the backing by 4 cm. Original vertices, triangles, scan UVs and corner normals remain
unchanged. Added faces total 23,980 (+2.7175%); no new degenerates, minimum height 3.25 m,
and no source triangle bounding boxes overlap the departure prism.

The first source candidate's clay close view looked connected, but a textured CPU view
exposed stretched atlas patches. The scan has thousands of packed UV chart seams;
extrapolating those charts onto new faces was rejected before native import.

The second source version gives only the additions a separate material role. Standalone
FBX readback verifies exact indices, exact V1 normal vectors, original/new face roles,
one UV channel, axes and positions within 0.000977 cm. Blender's float32 0.01 unit setting
serializes as 0.9999999776482582 in FBX; the initial integer-exact check and missing-numpy
attempt are retained. No geometry/normal tolerance was relaxed.

Unreal MCP inspected the current backing material and built-in projection functions,
then created a single-sided world-space material using its existing limestone textures,
tile size, tint, brightness, roughness and specular. The old scan material remains slot 0;
the new material uses three-axis projection on slot 1. It compiles and explicitly saves.
Native meshes have four LODs, two material sections at every LOD and complex surface
collision. Section counts match the original and added source faces. Full native corner
buffer equivalence is not claimed.

| Section | Native LOD triangle counts |
|---|---|
| 01 | 315,396 / 157,697 / 69,388 / 25,232 |
| 02 | 315,346 / 157,672 / 69,376 / 25,227 |
| 03 | 275,656 / 137,827 / 60,645 / 22,052 |

## Visual result

Five matching Game View cameras were held, warmed up, captured and restored through
serial Unreal MCP calls. The player views expose the new dark, flat faces; the aerial and
exterior views show no meaningful improvement. A closed mesh gap alone is not a quality
pass. The broad banding, coarse foliage, water contact, pier and aircraft still need work.

Before, with the prior saved cliff:

![Original cliff underside](native-1/before/bridge-close.png)

Rejected transition:

![Rejected dark transition strip](native-1/after/bridge-close.png)

![Rejected patch sides in the pier view](native-1/after/pier.png)

The generated positive-collision controls and departure/dock queries were **not run**:
visual rejection led directly to restoration. Neither candidate clearance nor flight,
moving LOD, headset appearance or stereo performance is accepted.

## Restoration and retained evidence

Both the initial editor 40704 and fresh editor 22324 match all 333 baseline actor
observations after restoring the three mesh bindings; zero dirty packages. Only those
bindings/effective materials were allowed during preview. Game View and camera were
restored. The four rejected native packages have no saved referencers outside their
candidate folder and remain unassigned for diagnosis.

There are 1,205 Content packages: 1,200 earlier packages byte-identical, four unassigned
candidate packages, and the map reserialized after restoration. Restored map SHA256:
`d4149cb770364d6d291dfbfb1181241fe66e822c96c2dba03bab0a011d6b254d`.
All 1,205 bytes remain unchanged after the fresh audit. Six unrelated tracked files are
preserved. No C++ changed; no unchanged broad gameplay suite was rerun.

The user confirmed headset testing was finished. The exact test renderer/bootstrap
35944/42860 closed at 22:04 Sydney; source Blender sessions 38584/41744 saved, reopened
and closed. Both root Unreal editors exited; the last exit was 22:46:23 on 7 September.
The controls package/checkouts were not modified.

`evidence.zip` and `index.json` retain source/MCP replies, original executed helpers,
failed attempts, material inspection, native asset facts, captures, full world observations,
process identities/exits and package hashes. The two source bundles are in
`artifacts/environment/cliff-transition-v1` and `cliff-transition-v2`; both are rejected
visual candidates. The profile and tool refuse another mutation/preview while PARKED.

Next: native material parity for the repaired pine source, then a recorded subsequent
environment pass with a small reviewed foliage pilot. EF3/EF4/EF10 caps remain closed;
this is not authorization to rename a fourth trial. The complete AAA/PSVR2 goal is active.
