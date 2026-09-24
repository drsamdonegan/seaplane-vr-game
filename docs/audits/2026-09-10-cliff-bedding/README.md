# Broad limestone bedding trials

No new cliff geometry was accepted. Three source meshes and a matching sedimentary material were implemented and inspected in the actual compact Unreal scene. All trials were restored. The original 514-actor world and all 1,544 content packages are unchanged; the current smaller-lagoon package passes its complete source, cook and archive check.

The saved map remains `fbd1165ac952444085394e29725eccf69e19de696186a36cd9f523f032a35280`. Both launchers still select `gates/journey-package/build-lagoon-compact-1/archive/Windows`. No new gameplay, collision, controls, lighting or headset acceptance is claimed. The user reports physical PSVR2 testing complete; this work does not request another headset test.

## What was tried

The `InteriorCliff_02_B` wall between the beach and departure was remeshed through Blender MCP. Each trial replaces 12,000 faces, preserves 466 original seam vertices and 63,451 outside faces, and produces 183,987 triangles. A fitted wall inclination removes the broad old shelves; scanned `cliff_side` displacement supplies smaller relief.

The initial cut at 34–36 metres crossed folded source edges. No candidate from those failed topology checks was saved or imported. A cut ending at 26 metres has a simple existing boundary, with no chart adjustment, new open edges or new non-manifold edges. All three native imports match every authored triangle position exactly; UV error is at most 1.2e-7 and normal component error about 0.003937.

| Review | Result |
|---|---|
| Source 1: relief gain 2.0, sharp angle 38° | Rejected. Excessive black slots and chipped, regular relief. |
| Source 2: gain 0.4, 5 cm filtering, sharp angle 70° | Rejected. Shelf removal is visible, but the surface is too smooth. A close inspection also fails convincing limestone. |
| Source 2 with matching sedimentary material | Superseded. Layer detail improves, but it does not solve the geometry. |
| Source 3: corrected height direction, gain 1.2, 4 cm filtering, matching material | Rejected. Still pitted and overly regular in the beach, pier and cockpit views. |

Raised scan heights initially increased radius, away from the inward cliff normal. Source 3 corrects that sign, but the visible result still fails. Another limitation is that `u = angle * 100` is a chart coordinate: its advertised 8 m horizontal texture span is only nominal and increases with actual cliff radius. Do not treat this as a true uniform physical scale or repeat the same height-field tuning without addressing the underlying form.

The surface experiment duplicates the selected V3 material, preserves it outside the treated area, and adds colour and normal detail from the same sedimentary source. It uses 231 frozen tile offsets to avoid different CPU/GPU sine hashes and explicit gradients to avoid filtering seams. Material compilation passed. These technical results do not constitute visual acceptance.

## Restoration and evidence

Each trial was an unsaved production preview. Unreal MCP restored the saved map by reloading it. A fresh editor then confirmed that the five new assets had no references outside the trial set. They were archived with verified hashes and deleted through Unreal MCP, dependents first. The complete original package set and full captured world match the baseline after cleanup.

`evidence.zip` contains the actual views, readbacks, source FBX transport, trial manifests, operation receipts and the exact rejected native assets. `index.json` hashes every payload. The full failed Blender scene files remain locally under `artifacts/environment/cliff-bedding-v1`, `-v2` and `-v3`; they are not production inputs. A read-only validation bug initially repeated the package hash scan; that owned editor was stopped before mutation, and the corrected check passed on restart. A preview validation call also used the wrong Vector equality signature; the completed preview was recovered and fully checked before capture.

No C++ or Blueprint changed. Validation consisted of native mesh readback, shader compilation, visual comparison, full world/package restoration and the current package provenance check. No collision integration or new package build was needed because no geometry was retained. All Unreal, Blender and game processes were closed at handoff. The GPU was rechecked as an RTX 3070 with 8 GiB; system-wide usage is not game performance evidence.

## Next source

[Poly Haven Coastal Cliff 04](https://polyhaven.com/a/coastal_cliff_04) is downloaded with its CC0 provenance, expected sizes, MD5 and SHA-256 checks. All four source files total 264,449,684 bytes. Blender MCP inspection measures about 86.77 × 24.25 × 11.00 m and LOD triangle counts of 1,537,429 / 768,962 / 384,480 / 192,240. The source site's 2,883,111 count is the sum of those LODs.

Two source renders show continuous natural rock forms, but substantial fallen blocks and a low overall height. It has not been fitted or imported into the game. The next useful trial is a continuous section at preserved proportions, with measured arc length, careful cliff-foot placement and integration into the surrounding cliff. Avoid vertically stretching it over the entire tall wall or scattering repeated outcrops. Inspect the actual Unreal result before committing to collision and packaging.

The overall AAA environment goal remains active and incomplete.
