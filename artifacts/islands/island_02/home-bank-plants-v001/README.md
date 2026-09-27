# Home-bank plant visibility — H219

NI-D15: reference-led environment art on both islands; no flight testing.
H218's fuller low shore is retained. Its angular bank outline and broad smooth
wall transition remain the next source-art issues.

## Delivered correction

Five shaded bank trees were absent in H217/H218 packaged scenery, despite exact
editor/PIE placements and valid bounds. Two sunlit bank trees remained visible.
The three affected HomeArt_Canopy small-tree groups contain 12 plants total.

Ten actual packaged controls isolate automatic dithered foliage LOD: every forced
LOD0/1/2/3 and automatic LOD with dithering disabled restores the five trees.
Occlusion disabling, terrain LOD0 and HISM rebuild alone do not. Both runs exit 0.
The newer engine-audio-worn-1 baseline is byte-identical to H218's baseline.
See runtime-controls-analysis.json and both runtime*/Frames directories.

Local UE5.8 code uses a WPO-expanded radius for HISM CPU traversal, but a radius
without that extra extent for the per-instance dither thresholds. The bank root
material declares 28cm; branch and leaf materials declare 10cm. This is the
identified mismatch; the normal packaged candidate restores the missing trees.

The delivered revision copies three meshes and three materials into
/Game/SeaplaneVR/Islands/HomeBankPlants_V1. All 12 world poses are exact. All four
mesh LODs retain their full geometry, normals, tangent values, UVs, sections,
collision flags, build settings and screen-size settings.

Each material retains its original nodes, surface outputs and wind. An explicit
per-axis 28cm clamp matches the old primitive-level WPO clamp, and the automatic
material WPO extent becomes 0. Each mesh instead receives finite local bounds
padding of sqrt(3)*28/minimumInstanceScale+0.1cm. This contains the old world-space
displacement cube under every retained rotation and scale. CPU traversal and
dither thresholds now use the same mesh bounds. Automatic LOD and dithering remain.

Only 3 mesh and 9 material bindings change in the 677-actor scene. No plants are
added or moved. Original SmallPlants Blender geometry remains authoritative;
no source geometry edit was needed. Native checks and save/reopen pass. Three
candidate and two persisted native views were opened. Six normal packaged views
confirm the restored bank trees and retained compositions on both islands.

## Ownership and continuation

Editor 24728 closed normally 0 after the saved-close receipt. Earlier read-only
editor 22332 also closed 0. The dispatcher is restored from dispatcher-before.py.
Do not rerun setup.py or completed preparation methods.

Package home-bank-plants-1 and archive integrity PASS. All 638 directly referenced
scenery assets are cooked. Both launchers select
D:/SeaplaneVR-Builds/home-bank-plants-1/archive/Windows. Current audio b070ac4 and
all 27 protected files remain exact; generated build logs are preserved separately.
The six scenery views and six paired near/far views were personally reviewed.
At the closest camera the five previously missing shaded trees now appear; all
seven camera-region plants remain visible in candidate views at three distances.

Each paired fixed-camera desktop sample contains 720 frames. Median GPU time is
14.9954 ->15.0303ms (+0.23%); median render-thread time3.50085 ->3.86095ms and
local GPU memory2786.5 ->2885.7MB. These single desktop samples establish no
headset or whole-scene performance acceptance. Raw CSVs and cost-comparison.json
are retained. No flight or pilot tests were run.

All H219 editor/runtime processes closed normally. closure-audit.json verifies
saved scene/assets, protected work, package, launchers and zero native processes
before handoff. Native ownership was then explicitly RELEASED to aircraft task
01a0d68e-5c16-7840-b3b3-9a4a9859ffe1 for its reserved Blender window. Do not launch
native work until current ownership is coordinated. Continue NEXT-ART.md afterward.
Whole NI-AAA remains active/incomplete; this is a delivered visibility correction.

Map SHA:
414af4d0a35d083fdeb205fa7e8167d45f18ae7d0633984f21b4d56174d3f308.
Package SHA:
2cadec6bea8fa2eaa1fd17221495976e79d0b586591443f0ce35a61cf14432fb.
saved-manifest.json records six asset hashes; world-after.json.gz records scope.
JourneyBeforeBankPlants.umap.rollback retains the exact H218 predecessor map.

## Retained diagnostic failures

Two initial EXEC launches failed because Unreal prefixes filenames lacking the
substring Binaries, even absolute paths. Owned processes closed; evidence is in
runtime-controls-failed-path-1/2. Successful scripts use Binaries/commands.txt.
No screenshot/control pass is claimed for failed runs.

A wrong Clamp input name was corrected after native pin inspection. An initial
mesh fingerprint included tangent memory addresses; actual tangent values now
compare exactly. A same-pose refresh changed quaternion representations by at most
2.23e-16; that preview was discarded by loading the original saved map. The final
candidate uses RebuildFoliageTrees without a pose roundtrip and has exact poses.
Earlier failure files are historical; final bounds-check passes 72 queries.

## Next source art

bank-outline-sections.png maps visible corners near source X -50..-59m / Y 67..80m.
The strongest angular change is at 0.4–1m height; the 2m contour is smoother.
outline-candidate.py is only a read-only curve study, not replacement geometry.
H218/HomeLowShore01.blend and geometry01.npz remain authoritative. Preserve the
fuller foot and refit affected dressing after a Blender-authored shape edit.
