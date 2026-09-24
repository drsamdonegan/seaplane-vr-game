from pathlib import Path
import json
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;A=R/'docs/audits/new-island/2026-09-20-beach-occlusion'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
s=read(H/'saved-manifest.json');e=read(A/'evidence-manifest.json');m=read(R/'gates/journey-package/runtime-beach-occlusion-review-1/metrics.json');p=read(H/'package-reverified.json');assert read(A/'preservation.json')['result']=='BEACH_CONTACT_AO_PRESERVATION_VERIFIED'
timing='; '.join(row['view']['name']+' '+str(round(row['statistics']['GPUTime']['median'],4))+'ms' for row in m['views'])
text=f'''# BeachContactAO01 — AAA41 retained art progress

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
{s['map_sha256']}. BuiltData148e438f... exact.

## Source authority
Full master remains shore-contact-v002/DriftwoodCove_BeachStones01.blend,
SHA{s['source_sha256']}; all 18 TwigContinuity derivatives exact.
Supplementary isolated bake scene: BeachContactOcclusion02.blend,
SHA{s['bake_source_sha256']}; T_BeachContactOcclusion02.png
SHA{s['texture_sha256']}. This is NOT a replacement master. Re-bake contact AO if stone
poses or receiving terrain change. Never import rejected 01 assets or historical master trees.

## Review and delivery
Native contact/beach/back/overhead views inspected.44 native moving frames retained;
only 3/23/41 inspected. Fresh contact capture inspected, mean pixel-channel difference
.1868/255 from authoring view. No whole-clip, normal arrival, headset or final AAA approval.
Fixed native beach ABAB, 600 frames/phase: GPU 8.2714/8.23395/8.27165/8.27550ms,
496 draws each; changes-.03745/+.00385ms within variation. Original helper timing label
said3 bindings; actual executed select toggles all 7, documented in metrics scope.
Packaged 600-frame mono views: {timing}. Not a VR 90 Hz acceptance claim.
Close-view GPU maximum 37.0187 ms despite 3.81645 ms median/4.1513 ms p95; the diagnostic
run does not establish frame-pacing or normal-play performance acceptance.
Both launchers select D:/SeaplaneVR-Builds/new-island-beach-occlusion-1/archive/Windows.
Package SHA{p['package_sha256']}. Previous BeachStones01 archive preserved.
Source/cook/archive/startup/camera/CSV checks pass; all GPU owners closed.
{len(e['entries'])}raw entries and{len(e['viewed_images'])}actually viewed images retained.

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
'''
history=H/'INVESTIGATION.md';assert not history.exists();history.write_bytes((H/'AUTHORING.md').read_bytes());(H/'AUTHORING.md').write_text(text)
block=f'''**Current AAA-41 / BeachContactAO01, from verified 109ef903.**
Retained art PROGRESS; NI-AAA ACTIVE.
[Native and packaged review](../audits/new-island/2026-09-20-beach-occlusion/README.md).
1,855 dry stones gain source-derived sand contact AO plus restrained lower-face shading.
Seven material overrides only (3 terrain / 4 stone), 6 saved packages; 593 actors otherwise exact.
Original master / 18 tree derivatives,1,162 plants / current wind,599 submerged stones, accepted
cliffs AND materials, jetty/home, water/depth and navigation exact.199 protected files
and7 unrelated edits verified. Full master remains BeachStones01 SHA{s['source_sha256']}.
Supplementary CUDA02bake is isolated; read beach-occlusion-v001/AUTHORING and saved-manifest.
Save 8032 / fresh 14960 map{s['map_sha256']}; BuiltData148e438f... exact.
Native 44 motion frames retained; only 3/23/41 viewed. ABAB 600 frames per phase GPU
8.2714/8.23395/8.27165/8.27550ms,496 draws each; no meaningful measured cost increase.
Packaged 600-frame mono views: {timing}. No played/headset/final AAA acceptance.
Both launchers select **D:/SeaplaneVR-Builds/new-island-beach-occlusion-1/archive/Windows**.
Package SHA{p['package_sha256']}; prior BeachStones01 archive retained.
Source/cook/archive/startup and fresh render pass. All owners/listeners closed.
{len(e['entries'])}raw entries/{len(e['viewed_images'])}actually viewed images retained.
OptiX01 and sampler-limit native preview explicitly rejected, never promoted; successful
CUDA02/shared-sampler retry retained. Source-registration all 1,855 centres passes.
Relocated 31 completed build / 5 runtime receipt directories to D:; hashes / original paths exact.
Scoped commit proof: gates/mcp/aaa41-beach-occlusion-checkpoint/checkpoint-head-verified.json.

**Next:** prioritize arch-water reflection in a fresh integrated reference comparison.
Inspect actual reflection path and previous AAA13/AAA35 failure history before a different
destination-only correction. Thin beachgrass and close foliage cost remain open.
Preserve current beach grounding, accepted cliffs AND materials, full trees/wind,
Sediment03, rounded stones and all navigation. No further stone subdivision/contact-bake
loop or repeated failed water controls. Integrated user/played review still required.

'''
path=R/'docs/goals/GAME-STATE.md';old=path.read_text();start=old.index('**Current AAA-41');end=old.index('**Delivered AAA-40',start);path.write_text(old[:start]+block+old[end:])
path=R/'docs/goals/NEW-ISLAND-PROMPT.md';old=path.read_text();start=old.index('Current delivered checkpoint:');end=old.index('```text',start)
intro='''Current delivered checkpoint: **AAA-41 BeachContactAO01**, over BeachStones01,
TreeBreeze02, Sediment03 and the accepted compact island.
Read GAME-STATE and artifacts/islands/island_02/beach-occlusion-v001/AUTHORING.md.
Seven destination material overrides improve dry-stone grounding. Full master remains
BeachStones01; CUDA02 contact-bake scene is supplementary. Current trees, accepted
cliffs AND materials, jetty, water, collision and home exact. Saved/reopened/packaged.
Both launchers select new-island-beach-occlusion-1; all GPU owners closed.

Next: prioritize the arch-water reflection artifact after reading AAA13/AAA35 failure
history. Use a different diagnosis/correction; do not repeat rejected depth/mip/normal/
specular/fog controls. Thin beachgrass and close foliage cost remain open.
Preserve current complete trees/wind, beach grounding and navigation. No further stone
subdivision/contact bake or repeated foliage/wind setup. NI-AAA remains ACTIVE.

'''
path.write_text(old[:start]+intro+old[end:]);(A/'README.md').write_text(text+'\n![Beach contact](aaa41-grounded-contact-1-contact_close.png)\n\n![Packaged beach](packaged-beach_detail.png)\n\n![Packaged lagoon](packaged-bowl_waterline.png)\n');print('Wrote verified AAA41 checkpoint')
