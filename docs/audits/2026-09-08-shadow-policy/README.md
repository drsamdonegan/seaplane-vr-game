# Island shadow policy — 8 September 2026

The project now saves `r.Shadow.LODDistanceFactor.CascadeScale=1`. At the held boarding view,
three paired comparisons reduce whole-scene GPU time by **2.985 / 2.964 / 2.947 ms**,
approximately 23%. Baseline medians are 12.994–13.008 ms; candidate medians are
10.009–10.062 ms. This is a desktop editor result on the RTX 3070, D3D11/SM5, screen
percentage 100. It does not establish headset timing, whole-route performance or an FPS uplift.

The setting increases shadow LOD distance factors in successive cascades while retaining the
nearest factor and the existing 1,200 m stationary-light range. Six matched native views
preserve readable aircraft self-shadow, pier contact, nearby foliage and distant cliff/forest
depth. It does not replace the coarse forest or repair the cliff joins. This is saved partial
progress, visual cycle 1/3; the AAA gate remains open.

![Fresh boarding view](boarding-close.png)
![Fresh aerial view](aerial.png)

Serial Unreal MCP controls attribute 4.478–4.526 ms of whole-scene GPU cost to shadows from
the 18,303 original forest instances, and 0.949–1.069 ms to shadows from the 64 corrected
pines. These are separate removal controls; their differences must not be added or scaled
per tree. Main-pass geometry, materials, shadow-casting flags and light range are unchanged
in the saved policy. Actual selected per-instance shadow LOD was not directly measured.

The successful controls contain six native 480-frame captures each, with five frames removed
at either end for reported statistics. The first wall-clock run had two truncated capture
windows after callback stalls; it is excluded from three-pair acceptance. A second run failed
when the observer encountered the live CSV writer's Windows file lock. Both restored native
state. The final observer waits for that same capture's completed footer and treats the lock
as pending. All failures, raw CSVs and executed helper variants are retained.

Fresh editor 40716 loads the saved setting automatically and passes the complete native
comparison. Two fresh views retain the reviewed appearance. All 335 actor observations,
1,251 Content package bytes and six unrelated edits are preserved. Cross-process observation
comparison ignores only the sun's Color struct memory address; its RGBA values are exact.
No map or asset changes;
only one project configuration line is saved. Both owned editors close normally, the last
at 08:50:10 Sydney. Camera, Game View, temporary flags and timing controls are restored.

Evidence: [decisions](DECISIONS.md), [paired timings](performance.json),
[preservation](preservation.json), [archive index](index.json), [raw evidence](evidence.zip).
Installed UE 5.8.2 source locations, hashes and line anchors are included in the archive.
No C++, Blueprint, physics, XR, input or cockpit changes required a runtime rebuild here.

Next: create a coherent limestone surface solution in Blender, informed by the existing
EF7 shell and measured scan joins. The previous cladding and flat edge-extension trials stay
parked. Review actual source shape/material quality before Unreal placement; retain shore,
boarding and departure clearance. Then address the coarse forest. Do not repeat these completed
cost controls or fresh-start checks unchanged. Moving cascade transitions, stereo, current
combined packaging, native 90 Hz and the complete PSVR2 journey remain unaccepted.
