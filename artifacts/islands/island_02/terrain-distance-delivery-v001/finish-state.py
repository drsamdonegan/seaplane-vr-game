"""Publish the verified delivery checkpoint after package and launcher selection."""
from pathlib import Path
import json,subprocess
H=Path(__file__).parent;R=H.parents[3]
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
assert read(H/'launcher-selection.json')['result']=='CURRENT_INTEGRATED_BUILD_SELECTED'
assert read(H/'preservation.json')['selected_new_package']
assert read(H/'runtime-visual-review.json')['decision']=='retain_working_revision'
owners=subprocess.check_output(['pwsh','-NoProfile','-Command',"$p=@(Get-Process -ErrorAction SilentlyContinue | Where-Object {$_.ProcessName -match '^(UnrealEditor|Blender|SeaplaneVR|UnrealBuildTool)'}); $l=@(Get-NetTCPConnection -State Listen -LocalPort 8000,9876 -ErrorAction SilentlyContinue); if($p.Count -or $l.Count){throw 'Owner remains'}; 'OWNERS_RELEASED'"],text=True).strip();assert owners=='OWNERS_RELEASED'
(H/'owners-released.json').write_text(json.dumps(dict(result=owners,editors=[21272,7012],build=11772,game=read(H/'runtime-launch.json')['pid'],listeners_absent=[8000,9876]),indent=2)+'\n')
saved=read(H/'production-manifest.json');metrics=read(H/'runtime-metrics.json');lines=[]
for v in metrics['views']:
 m=v['statistics']['GPUTime'];lines.append(f"{v['view']['name']} {m['median']:.4f}/{m['p95']:.4f}")
timing='; '.join(lines)
block=f'''**AAA136 — terrain distance detail DELIVERED; NI-AAA ACTIVE.**
H136=artifacts/islands/island_02/terrain-distance-delivery-v001; read REVIEW.md.
Previous turn PROGRESS: AAA135 qualified the render-only terrain copy.
Saved625world uses TerrainDistance01 with3028866/1514432/757216 render triangles.
LOD0/collision exact original,5effective materials/every other world property preserved.
Map{saved['map_sha256']}; BuiltData148e438f unchanged.
Original source dbe13ab8 unchanged; rollback JourneyBeforeTerrainDistance pins6e835473.
Arch/offshore/turning10sweeps and4644berth sweeps clear with positive controls.
Saved/reopened and fresh7012 verified world, materials, package hashes and mesh facts.
First missing shore screenshot retained; completed task inspected, replacement opened.
Engine debug-view CustomDepthWorldUnits SM5 warning recorded; normal lit views rendered.
Fresh package/source/cook/archive and current direct dependency checks passed.
Six actual1600x900D3D11SM5 packaged images opened and600pose-verified frames perview.
GPUmedian/p95(ms): {timing}.
Separate-run comparison is scoped; AAA135 ABA editor benefit4.214% remains its own proof.
Both launchers now D:/SeaplaneVR-Builds/new-island-terrain-distance-1/archive/Windows.
Prior shallow-colour-1 archive retained; caustics, water, trees, jetty, boulders and home intact.
All owned editors/build/game closed; listeners8000/9876 absent. Preservation exact.
NEXT address remaining NI-AAA-PERF-AERIAL131 canopy cost using AAA134 evidence.
Inspect leaf-silhouette/crown distance decisions before a versioned far-canopy trial;
preserve accepted nearby trees, varied silhouette, shadowing and wind. Do not blindly
reenable previously rejected low LODs or hide canopy/shadows for a performance claim.
Final played arrival/berthing, stereo90Hz and user AAA quality review remain open.
Scoped receipt: gates/mcp/aaa136-terrain-distance-checkpoint/head-verified.json.

'''
p=R/'docs/goals/GAME-STATE.md';s=p.read_text(encoding='utf-8');i=s.index('**AAA136');j=s.index('**AAA135',i);p.write_bytes((s[:i]+block+s[j:]).encode());(R/'docs/goals/NEW-ISLAND-PROMPT.md').write_bytes(('# Resume NI-AAA\nRead CLAUDE.md, goal and GAME-STATE.\n\n'+block.rstrip()+'\n').encode())
p=H/'REVIEW.md';s=p.read_text(encoding='utf-8');s=s.replace('Packaging and runtime review are pending.','Packaging, source/cook/archive verification and six-view runtime review passed. Both\nlaunchers select the new terrain-distance-1 archive; shallow-colour-1 remains intact.\n\nGPU median/p95 milliseconds: '+timing+'. These are fixed mono cameras, not stereo90Hz\nor flown arrival. See package-timing-comparison.json for matched separate-run differences.');p.write_text(s,encoding='utf-8')
print('Verified delivery and continuation recorded.')
