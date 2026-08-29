# Test matrix

| Suite | Host | Automated | Physical/manual | Current state |
|---|---|:---:|:---:|---|
| Runtime manifest/schema/hash | macOS + Windows | yes | no | Passed for `island-6a94452fb58f8072` |
| Blender render/collision quality | macOS + Windows | yes | contact-sheet review | Passed; six-view single-world sheet reviewed |
| Unreal scaffold structure | macOS + Windows | yes | no | Pass: zero static errors; binary-map warning expected on Mac |
| Unreal compile/editor automation | Windows | yes | no | Passed G1: 4/4 editor tests including Chaos lifetime/recreation |
| Packaged Win64 smoke | Windows | yes | launch observation | Passed G1: 4/4 packaged tests and bounded clean D3D11 launch |
| PSVR2 OpenXR/controller probe | Windows | host probe complete | headset required | Host probe passes runtime/controllers but reports `PSVR2HmdOrAdapter` missing; pending physical G2 |
| Traversal/boarding/cockpit | Windows | partial | headset required | Pending G5/G7/G10 |
| Flight/water handling | Windows | deterministic solver tests | pilot review required | Pending G8/G9/G14 |
| Comfort/performance | Windows | telemetry/trace | headset required | Pending G13/G16 |
