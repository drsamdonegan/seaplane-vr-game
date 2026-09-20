"""Write the delivered art checkpoint only after all evidence and selection exist."""
from pathlib import Path
import json,shutil
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;A=R/'docs/audits/new-island/2026-09-20-beach-tufts'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
s=read(H/'saved-manifest.json');e=read(A/'evidence-manifest.json');p=read(H/'package-reverified.json');runtime=R/'gates/journey-package/runtime-beach-tufts-review-1';m=read(runtime/'metrics.json')
assert read(H/'preservation.json')['result']=='BEACH_TUFT_PRESERVATION_PASS'
assert read(H/'launcher-selection.json')['result']=='CURRENT_REVIEW_BUILD_SELECTED'
assert read(H/'ownership-released.json')['result']=='ALL_ART_OWNERS_RELEASED'
timing='; '.join(row['view']['name']+' '+str(round(row['statistics']['GPUTime']['median'],4))+' ms' for row in m['views'])
text=f'''# BeachTufts02 — AAA43 retained art progress

The 283 existing beach tufts have fuller low growth, retaining the original tallest
blades and the open beach composition. Each scanned clump gains two shorter rotated
copies: 118 degrees / XY .82 / height .86 and 239 degrees / XY .72 / height .70.
The original vertices, UVs and height range remain exact. All four whole-blade LODs
are retained for five variants; triangle counts triple. LOD0 counts are
2,142 / 5,280 / 3,645 / 7,467 / 4,992. Authored normals use inverse-transpose transforms.

Only five beach mesh bindings change across 593 actors. All instance poses, materials,
collision and all other observed world fields remain exact, including delivered Guns.
The 4,606 upper-island grass placements, 1,162 plants/current wind, 1,855 dry stones,
599 submerged stones, beach contact AO, accepted cliffs AND materials, jetty/home,
physical water/depth and navigation are preserved. No C++ or Blueprint edits this pass.
205 protected files and all 31 unrelated combat/earlier dirty files match their baselines.

## Source authority and native persistence

Supplementary prototype source: beach-tufts-v002/BeachTufts02.blend,
SHA256 {s['grass_source_sha256']}.
It derives from the existing CC0-1.0 PolyHaven grass_medium_02 scan and ShoreGrass.blend,
SHA256 f8f5fdae1bf61327df60c1c6abc451d23393c91fa16f540c401e0d350938e9b5.
Provenance: artifacts/environment/polyhaven-source/grass_medium_02/provenance.json.
Blender MCP 20628 authored, exported, saved/reopened and closed this source.
The full master remains shore-contact-v002/DriftwoodCove_BeachStones01.blend,
SHA256 {s['source_sha256']}; all 18 TwigContinuity tree derivatives remain exact.
Do not overwrite current trees or BeachTufts02 with the older master prototypes.

Unreal MCP 11688 saved; fresh editor 2064 reopened and verified the 593-actor scene,
all five packages and all 20 LOD position/triangle/UV/normal buffers. Maximum position
error 0.000001907 cm; maximum normal difference approximately 0.374 degrees.
31,635 original/added root vertices lie beneath the retained source sand surface;
maximum original gap -0.0148872 m, added gap -0.0170849 m. Roots/collision were not moved.
Saved map SHA256 {s['map_sha256']}.
BuiltData SHA256 {s['built_data_sha256']}, unchanged.
Native namespace: /Game/SeaplaneVR/Islands/Island02/BeachTufts_V2Trial.

## Actual review and playable delivery

Close, mid, broad and fresh-editor views inspected. 44 native motion frames captured;
only frames 3, 23 and 40 were actually viewed. Fine seedhead aliasing remains, and the
mid-distance beach is intentionally sparse. This is a modest working improvement,
not final AAA vegetation approval or a claim that all captured frames were reviewed.

Corrected native close ABAB test: four 600-frame phases, GPU medians
7.3125 / 7.11815 / 7.12235 / 7.07460 ms. No measurable increase in these desktop samples;
no claimed speedup. RHI draw/primitive counters were unchanged; that does not establish
a reduction in actual geometry workload. No physical stereo/90 Hz acceptance is claimed.

Current playable archive: D:/SeaplaneVR-Builds/new-island-beach-tufts-1/archive/Windows.
Both existing launchers select it. It includes the previously delivered aerial combat
code/assets; the prior aerial-combat-1 archive remains intact. Combat code is unrelated
uncommitted work and is not included in this art commit. Its 3 combat / 17 Journey tests
remain the separate combat task's evidence; this art pass did not rerun or claim them.
The package built successfully and passed complete source/cook/archive verification
both before and after packaged review. Package receipt SHA256 {p['package_sha256']}.
Three packaged 1600x900 mono camera PNGs actually inspected, with 600 verified frames
per view: {timing}. These stationary diagnostic timings do not establish played or
headset performance. Normal initial player/aircraft/gangway contract passes. Rival
startup reports 24 visual parts and airborne=true; no firing/AI encounter claim here.
All art editor, Blender, runtime and package owners are closed; MCP listeners released.
Only the two generated FileOpenOrder logs were restored to their immediate prebuild
combat-current bytes. No combat source/config/assets were restored to older versions.
{len(e['entries'])} raw entries and {len(e['viewed_images'])} unique actually viewed images retained.

## Rejected attempts and recovery

AAA42's FrozenOriginal, ManualOnly, OpaqueFull, NoSurfaceFog, VarianceRays and
RippleEnergy materials are saved but unassigned. Their real images did not justify
a production water change. The bright arch-shaped reflection includes the manual
cube term; that does not prove all horizontal artifacts share one cause. Keep the
legitimate sky-aperture reflection. See the separate water-radiance audit.

BeachTufts01 widened blades by 1.85 horizontally and preserved heights/UVs/topology,
but increased splay without convincing fullness; rejected and restored. Its earlier
polynomial transform guard found two folded variant-B triangles before source mutation
or saving. All failed/rejected receipts remain; five native 01 meshes stay unassigned.

The first broad ABAB timing run captured four phases, then restoration failed because
SetStaticMesh returns false on a no-op assignment. That run remains FAIL and its timings
are excluded. Explicit MCP recovery restored the exact candidate and performance settings.
The corrected helper checks the current mesh and records original settings. UE5.8 has
no r.GPUStatsEnabled CVar; the helper uses r.GPUCsvStatsEnabled and restored startup value 0.
The subsequent close ABAB passed and restored settings/world cleanly.

The host preservation check initially compared two Unreal Color repr allocation
addresses across editor processes. The corrected comparison ignores only those
addresses in light_color, requires the full RGBA tuples to match exactly, and still
compares every other world field. The two observed repr differences are retained.

## Continue NI-AAA

Start a fresh integrated reference comparison across whole-island aerial, entrance,
waterline, beach and foliage, then choose the largest visible trees/beach/water gap.
Do not repeat rejected water variants or continue polishing grass by default.
Open issues: fine grass-edge aliasing, arch-water reflection appearance, close foliage
cost and coherent reference resemblance in actual play. Preserve accepted cliffs,
current tree geometry/wind, beach grounding, water depth, navigation and delivered combat.
User/played integrated review and specific final VR performance evidence remain open.
The full NI-AAA goal is unfinished. User resumed work after the combat owner released;
the goal API still holds historical blocked status and has no resume operation. Do not
replace the objective or mark it complete on this local revision.
Scoped commit proof: gates/mcp/aaa43-beach-tufts-checkpoint/checkpoint-head-verified.json.
'''
history=H/'INVESTIGATION.md';assert not history.exists();history.write_bytes((H/'AUTHORING.md').read_bytes());(H/'AUTHORING.md').write_text(text)
(A/'README.md').write_text(text+'\n![Beach tufts at player distance](runtime-beach-tufts-review-1-contact_close.png)\n\n![Packaged lagoon](runtime-beach-tufts-review-1-bowl_waterline.png)\n')
for file in ('preservation.json','saved-manifest.json','package-reverified.json','launcher-selection.json','fresh-render-proof.json','ownership-released.json'):
 shutil.copy2(H/file,A/file)
