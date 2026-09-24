from pathlib import Path
import json,subprocess
H=Path(__file__).parent;R=H.parents[3];A=R/'docs/audits/new-island/2026-09-21-entrance-delivery';runtime=R/'gates/journey-package/runtime-water-mouth-review-1'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
assert read(H/'launcher-selection.json')['result']=='CURRENT_REVIEW_BUILD_SELECTED'
assert read(H/'preservation.json')['result']=='WATER_DELIVERY_PRESERVATION_PASS'
assert not subprocess.check_output(['powershell','-NoProfile','-Command',"Get-Process | Where-Object { $_.ProcessName -match '^(UnrealEditor|Blender|SeaplaneVR|UnrealBuildTool)' } | Select-Object -ExpandProperty Id"],text=True).strip()
(H/'ownership-released.json').write_text(json.dumps(dict(result='ALL_OWNERS_RELEASED',native=[25128,8764],package=read(R/'gates/journey-package/build-new-island-water-mouth-1/build-process.json')['pid'],runtime=read(runtime/'launch.json')['pid'],whole_goal_accepted=False),indent=2))
s=read(H/'saved-manifest.json');p=read(H/'package-reverified.json');metrics=read(runtime/'metrics.json');e=read(A/'evidence-manifest.json')
times='; '.join(x['view']['name']+' '+str(round(x['statistics']['GPUTime']['median'],4))+'ms' for x in metrics['views'])
block=f'''**Delivered AAA63 — smoother lagoon entrance water and actual submerged apron.**
Retained MouthBlend02 plus64,000triangle EntranceApron01 now in the playable map.594actors;
all prior593actor fields exact except the intended sea material binding.51complex apron
collision probes match source within.000177cm; not full swept-volume or played-taxi proof.
Native25128 saved; fresh8764 verified exact saved world, material graph/parents and mesh,
then closed. Map{s['map_sha256']}; BuiltData148e438f… unchanged. AAA58 map rollback and
previous archive retained.369protected files and31external files exact, including combat.
Twelve Environment asset folders physically relocated to D, byte-exact, same logical paths.
Both launchers select **D:/SeaplaneVR-Builds/new-island-water-mouth-1/archive/Windows**.
Package SHA{p['package_sha256']}; source/cook/archive, island dependencies, player/aircraft/
gangway and rival startup verified.8packaged1600x900mono views inspected;600frames/view:
{times}. These are diagnostic cameras, not flight/stereo/90Hz or final AAA acceptance.
{len(e['entries'])}raw receipts and{len(e['viewed_images'])}actually inspected images retained;
all owners released. Read entrance-delivery-v001/AUTHORING.md and
[review/evidence](../audits/new-island/2026-09-21-entrance-delivery/README.md).

**Next:** continue NI-V56-CANOPY-01 upper-slope coverage/dotted foliage edges and
NI-V56-BED-01 connected seabed structure (overhead shelf edge still present). Preserve
accepted cliffs, short rickety jetty and delivered entrance improvement. Final played
arrival/turning/escape, broader performance and user visual review remain open. NI-AAA active.

'''
state=R/'docs/goals/GAME-STATE.md';t=state.read_text();a=t.index('**AAA63 in progress:');z=t.index('**AAA62 checkpoint',a);t=t[:a]+block+t[z:];t=t.replace('Priority: NI-AAA; AAA62 entrance blend retained for delivery; AAA58 remains delivered.','Priority: NI-AAA; AAA63 entrance water delivered; canopy and seabed next.').replace('The current AAA58 archive below','The current AAA63 archive below');state.write_text(t)
(R/'docs/goals/NEW-ISLAND-PROMPT.md').write_text('# Resume NI-AAA\nRead CLAUDE.md, NEW-ISLAND-AAA-GOAL.md and top NEW-ISLAND block in GAME-STATE.\n\n'+block+'AAA54 jetty remains18.5m; do not halve again. Use serial official Unreal MCP and official Blender MCP, one GPU owner. Preserve unrelated work.\n')
(H/'AUTHORING.md').write_text('# AAA63 delivered entrance water\n\n'+block+'Source: prior committed AAA61 EntranceApron01 and AAA62 MouthBlend02, no new art variants. Full shader scope and comparison history live in those folders. Setup runs once; do not replay SAVE against existing production map. Native LOAD_SAVED validates saved world. Build-owned preserves previous archives. The rollback map remains local, with original version also available in parent Git history.\n')
(A/'README.md').write_text('# Smoother lagoon entrance — playable delivery\n\nThe new build includes the graded submerged entrance and smoother water transition beneath the arch. The accepted cliffs, trees, beach and shortened rickety jetty are retained.\n\n![Packaged lagoon exit](runtime-water-mouth-review-1-exit.png)\n\n![Packaged lagoon](runtime-water-mouth-review-1-inner.png)\n\n![Packaged jetty](runtime-water-mouth-review-1-jetty_shore.png)\n\n'+block)
print('Delivery recorded; full NI-AAA remains active')
