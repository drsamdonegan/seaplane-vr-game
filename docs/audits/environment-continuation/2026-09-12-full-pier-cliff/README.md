# Complete beach-to-pier limestone wall

The full 02B wall now replaces the old backing sectors and the partial source61 overlay. Matching native views show a continuous eroded face instead of an overlay ending below a smooth upper slope. This is an accepted improvement, **not final AAA environment acceptance**. The adjoining right support, broad smooth areas, conspicuous upper plateau material/tree edge and overall water/scene fidelity still need work.

## Saved implementation

- Blender source68 / native41: 443,187 triangles, two UV channels, 399,172 dry and 44,015 submerged-material triangles. Every original boundary position and height is fixed; source vertices at or below 0.3 m are unchanged. Geometry has no non-manifold edges. Source/render readback matches every triangle, winding, position and UV; maximum normal error 0.00394.
- Actor354 uses the complete surface. Old render sectors127/128/129/130/227 are hidden. Existing dry and sediment materials are retained in depth-based sections.
- The obsolete query160 now uses the exact wall. Shared aircraft193 uses backing6: the existing neighbouring and submerged coverage is preserved while the obsolete cliff-foot approximation is recessed behind the new exact collision face. Source backing trials1–5 were rejected; trial1 was overly broad, later trials exposed submerged interpolation and boundary preservation issues.
- Candidate collision:624 independent native/FBX ray comparisons and four isolated route sweeps pass. Composite checks:344 contacts pass, including28 explicitly preserved original boundary/submerged aircraft approximations. These exceptions require both visible source geometry and prior backing contact to be unchanged; they do not exempt newly displaced contacts. Maximum isolated candidate error is0.001371cm. This does not represent a played journey.
- Two complete pine instances, component75 indices5/8, move to nearby limestone ledges. Native top-surface intersections verify both roots2cm into the rock. No separate crown instance shares these trees' transforms; each moved asset contains its own tree geometry.
- Four matched native views, four additional context views, and three of24 sparse approach frames (000/012/023) inspected. Fresh persistence/collision/tree audit PASS in editor4608; zero unbuilt light/primitive interactions. All four fresh views inspected; fresh editor closed cleanly. Package integration follows this source checkpoint.

## Measured cost

Mono RTX3070, UE5.8.2, D3D11/SM5 editor,100% screen percentage. Three balanced previous/candidate pairs per view. Beach-facing GPU deltas:-0.54535,-0.53915,-0.54115ms; close:-0.77305,-0.73165,-0.74495ms. Candidate medians16.4761–16.52175ms /13.778–13.82555ms respectively. These are desktop editor measurements, not headset performance. Physical PSVR2 testing remains user-reported complete under the amended brief.

Map:529 actors /1,673 packages, SHA256 dc3755c274d701ddd13ca5a708636c0491e998e3ed6344c386f19ecb7ad131b4. Controls, aircraft and water systems are preserved. Current launchers remain cliff-cost1-1 until the combined replacement package is verified.

## Playable integration

Source4f88385c built successfully in189.00s/native0 at D:/SeaplaneVR-Builds/cliff-full68-1/archive/Windows. Strict post-startup check PASS:51files/2,506,642,716bytes/1,594cooked headers,9maps/27journey-input/3teleport-preview packages. Diagnostic startup22952 exited0; actual PNG inspected. The controls executable retains SHA256 0f773d4c030adb518eba70bfa73d6dbc92c64b42525fa413b470260d5cbde39a. Both launchers select cliff-full68-1 and DryRun passes. This is not a newly played or stereo journey.

Subsequent source ray inspection narrows the next defect: from beach spawn, yaw65/pitches5,12,18,26 hit the full02B end at source angles-5.57,-6.80,-7.16,-7.06 degrees. Source68's deformation begins at-1.5 degrees; those outcrops remain outside it. Address this end of the same full wall first, preserving the neighbouring seam, before attributing that visible defect to the distant support239. The positive-angle portion and its two corrected trees should remain fixed.