for file in ('metrics.json','startup-contract.json','combat-startup.json','visual-review.json'):
 shutil.copy2(runtime/file,A/('packaged-'+file))
block=f'''**Current AAA43 / BeachTufts02 delivered, over AAA41 art and existing aerial combat.**
Retained art PROGRESS; NI-AAA unfinished. [Review and evidence](../audits/new-island/2026-09-20-beach-tufts/README.md).
283 beach tufts gain two shorter rotated scanned clumps. Five mesh bindings only;
all poses, materials/collision and all other 593-actor fields exact, including Guns.
1,162 plants/current wind, 4,606 upper grass, 1,855 dry/599 submerged stones, accepted
cliffs AND materials, jetty/home, water/depth/navigation preserved. 205 protected and
31 external files exact. No combat implementation included in this scoped art commit.
Source BeachTufts02 SHA256 {s['grass_source_sha256']}.
Full BeachStones01 master and 18 tree derivatives unchanged. Read
artifacts/islands/island_02/beach-tufts-v002/AUTHORING.md and saved-manifest.json.
20 LODs pass triangle/UV/normal fidelity; all 31,635 blade roots beneath sand.
Save 11688 / fresh 2064 verify map SHA256 {s['map_sha256']}.
BuiltData148e438f... exact. All GPU/build owners and MCP listeners released.
44 native motion frames retained; only 3/23/40 viewed. Close ABAB600-frame GPU medians
7.3125/7.11815/7.12235/7.07460 ms; no measurable increase or claimed speedup/VR acceptance.
Packaged 600-frame mono views: {timing}. Three actual images inspected.
Both launchers select **D:/SeaplaneVR-Builds/new-island-beach-tufts-1/archive/Windows**,
including delivered combat. Previous aerial-combat-1 archive preserved.
Package SHA256 {p['package_sha256']}. Full source/cook/archive checks pass after runtime;
player/gangway startup and 24-part airborne rival initialize. No played/firing/VR claim.
{len(e['entries'])} raw entries / {len(e['viewed_images'])} actually viewed images retained.
Scoped commit proof: gates/mcp/aaa43-beach-tufts-checkpoint/checkpoint-head-verified.json.

AAA42's six water controls and BeachTufts01 widening rejected/unassigned. No production
water change; do not repeat. First broad timing restore failed on no-op SetStaticMesh;
explicitly repaired and excluded, corrected close ABAB passes. Fine blade aliasing remains.
[Water investigation](../audits/new-island/2026-09-20-water-radiance/README.md).

**Next:** fresh integrated aerial/entrance/waterline/beach/foliage comparison against
the exact references, then fix the largest visible trees/beach/water gap. Do not default
to another grass tweak or rejected water control. Preserve current complete trees/wind,
beach grounding, accepted cliffs AND materials, combat and all navigation. Arch reflection,
fine grass aliasing, close foliage cost, integrated user/played and final VR evidence remain.
User resumed after combat release. Goal API still reports historical blocked and has
no resume operation; do not replace or complete the unfinished NI-AAA objective.

'''
path=R/'docs/goals/GAME-STATE.md';old=path.read_text();start=old.index('**Current AAA43');end=old.index('**Delivered AAA-41',start);old=old[:start]+block+old[end:]
old=old.replace('work resumed after combat release; AAA43 in progress.','work resumed after combat release; AAA43 delivered.')
start=old.index('**20 September combat delivered:**');end=old.index('Updated 2026-09-20.',start)
combat='''**20 September combat delivered:** twin forward guns on the stick trigger and an
airborne rival that patrols both islands and attacks on sight. The combat task passed
3 combat / 17 Journey tests, editor build, package integrity and startup checks;
controls/limits: [COMBAT](../COMBAT.md), evidence gates/combat/verification.json.
Its original aerial-combat-1 archive remains intact. The current AAA43 archive below
includes the same combat source/assets. Combat code is still unrelated uncommitted work,
preserved by exact hashes; the environment task has not claimed its implementation/tests.
Headset handling remains for physical playtest. All owners released.

'''
path.write_text(old[:start]+combat+old[end:])
path=R/'docs/goals/NEW-ISLAND-PROMPT.md';old=path.read_text();start=old.index('Current work:');end=old.index('```text',start)
intro='''Current delivered checkpoint: **AAA43 BeachTufts02**, over AAA41 BeachContactAO01,
BeachStones01, TreeBreeze02, Sediment03, accepted compact island and delivered aerial combat.
Read GAME-STATE and artifacts/islands/island_02/beach-tufts-v002/AUTHORING.md first.
283 existing beach tufts have fuller low growth; only five mesh bindings change.
Full island master remains BeachStones01. BeachTufts02 is a supplementary grass source;
all 18 current tree derivatives and combat code/assets remain exact. Saved/reopened/packaged.
Both launchers select new-island-beach-tufts-1; all art/build/runtime owners are closed.

Next: integrated aerial/entrance/waterline/beach/foliage comparison against the exact
references, then the largest visible trees/beach/water gap. Preserve accepted cliffs
AND materials, current complete trees/wind, beach grounding, combat and navigation.
AAA42 water controls and BeachTufts01 widening were rejected. Do not repeat them.
Fine grass aliasing, arch-water reflection appearance and close foliage cost remain open.
No final user/played/headset acceptance. The full NI-AAA goal remains unfinished.
The user resumed after combat release; the goal API's historical blocked flag cannot
be resumed with its exposed status-only API. Do not replace the goal or mark it complete.

'''
path.write_text(old[:start]+intro+old[end:])
water=H.with_name('water-radiance-v001')/'AUTHORING.md';old=water.read_text();end=old.index('# AAA-42 water radiance investigation')
water.write_text('''# AAA42 — completed rejected controls, 20 September

User resumed after combat release. Official editor 17836 ran six material controls,
restored the original water/map and closed cleanly. No retained production water change.
All six parent/instance pairs remain saved but unassigned. Read visual-review.json and
docs/audits/new-island/2026-09-20-water-radiance/README.md for the 11 actual reviewed images.
The subsequent AAA43 BeachTufts02 checkpoint is current; read GAME-STATE before continuing.
Do not repeat these controls or hide the legitimate sky-aperture reflection.
The following preparation/blocked checkpoints are historical, superseded by this resume.

'''+old[end:])
print('Wrote delivered AAA43 checkpoint and explicit continuation')
