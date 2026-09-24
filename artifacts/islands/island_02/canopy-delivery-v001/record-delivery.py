from pathlib import Path
import json,subprocess
H=Path(__file__).parent;R=H.parents[3];A=R/'docs/audits/new-island/2026-09-21-canopy-delivery';runtime=R/'gates/journey-package/runtime-canopy-review-1'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
assert read(H/'launcher-selection.json')['result']=='CURRENT_REVIEW_BUILD_SELECTED'
assert read(H/'preservation.json')['result']=='WATER_DELIVERY_PRESERVATION_PASS'
assert not subprocess.check_output(['powershell','-NoProfile','-Command',"Get-Process | Where-Object { $_.ProcessName -match '^(UnrealEditor|Blender|SeaplaneVR|UnrealBuildTool)' } | Select-Object -ExpandProperty Id"],text=True).strip()
(H/'ownership-released.json').write_text(json.dumps(dict(result='ALL_OWNERS_RELEASED',native=[12704,25596],package=read(R/'gates/journey-package/build-new-island-canopy-1/build-process.json')['pid'],runtime=read(runtime/'launch.json')['pid'],whole_goal_accepted=False),indent=2)+'\n')
s=read(H/'saved-manifest.json');p=read(H/'package-reverified.json');metrics=read(runtime/'metrics.json');e=read(A/'evidence-manifest.json');pins=read(H/'protected-before.json')
times='; '.join(x['view']['name']+' '+str(round(x['statistics']['GPUTime']['median'],4))+'ms' for x in metrics['views'])
block=f'''**Delivered AAA66 — denser rooted woodland and improved distant foliage.**
175 rooted additions in six groups plus18MidHold01 mesh bindings now in production;
1,337plants/594actors. All1,162original plant transforms and other recorded actor values
exact. Root source03 and existing geometry/materials preserved. Scope proof normalizes
only transient Unreal struct addresses; no lighting changes. Saved12704/fresh25596
verified exact reviewed world and40trial package hashes. Map{s['map_sha256']};
BuiltData148e438f… unchanged. AAA63 rollback map and previous archive retained.
{len(set(x['path'] for x in pins))}unique protected files/{len(pins)}pin rows/31external files exact.
Before/after approach62/59frames retained;4/9actually inspected. Distant dots improve,
but candidate056/057 STILL show brief near-crown dither, clearing058. Hard close leaf
edges also remain: NI-V56-CANOPY-01 OPEN; no all-frame or final AAA acceptance.
Both launchers select **D:/SeaplaneVR-Builds/new-island-canopy-1/archive/Windows**.
Package SHA{p['package_sha256']}; full current source/cook/archive, island dependencies,
normal player/aircraft/gangway and rival startup verified. Seven packaged views inspected;
600frames/view: {times}. These are1600x900mono D3D11 SM5 diagnostic cameras,
not flown/taxied/played/headset/90Hz proof. Against the previous package at identical
cameras, GPU medians rise +1.30145ms aerial, +1.1162ms arch, +.5289ms inner and
+.4183ms jetty; home differs -.0328ms. Sequential runs, not ABAB or isolated attribution.
This measured cost remains part of the open performance work; see timing-comparison.json.
{len(e['entries'])}raw records/{len(e['viewed_images'])}actually viewed images retained. All owners released.
Read canopy-delivery-v001/AUTHORING.md and
[review/evidence](../audits/new-island/2026-09-21-canopy-delivery/README.md).
**Next:** refine connected seabed shelf NI-V56-BED-01 and remaining close foliage
transition/leaf edges using current delivered views; preserve accepted cliffs,18.5m jetty,
entrance water, rooted placements and normal controls. Played arrival/turning/escape,
broader performance and user visual review remain required. NI-AAA ACTIVE; PROGRESS.

'''
state=R/'docs/goals/GAME-STATE.md';t=state.read_text();a=t.index('**AAA66 in progress');z=t.index('**AAA65 historical',a);t=t[:a]+block+t[z:];t=t.replace('Priority: NI-AAA; AAA65 foliage transition trial retained; scoped delivery next.','Priority: NI-AAA; AAA66 rooted woodland delivered; seabed and close foliage next.').replace('The current AAA63 archive below','The current AAA66 archive below');state.write_text(t)
(R/'docs/goals/NEW-ISLAND-PROMPT.md').write_text('# Resume NI-AAA\nRead CLAUDE.md, NEW-ISLAND-AAA-GOAL.md and top NEW-ISLAND block in GAME-STATE.\n\n'+block+'Do not replay APPLY/SAVE or halve the jetty. Official serial Unreal MCP and Blender MCP, one GPU owner. Preserve unrelated combat work. Source03/AAA65 trial remain rollback; LOAD_SAVED uses production.\n')
with (H/'AUTHORING.md').open('a') as f:f.write('\n## Delivered checkpoint\n\n'+block)
(A/'README.md').write_text('# Rooted woodland — playable delivery\n\nThe canopy fills more of the upper island and keeps higher-detail distant crowns. The accepted limestone, water, beach and short barrel jetty are retained.\n\n![Packaged wooded rim](runtime-canopy-review-1-aerial.png)\n\n![Packaged canopy detail](runtime-canopy-review-1-canopy_detail.png)\n\nThe near-crown dither is explicitly still open: candidate motion056/057 show a brief dotted edge that clears058. The source/native placements and root adjustments are exact; no perfect-transition claim is made.\n\n'+block)
print('AAA66 delivery recorded; full NI-AAA remains active')
