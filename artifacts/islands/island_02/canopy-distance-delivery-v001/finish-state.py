"""Publish only verified canopy delivery; keep the wider NI-AAA goal open."""
from pathlib import Path
import json,subprocess
H=Path(__file__).parent;R=H.parents[3]
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
assert read(H/'launcher-selection.json')['result']=='CURRENT_INTEGRATED_BUILD_SELECTED'
assert read(H/'preservation.json')['selected_new_package']
assert read(H/'runtime-visual-review.json')['decision']=='retain_working_revision'
owners=subprocess.check_output(['pwsh','-NoProfile','-Command',"$p=@(Get-Process -ErrorAction SilentlyContinue | Where-Object {$_.ProcessName -match '^(UnrealEditor|Blender|SeaplaneVR|UnrealBuildTool)'}); $l=@(Get-NetTCPConnection -State Listen -LocalPort 8000,9876 -ErrorAction SilentlyContinue); if($p.Count -or $l.Count){throw 'Owner remains'}; 'OWNERS_RELEASED'"],text=True).strip();assert owners=='OWNERS_RELEASED'
build=read(R/'gates/journey-package/build-new-island-canopy-distance-1/build-process.json')
(H/'owners-released.json').write_text(json.dumps(dict(result=owners,editors=[25220,25512],build=build['pid'],game=read(H/'runtime-launch.json')['pid'],listeners_absent=[8000,9876]),indent=2)+'\n')
saved=read(H/'production-manifest.json');metrics=read(H/'runtime-metrics.json');lines=[]
for v in metrics['views']:
 m=v['statistics']['GPUTime'];lines.append(f"{v['view']['name']} {m['median']:.4f}/{m['p95']:.4f}")
timing='; '.join(lines)
block=f'''**AAA138 — canopy integration DELIVERED; NI-AAA ACTIVE.**
H138=artifacts/islands/island_02/canopy-distance-delivery-v001; read REVIEW.md.
Previous turn PROGRESS: AAA137 qualified18 WoodLite01 copied meshes.
Only18 HISM mesh bindings changed for748 mature trees. Original near geometry,
leaf/twig buffers, placements, materials/wind, shadows and NoCollision remain exact.
Every other property of the625actor world matches the previous canonical world.
Map{saved['map_sha256']}; BuiltData148e438f unchanged.
Rollback JourneyBeforeCanopyDistance pins541c4605; original source dbe13ab8 unchanged.
10 arch/offshore/turning sweeps clear with positive controls; no colliding geometry
changed. AAA136 berth sweep proof retained, not rerun or claimed as played arrival.
Saved/reopened and fresh25512 verified complete world and all23 selected packages.
Crown/overhead/fresh whole-island views opened. Fresh package/source/cook/archive
and direct dependency checks passed; all8 actual1600x900D3D11SM5 packaged views opened.
600pose-verified frames perview. GPUmedian/p95(ms): {timing}.
Separate-run timing comparison is scoped; AAA137 editor ABA/BAB evidence is separate.
Close canopy19.9659ms GPU median remains a cost issue; no earlier packaged baseline
for this added view. Original close geometry is exact. Do not claim stereo90Hz pass.
Both launchers select D:/SeaplaneVR-Builds/new-island-canopy-distance-1/archive/Windows.
Prior terrain-distance-1 archive retained. Caustics, water, jetty, boulders and home intact.
All owned editors/build/game closed; listeners8000/9876 absent.19unrelated/31external
files preserved. Fresh affected/source audit linked to retained historical audit.
NEXT review the integrated environment in a played offshore arrival, arch taxi and
berth sequence; verify visual continuity in motion and preserve all current art.
Do not restart tiny optimization trials without a measured remaining cost/quality issue.
Physical stereo90Hz and final user AAA quality review remain open; no whole-goal pass.
Scoped receipt: gates/mcp/aaa138-canopy-distance-checkpoint/head-verified.json.

'''
p=R/'docs/goals/GAME-STATE.md';s=p.read_text(encoding='utf-8');i=s.index('**AAA138');j=s.index('**AAA137',i);p.write_bytes((s[:i]+block+s[j:]).encode());(R/'docs/goals/NEW-ISLAND-PROMPT.md').write_bytes(('# Resume NI-AAA\nRead CLAUDE.md, goal and GAME-STATE.\n\n'+block.rstrip()+'\n').encode())
p=H/'REVIEW.md';s=p.read_text(encoding='utf-8');s=s.replace('Fresh editor and current package/review pending. No new launcher selection yet.','Fresh25512 independently verified the saved world and all23 selected packages. The current package, source/cook/archive checks and eight-view runtime review passed. Both launchers select new-island-canopy-distance-1; terrain-distance-1 remains intact.');s+='\nGPU median/p95 milliseconds: '+timing+'. Fixed mono cameras, not stereo90Hz or flown arrival. See package-timing-comparison.json for matched separate-run differences and visual-findings.json for limitations.\n';p.write_text(s,encoding='utf-8')
print('Verified delivery and continuation recorded.')
