# Angular crest: local improvement, cost measured

NI-AAA progress on 2026-09-15. All822 approved natural plants remain in the saved game.
The original bulky vegetation replacement is complete; this study concerns the exposed
rock between those plants. The accepted terrain remains MassingV28/canopy19.

The V18 candidate adds three unequal, inclined outcrops in a bounded Sector07 opening.
Matched Unreal close/oblique views and representative moving frames show a useful
local improvement over the smooth slope. Its extra65142triangles have a small but
consistent close-view cost. Compare reduced subdivision before production retention
or replicating this detail around the rim. This is a design/optimization choice;
no automatic timing threshold was failed or relaxed.

## What was inspected

- V14 identified the actual visible crest using190 source camera rays,47 of which hit
  the selected ground. Source views were corrected to native90degree horizontal FOV.
- V14's six caps resembled cut blocks. V15 reduced them to three inclined asymmetric
  outcrops. V16's straight joints/extruded sides were too schematic. V17 added finite
  uneven side beds and irregular small cap contacts. Actual source/context images
  were inspected before saving a complete candidate.
- V18 is the full supported source derived from accepted canopy19 plus the pinned V17
  recipe. It contains840objects:18terrain and822natural plants. Only Sector07 geometry
  changes;27plants translate to remain supported. Their meshes, rotations, scales and
  materials remain unchanged. Maximum translation2.575955m.
- Independent scope/root and geometry checks pass:839unchanged geometry signatures,
  all822roots supported, spacing/prisms clear,9269shared positions exact, no zero-area
  triangles or proper crossings in the documented finite test. Sector07 has264204tris.
- Native import saves one mesh and four importer materials in isolated Rim_V18.
  Exact exported coordinates,83surface contacts(max0.00224949cm),822roots,7route sweeps,
  16jetty contacts and preservation of529homeactors/1697packages/41destination pass.

## Native views and movement

All four before/after pairs were actually viewed. The close and oblique pair show the
new rock forms; aerial and waterline differences are modest because the edit is local.
Most of the broad pale shoulder remains unfinished. No finalAAA/userapproval is claimed.

| View | Baseline | Candidate |
|---|---|---|
| Whole island | [Before](native-before-aerial.png) | [After](native-after-aerial.png) |
| Waterline | [Before](native-before-inner.png) | [After](native-after-inner.png) |
| Oblique | [Before](native-before-detail.png) | [After](native-after-detail.png) |
| Close crest | [Before](native-before-close.png) | [After](native-after-close.png) |

The finite native camera sweep records51sparse images and1922verified engine poses over
a32.99m captured path. Frames0,10,15,25,35,40,45,50 were inspected. The ledges and foliage
remain coherent in those samples. Camera/settings/world/package restoration passes.
This is monoscopic sampled evidence, not continuous-frame flicker or stereo/flight proof.
[Beginning](motion-000.png), [middle](motion-025.png), [end](motion-050.png).

## Measured cost and decision

Each view uses six balanced240frame stages, candidate/previous/previous/candidate/
candidate/previous, on the same actors with the27plant translations switching together.
Same materials, lighting and camera; D3D11/SM5 editor at100% screen percentage. Each
stage retains230samples after trimming five frames from each end. Exact preview restored.

| View | Three candidate-minus-baseline GPU medians(ms) | Candidate GPU medians(ms) |
|---|---|---|
| Close | +0.17205 / +0.15465 / +0.09685 |10.7192 /10.67925 /10.7449 |
| Aerial | +0.10145 / +0.07365 / +0.54220 |9.7075 /9.7080 /10.18725 |

Close base-pass increments are+0.0902/+0.1024/+0.0942ms. Aerial base-pass increments
are+0.0204/+0.0246/+0.0266ms; its larger third total-GPU delta warrants caution about
measurement variation. These are not a90Hz headset budget pass. Both mesh sets remain
loaded during the comparison, so stage VRAM is not added asset-memory cost.

Preserve the angular design, test23cuts against47with the same form controls, and choose
the visual/cost balance before retention. Do not rerun unchanged V18 correctness/cost.
[Next action](next-art-plan.md) and the single NEW-ISLAND block in GAME-STATE own resumption.

## Persistence

V18 source SHA256 `7e0a58096350a297b6cf3bc5e9843097571ef0c63dce6c7225e32b49df549749`.
Accepted map SHA256 `46da8664a364b18ded624c821ab449f70a6bf6061ae6c53d601c2bbc0d77de30`.
RESTORE verifies the exact accepted world and all822original poses. No candidate saved
in the map. Five trial assets remain saved unbound for reproducible comparison.
Owner shutdown and archive verification receipts are recorded in manifest.json/raw.zip.
No C++ or Blueprint changes; Python syntax and native save operations pass.

Controls are `D:/SeaplaneVR-Authoring/new-island/aaa03-angular-crest-source-1` and
`aaa03-angular-crest-native-1`. Host helper preparation initially hit a CRLF marker
assertion before modifying its dispatcher; the explicit completion script resolved it.
Source lifecycle shutdown uses the documented dedicated-process handoff after saved
readback. Initial terminating-process readback and later absence are both preserved.
The public launcher still selects the old lagoon-ripples1-1 package. Current packaged
arrival, remaining environment work and final user visual acceptance stay open.
