# BeachContactAO01 — AAA41 retained art progress

Dry stones now have restrained contact shadows on the real sand beneath them, with
slightly darker lower stone faces. Wide views retain the pale crescent. The source AO
is baked from the actual 1,855 stone shapes/poses and5,890 receiving triangles, distance 0.30 m,
4096 × 2048, 32 samples on CUDA. All receiver heights exact; UV registration matches all
stone centres. The lower-stone .65..1 diffuse factor is an artistic hemisphere cue,
not a second physical bake. Upper faces and all original surface detail stay intact.

Seven material overrides only across 593 actors: 3 terrain and 4 dry-stone groups. Six saved
packages in BeachOcclusion_V1Trial. Original materials are preserved; copied sand
uses shared-wrap samplers for existing wrap/default textures to stay under SM5 limits.
AO uses shared-clamp. Original geometry,1,855 placements,599 submerged stones,1,162 plants,
current wind, accepted cliffs AND their materials, jetty, home, water and navigation exact.
199 protected files and7 unrelated edits verified. Save 8032 / fresh 14960 verify map
cf71ff6d4459a3053715541c26547661c98558dc4fc1b4615400c055d12b2980. BuiltData148e438f... exact.

## Source authority
Full master remains shore-contact-v002/DriftwoodCove_BeachStones01.blend,
SHA2669dafe3f29a142d5e083f8cc3bcefc30dbbfb0df9559f5debd1d47a5155192; all 18 TwigContinuity derivatives exact.
Supplementary isolated bake scene: BeachContactOcclusion02.blend,
SHAf8923274dc7e6f4acfac4e1be45932b2e24cad3810ca8aa084b2002c4c2965d1; T_BeachContactOcclusion02.png
SHA27f2414a8daea153e67410d796930498db3c39c2777132ae1405d0476cc70b7e. This is NOT a replacement master. Re-bake contact AO if stone
poses or receiving terrain change. Never import rejected 01 assets or historical master trees.

## Review and delivery
Native contact/beach/back/overhead views inspected.44 native moving frames retained;
only 3/23/41 inspected. Fresh contact capture inspected, mean pixel-channel difference
.1868/255 from authoring view. No whole-clip, normal arrival, headset or final AAA approval.
Fixed native beach ABAB, 600 frames/phase: GPU 8.2714/8.23395/8.27165/8.27550ms,
496 draws each; changes-.03745/+.00385ms within variation. Original helper timing label
said3 bindings; actual executed select toggles all 7, documented in metrics scope.
Packaged 600-frame mono views: contact_close 3.8164ms; beach_detail 6.4072ms; bowl_waterline 8.8105ms. Not a VR 90 Hz acceptance claim.
Close-view GPU maximum 37.0187 ms despite 3.81645 ms median/4.1513 ms p95; the diagnostic
run does not establish frame-pacing or normal-play performance acceptance.
Both launchers select D:/SeaplaneVR-Builds/new-island-beach-occlusion-1/archive/Windows.
Package SHA2d8d98676fc7579c142f11a262ca38f9aa56010ec647458a4fd523de59c70aff. Previous BeachStones01 archive preserved.
Source/cook/archive/startup/camera/CSV checks pass; all GPU owners closed.
239raw entries and16 actually viewed images retained.

## Attempts and continuation
Initial receiver check hit one unrelated overhead cliff lip; corrected origin above
each actual stone gives 1,855 exact ground heights. OptiX01 kernel failed despite nominal
success; rejected with actual log/pixel evidence, never imported. CUDA02 is valid.
Native PREPARE1 Path type / PREPARE2 UV pin errors were inspected/recovered before assignment.
PREPARE3 exceeded SM5 sampler 16. Its failed unassigned compile was aborted only after
verifying owned editor 18228 / worker 6944 and unchanged map; native worker error retained.
Fresh 8032 / PREPARE4 shared-sampler copies compiled cleanly. Scope observer was corrected
to account for both resolved and override material arrays; no extra scene mutation.
First cook checker still required superseded unreferenced Sediment03 parent assets;
updated it to require the actual new parents and all sampled textures. Strict dependency
verification then passed. Original unused parent files remain protected in the project.
Motion client cleanup 202 followed successful exact restoration / exit 0. Fresh launch 4
initially caught a lingering listener; no process launched, then 14960 started after exit.
31 completed build receipt dirs and5 completed runtime dirs relocated to D: with hashes,
original paths and content exact; relocation receipts retained. No asset data deleted.

Next prioritize the visible arch-water reflection artifact in an integrated reference
comparison. Inspect the actual reflection path and existing failed AAA13/AAA35 controls
before a different bounded destination-only correction. Beachgrass remains thin and
close foliage cost remains open. Preserve this beach grounding, accepted cliffs,
current complete trees/wind and all navigation. Do not repeat subdivision, contact bake,
bulky trees, twig pruning, leaf-collapse/extraLOD, wind setup or rejected water controls.
NI-AAA remains ACTIVE; user review and final played/VR evidence remain outstanding.
Scoped commit proof: gates/mcp/aaa41-beach-occlusion-checkpoint/checkpoint-head-verified.json.

![Beach contact](aaa41-grounded-contact-1-contact_close.png)

![Packaged beach](packaged-beach_detail.png)

![Packaged lagoon](packaged-bowl_waterline.png)
