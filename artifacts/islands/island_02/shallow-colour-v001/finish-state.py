from pathlib import Path
import json,hashlib
R=Path.cwd();H=R/'artifacts/islands/island_02/shallow-colour-v001'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
assert read(H/'preservation.json')['selected_new_package']
assert read(H/'production-manifest.json')['package_pending'] is False
assert read(H/'package-reverified.json')['result']=='CURRENT_ARCHIVE_SOURCE_COOK_REVERIFIED'
q=read(H/'production-manifest.json')
block="""**AAA132 — turquoise shallows DELIVERED; NI-AAA ACTIVE.**
H132=artifacts/islands/island_02/shallow-colour-v001. Read REVIEW.md.
Absorption01 changes effective SandAbsorbColor from(.015,.48,.34) to(.012,.445,.62)
on two copied instances in terrain slots1/3/4. Same parents and other overrides;
625world otherwise exact, including all geometry, sea waves, cliff caustics and home.
Initial BedSpectrum01/VolumeSpectrum01 attenuation studies ineffective/unassigned.
Water-hidden/terrain-hidden diagnostics restored.10native stills opened;41actual
moving shore frames over13.1s, first/middle/final opened; shore-preview.gif retained.
Native instructions2671/3172,357vertex,10/12samplers unchanged; no GPU delta claim.
Saved/reloaded world; fresh editor22796 verified hashes, graphs and override scope.
Map6e8354737dbfd7175dbb9d267e3da30b71f7a10467f4336db632e28127f986b2;
BuiltData148e438f unchanged. Rollback JourneyBeforeShallowColour pinsH131/f10f03fd.
Both launchers NOW D:/SeaplaneVR-Builds/new-island-shallow-colour-1/archive/Windows.
Previous ocean-waves-2 retained. Full source/cook/archive checks and653live required
assets pass. Initial checker incorrectly expected replaced old sand instance to cook;
old source still checked, current instances required from actual saved-world bindings.
Packaged shore_float/lagoon_overhead/waterline/home_water opened. Startup/player/
aircraft/ramp and24-part rival pass.600actual-pose frames each1600x900D3D11SM5.
GPUmedian/p95(ms): shore6.9432/7.04,overhead13.0918/13.1605,
lagoon10.1929/10.284,home12.6403/12.9515. Not stereo/90Hz or played journey acceptance.
Editors24308/22796,game17520,build4120 closed; listeners8000/9876 absent.
569pins,31external,19unrelated and prior checkpoints throughAAA131 preserved.
Scoped receipt: gates/mcp/aaa132-shallow-colour-checkpoint/head-verified.json.

NEXT: retain H132 and approved cliffs/caustics/trees/jetty. Green shallows addressed by
active absorption control; do not repeat weak irradiance-only or surface-only studies.
Review the near-jetty shoreline silhouette/reference relationship without encroaching
on the protected berth. Use current shore_float/shore_profile/jetty_bank views andH129
berth sweep evidence; do not repeat rejected bulk lifts or triangle-warp edits.
NI-AAA-PERF-AERIAL131 remains open; native/playable arrival/berthing/stereo and final
user AAA review still required. Full goal remains active, not blocked or complete.

"""
p=R/'docs/goals/GAME-STATE.md';s=p.read_text(encoding='utf-8');a=s.index('**AAA132');b=s.index('**AAA131',a);p.write_bytes((s[:a]+block+s[b:]).encode())
(R/'docs/goals/NEW-ISLAND-PROMPT.md').write_bytes(('# Resume NI-AAA\nRead CLAUDE.md, goal and GAME-STATE.\n\n'+block.rstrip()+'\n').encode())
p=H/'REVIEW.md';s=p.read_text(encoding='utf-8');s=s.replace('Production manifest is\npackage_pending until the new archive passes review and launcher selection.','Production manifest now records the verified new archive and package_pending=false.')
s+='\nBoth launcher selectors now use new-island-shallow-colour-1. Previous archive retained;\nfull source/cook/archive and preservation checks pass. Full NI-AAA remains active.\n';p.write_text(s,encoding='utf-8')
print('Final delivery state recorded')
