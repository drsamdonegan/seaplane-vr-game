"""Retain read-only final-view evidence and preserve the current playable delivery."""
from pathlib import Path
import json,hashlib,subprocess,shutil
H=Path(__file__).parent;R=H.parents[3];run=R/'gates/journey-package/runtime-final-views-review-1'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
b=read(H/'baseline.json');assert read(run/'result.json')['result']=='PACKAGED_CAMERA_CAPTURE_PASS'
assert read(run/'metrics.json')['result']=='PACKAGED_FIXED_CAMERA_METRICS_VERIFIED'
assert read(run/'startup-contract.json')['result']=='PASS';assert read(H/'findings.json')['all_four_views_opened']
files=[]
for p in sorted(run.rglob('*')):
 if p.is_file():files.append(dict(path=str(p),sha256=sha(p),bytes=p.stat().st_size))
for name in ('offshore_approach','landing_final_proxy','jetty_float_height','beach_to_water'):
 shutil.copyfile(run/(name+'.png'),H/(name+'.png'))
for name in ('result.json','review-plan.json','metrics.json','startup-contract.json','launch.json'):
 shutil.copyfile(run/name,H/('runtime-'+name))
(H/'raw-evidence.json').write_text(json.dumps(dict(result='CURRENT_RUNTIME_EVIDENCE_RETAINED',files=files),indent=2)+'\n')
for name,digest in b['unrelated'].items():assert sha(R/name)==digest
for row in b['external_files']:assert sha(R/row['path'])==row['sha256']
for row in b['selectors']:assert sha(Path(row['config']))==row['after_sha256']
saved=b['saved'];assert sha(R/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap')==saved['map_sha256']
assert sha(R/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1_BuiltData.uasset')==saved['built_data_sha256']
for name,digest in saved['packages'].items():assert sha(R/name)==digest
assert sha(Path(saved['package']))==saved['package_sha256']
owners=subprocess.check_output(['pwsh','-NoProfile','-Command',"$p=@(Get-Process -ErrorAction SilentlyContinue | Where-Object {$_.ProcessName -match '^(UnrealEditor|Blender|SeaplaneVR|UnrealBuildTool)'}); if($p.Count){throw 'GPU owner remains'}; 'OWNERS_RELEASED'"],text=True).strip();assert owners=='OWNERS_RELEASED'
(H/'preservation.json').write_text(json.dumps(dict(result='READ_ONLY_REVIEW_PRESERVATION_PASS',map=saved['map_sha256'],selected_packages=23,unrelated=19,external=31,selectors_exact=2,prior_archive_verification=b['prior_full_package_check'],prior_archive_verification_sha256=b['prior_full_package_check_sha256'],scope='Fresh affected map/BuiltData/packages, unrelated/external and selectors verified. Previous full source/cook/archive audit linked; not rerun.',owners=owners,whole_goal_accepted=False),indent=2)+'\n')
block='''**AAA139 — additional packaged views reviewed; shoreline defect remains; NI-AAA ACTIVE.**
H139=artifacts/islands/island_02/final-review-v001; read findings.json and COVERAGE.md.
Previous turn PROGRESS: AAA138 delivered canopy-distance-1. Current package retained.
Four actual1600x900D3D11SM5 views opened: offshore_approach, landing_final_proxy,
jetty_float_height and beach_to_water;600actual pose-verified frames each. Runtime14796
exited0, startup contract PASS. Landing framing is not a genuine cockpit/played final.
Beach-back exposes NI-AAA-SHORE-TRANSITION139: angular submerged shelf/colour boundary
beside the jetty. Root cause unproven. Distinct from NI-V56-BED-01 arch support edge.
AAA133 narrow shoulder lowering failed to remove the broad transition; do not repeat.
NEXT at this exact camera compare original, water-hidden and neutral-bed render;
inspect material/depth/surface-normal boundaries before any source deformation.
Restore complete world and preserve berth depth/geometry/route on any accepted change.
Beach-back GPUmedian/p95/max11.6992/11.8599/66.2272ms; frame max89.1102ms. Spike
not diagnosed; no clean pacing or stereo90Hz pass. Other timing retained in runtime-metrics.
Current map d4d8b1da, all23selected packages,19unrelated/31external and both launchers
exact; prior full package verification linked. No scene/source/control/launcher edits.
All owned GPU processes released. Both launchers remain canopy-distance-1.
User asked for final visuals/current played route feedback; no reply yet. AAA117 normal
resume refusal remains unisolated; do not repeat identical attempts without new evidence.
REVIEW-GUIDE.md gives the short normal route; COVERAGE.md preserves every AAA01..08
and final acceptance gap. Current moving approach/taxi/orbit, genuine cockpit final,
played arrival/berth/escape, stereo metrics and final user visual acceptance remain open.
Close forest exploration is outside this goal; avoid further tiny trunk optimization.
Scoped receipt: gates/mcp/aaa139-final-review-checkpoint/head-verified.json.

'''
p=R/'docs/goals/GAME-STATE.md';s=p.read_text(encoding='utf-8');i=s.index('**AAA139');j=s.index('**AAA138',i);p.write_bytes((s[:i]+block+s[j:]).encode());(R/'docs/goals/NEW-ISLAND-PROMPT.md').write_bytes(('# Resume NI-AAA\nRead CLAUDE.md, goal and GAME-STATE.\n\n'+block.rstrip()+'\n').encode())
print('Additional views and priority defect retained; current delivery unchanged.')
