# PassageSlope01 native comparison — rejected for production

The accepted coast is AAA85, including the user's 15 giant exterior limestone rocks.
This directory records a separate attempt to improve NI-V56-BED-01. It did not improve
the visible entrance boundary. Preserve it as negative evidence, not as a candidate
waiting for promotion. The complete AAA86 Blender source stays untouched in
coast-seam-v001, commit329f2ecfbf530e35feda57cef27aa8c402e9c8da.

## What was tested

One serial Unreal owner25052 loaded the exact622actor production world, imported
SM_Island02_PassageSlope01 into PassageSlope_V1Trial and saved nine trial assets.
The native mesh has3,221,640triangles and SHA9055f3c3964c400148a2979f60d2f9d9fc7cba68b9ace535b081ab56d2a43aa5.
All exported triangle-corner positions match exactly. Maximum normal error is
0.3891degrees, UV error2.3842e-7, invalid normals0. Across5,566,155render vertices,
red colour quantization error is below1/255 and G/B/A match exactly.

The first depth-atlas reconstruction failed its unchanged0.05cm guard at two pixels
(maximum0.07149cm). This was a source-coordinate precision mismatch. Using the
exact exported native float32 positions reduced maximum prior reconstruction error
to0.000024286cm. No threshold changed. Combined terrain/apron/shelf occlusion and
complete overlap footprint are retained. Geometry changes30,753raw depth pixels,
23,191combined pixels and15,460encoded pixels. Water equations remain CoastalEnvelope20;
only the depth texture differs. Material compilation reports no errors.

## Actual visual decision

Six native images were opened and inspected: original/candidate entrance, candidate
center, original/candidate water-hidden entrance, and restored production coast.
The broad recess replaces the straight support edge with an obvious S-shaped edge.
The submerged boundary remains too prominent. No production promotion is justified.
The center view does not establish a compensating visual improvement. Dry images
show the underlying support silhouette. The accepted dry cliffs and15coastal rocks
are preserved. This is a rejected art experiment, not completion of AAA-04 or NI-AAA.

## Collision and limits

240 native support traces agree with the source within0.000455323cm. A separate
51pair route/jetty control check fails exact numeric comparison for one control.
Both failures are retained in the audit; collision-observed.json contains all raw
paired/support hits and collision-review.json identifies the differing fields.
No tolerance is weakened and no collision acceptance is claimed. There is no full
aircraft sweep, self-intersection proof, played route, fresh candidate reopen,
moving review, performance or package acceptance. The visual rejection makes further
promotion checks unnecessary unless a new, explicitly justified candidate is made.

## Restoration and next work

Original mesh and water overrides were restored. All visibility was restored, the
canonical map was reloaded and the complete observed world compared exactly. Map
SHA7cb9e738b2e6dba5f25dd563dc371babdd687ef566937e43f6d393e9708c699e remains
unchanged. Both launchers still select new-island-coastal-boulders-1. Owner25052
closed; ownership-released.json independently confirms no editor/Blender/runtime owner.

Next investigate the accepted opaque submerged material's contrast independently
of geometry and water-surface shading. This is a hypothesis, not an implemented fix.
Read the saved/current material graph first; use an island-only derivative and exact
dry mask, inspect before/after images, restore if it does not improve the actual scene.
Do not hide collision hazards or treat brighter fog as an automatic improvement.
Full canopy/beach/camp/lighting and final played/stereo/performance work remains.

Raw receipts, executed helpers and native dumps remain on D under art-native/aaa87-*;
raw-evidence-manifest.json pins all77files. Six inspected images and restore/failure
receipts are in docs/audits/new-island/2026-09-21-passage-slope-native. Trial packages
are saved unassigned; native-packages.json pins their exact hashes. H87's proposal and
native-expectations NPZ files are hardlinks to H86: never mutate either in place.
