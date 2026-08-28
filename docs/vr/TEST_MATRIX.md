# Test matrix

| Suite | Host | Automated | Physical/manual | Current state |
|---|---|:---:|:---:|---|
| Runtime manifest/schema/hash | macOS + Windows | yes | no | Passed for `island-893c4f9c0ecbbba7` |
| Blender render/collision quality | macOS + Windows | yes | contact-sheet review | Passed; six-view single-world sheet reviewed |
| Unreal scaffold structure | macOS + Windows | yes | no | Pass: zero static errors; binary-map warning expected on Mac |
| Unreal compile/editor automation | Windows | yes | no | Includes map-scale and Chaos lifetime/recreation regressions; execution pending G1 |
| Packaged Win64 smoke | Windows | yes | launch observation | Bounded launch/exit runner implemented; execution pending G1 |
| PSVR2 OpenXR/controller probe | Windows | partial | headset required | Pending G2 |
| Traversal/boarding/cockpit | Windows | partial | headset required | Pending G5/G7/G10 |
| Flight/water handling | Windows | deterministic solver tests | pilot review required | Pending G8/G9/G14 |
| Comfort/performance | Windows | telemetry/trace | headset required | Pending G13/G16 |
