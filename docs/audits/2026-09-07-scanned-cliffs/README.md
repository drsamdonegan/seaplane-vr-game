# Scanned limestone environment pass — 2026-09-07

The saved production scene now includes three scanned rock sections that break up the regular lagoon terraces. This is an incremental visual improvement, not AAA acceptance. The water and ground from EF1 are retained.

Poly Haven Mountainside was prepared through Blender MCP and imported, shaded, given four LODs and placed through serial Unreal MCP. It supplies real irregular rock forms and 4K albedo, DirectX normal and roughness maps. See ASSET-LICENSE.md and source-provenance.json. Twenty-three patches are fitted to the existing walls in three spatial chunks; their lowest vertex is 325cm. Existing island geometry, route, aircraft, water, input and physics properties are unchanged.

## Review and correction

- Cycle1: missing faces in the pier/beach view. A temporary original-wall visibility control isolated the scans; a temporary two-sided material confirmed reversed winding from the reflected radial mapping. Both controls restored.
- Cycle2: Blender reversed face winding without moving any vertex or changing triangle membership. Unreal imported the correction with a single-sided material. The first capture had coarse streamed texture mips; a later matching capture resolved the rock detail without any setting change. Four native Game View views were reviewed. The resulting rock is less uniform, but patch joins, broad terraced landform, thin vegetation, bare sand and basic pier/aircraft remain visible.
- Two native import invocations in the first cycle: the first used Blender's internal mesh-data name; the second resumed the inspected asset and assigned canonical names. The corrected cycle2 FBX uses matching object and mesh-data names.
- EF2 procedural block cladding remains parked3/3; its audit is separate. EF3 used2/3 visual cycles. No further tuning was spent on that rejected block method.

## Verification

Current Content contains1095packages: seven new assets and the saved production map; all1087other EF1 packages are byte-identical. All exposed fields on the original288actors compare equal, with only three new scan actors. The three backward-facing native candidates were archived byte-for-byte and deleted through Unreal MCP after zero referencers were confirmed. Source candidates and recipes are retained.

Native editor collision queries hit each of the three new sections as positive controls. With existing actors ignored, the added geometry does not obstruct the 35m-wide departure prism or the dock-approach box sweep. Conservative source triangle bounds independently find zero intersections with the departure prism. These checks cover the additions only; they do not prove existing lagoon depth, aircraft dynamics, full journey, tracking or headset comfort.

Four native LOD triangle counts per section:

- SM_ScannedLagoon_01: 306928, 153464, 67524, 24554
- SM_ScannedLagoon_02: 306928, 153463, 67525, 24554
- SM_ScannedLagoon_03: 268562, 134280, 59083, 21484

The material compiles. It remains single-sided; Nanite stays disabled under the existing D3D11/SM5 VR renderer. No native C++ changed, so no unchanged runtime suite was rerun. Stereo GPU cost, package refresh and actual PSVR2 visual/90Hz acceptance are still pending. The old package and rendered diagnostic scopes remain stale.

## Next work

Improve canopy coverage and varied vegetation, then beach/cliff-foot detail and pier finish. The broad cliff form and integration of these rock patches still need artistic review. Preserve the current saved checkpoint, routes and physical scale; compare native views before accepting further changes.

Fresh reopen verification and final images are recorded in persistence.json and final/. raw.zip retains serial MCP receipts, source preparation, controls and import corrections.
