# Shore sediment pattern — working revision

Pale sand pockets now break up the uniform gravel under the clear shallows. The same
irregular pattern blends the fine surface normals, so the pockets read as smoother sand.
This is a modest shore refinement; sparse isolated stones and a horizontal seabed band
still need work. The known water reflection band and fine foliage noise remain open.

![Packaged shoreline](packaged-reef_broad.png)

![Packaged shallow detail](packaged-reef_close.png)

![Native camera sequence](shore-motion.webp)

The 42-frame animation preserves native pixels and 13.271s timing. Samples 3/21/40 from
both variants were inspected, not the entire sequence or full-rate gameplay.
The accepted cliff material and dry beach remain exact. Only 3 material bindings on
one terrain component change; all 593 actor placements/geometry, 1,162 plants, jetty,
water material, home island and controls are preserved. No new geometry or texture.

Pattern01 exposed green legacy sand absorption and was rejected. Pattern02 was too dull.
Pattern03 uses the accepted sand brightness/tint with the same submerged attenuation as
the gravel. Copies preserve original assets and both rejected trials remain unassigned.
Original contact-cliff graph is unchanged; prepared graphs and instance values verified.

Saved map reopened in a fresh editor. 100protected
asset/config/source hashes and 7 unrelated edits exact. Full source/cook/archive, startup,
three packaged camera pairs and 600-frame CSV checks pass. Current package:
`D:/SeaplaneVR-Builds/new-island-shore-pattern-1/archive/Windows`, selected by both launchers.
Prior CanopyVolume build preserved. Map SHA`69db2bfabd3dfcf88117a1ddd9a81a975efcf336e7b33070afcf37775a386341`.

Native ABAB GPU medians 8.18025/8.22375/8.22820/8.21480ms show similar total cost in this
beach view. Packaged GPU medians: reef_close 5.6412ms, reef_broad 8.1536ms, beach_detail 6.1716ms. RTX 3070, D3D11/SM5, monoscopic, 1600x900 packaged.
These timings are not a headset, 90 Hz, ordinary flight/taxi or final AAA acceptance.

[Evidence manifest](evidence-manifest.json), [preservation](preservation.json),
[authoring record](../../../../artifacts/islands/island_02/shore-pattern-v001/AUTHORING.md).
NI-AAA remains active. Next: improve stone grouping/integration or fine foliage readability
against the references, then further integrated visual, flight/taxi and headset review.
