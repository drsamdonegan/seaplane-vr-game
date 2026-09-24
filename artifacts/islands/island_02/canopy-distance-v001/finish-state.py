from pathlib import Path
import json,subprocess,hashlib
R=Path.cwd();H=R/'artifacts/islands/island_02/canopy-distance-v001'
def write(p,v):p.write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8',newline='\n')
# Correct the analysis label/denominator for the reversed fresh run; retain raw phase receipts.
p=H/'summarize-cost.py';s=p.read_text();s=s.replace("result='CANOPY_DISTANCE_MONO_ABA_COST_RECORDED'", "result='CANOPY_DISTANCE_MONO_COMPARISON_RECORDED',phase_order=[x['phase'] for x in rows]");s=s.replace("]/a*100,scope=", "]/statistics.mean(rows[i]['metrics']['GPUTime']['median'] for i in (0,2))*100,scope=");p.write_text(s,encoding='utf-8',newline='\n')
subprocess.run(['python',str(p)],check=True,stdout=subprocess.DEVNULL);subprocess.run(['python',str(p),'aaa137-overhead-timing-2'],check=True,stdout=subprocess.DEVNULL)
owner=subprocess.check_output(['pwsh','-NoProfile','-Command',"$taskOwners=@(Get-Process UnrealEditor,blender,SeaplaneVR -ErrorAction SilentlyContinue); $taskListeners=@(Get-NetTCPConnection -State Listen -LocalPort 8000,9876 -ErrorAction SilentlyContinue); if($taskOwners.Count -or $taskListeners.Count){throw 'Owner remains'}; 'OWNERS_RELEASED'"],text=True).strip();assert owner=='OWNERS_RELEASED'
write(H/'owners-released.json',dict(result=owner,editor_pids=[26228,984],listeners_absent=[8000,9876],production_changed=False,editor_preferences_save_failure='shutdown-storage-incident.json'))
block='''**AAA137 — canopy distance trial QUALIFIED, NOT INTEGRATED; NI-AAA ACTIVE.**
H137=artifacts/islands/island_02/canopy-distance-v001; read REVIEW.md/DECISIONS.md.
Previous turn PROGRESS: AAA136 terrain distance detail delivered.
18 saved WoodLite01 copies cover748 mature trees; heldLOD1 9891->8116 triangles.
All originalLOD0 and leaf/twig buffers exact; materials/collision/final bounds exact;
[1,.3,0,0] screens unchanged, no added distant transition, plants/shadows/wind retained.
Fresh editor984 reloaded all18 packages and verified all4 render buffers and metadata.
Failed overlay/bounds/struct-alias attempts retained; final comparison not weakened.
3 matched static pairs plus fresh overhead opened. 36+36 actual moving frames captured;
000/010/020/035 opened per run, intermediate poses differ slightly. Existing transient
near-transition dotted patches visible in both; no exhaustive/stereo motion approval.
ABA GPUmedian original12.673475/candidate12.3073ms (-2.889%, drift.520%). Fresh BAB
original12.8162/candidate12.36375ms (-3.530%). GPU p95 variable; not90Hz/stereo pass.
Fresh phase scene/mesh assignments checked after warmup. RHI primitive counts unchanged;
local engine D3D11 indirect draws increment draws only, so this is not full foliage count.
Do not claim measured triangle savings from CSV. Prepared mesh geometry reduction exact.
Original625world/map541c4605 and both terrain-distance-1 launchers unchanged.
Full prior preservation audit and scoped post-check pass;19unrelated/31external retained.
Editors26228/984 closed, listeners8000/9876 absent. Global EditorSettings.ini save failed
on shutdown when C: became full; project assets already fresh-verified. Recovered1.51GB
by checksum-copying14 repository blender files to D:/SeaplaneVR-Authoring/workspace-storage/
blender-aaa137 and preserving original R/blender path by junction. No content changed.
Global preference-save repair is not claimed; incident/offload receipts retained.
NEXT integrate only18 qualified copied mesh assignments with exact instance/override
preservation, save/reopen/fresh world audit, current package and matched packaged
canopy/lagoon/approach visuals and GPU checks before switching launchers.
Original authored/source assets retained; do not regenerate copies or rerun failed bounds.
Played arrival/berth, stereo90Hz and final user AAA quality review remain open.
Scoped receipt: gates/mcp/aaa137-canopy-distance-checkpoint/head-verified.json.

'''
p=R/'docs/goals/GAME-STATE.md';s=p.read_text(encoding='utf-8');i=s.index('**AAA137');j=s.index('**AAA136',i);p.write_text(s[:i]+block+s[j:],encoding='utf-8',newline='\n');(R/'docs/goals/NEW-ISLAND-PROMPT.md').write_text('# Resume NI-AAA\nRead CLAUDE.md, goal and GAME-STATE.\n\n'+block.rstrip()+'\n',encoding='utf-8',newline='\n')
p=R/'.gitattributes';s=p.read_text(encoding='utf-8');rule='artifacts/islands/island_02/canopy-distance-v001/** -text whitespace=cr-at-eol';assert rule not in s;s=s.rstrip()+'\n\n'+rule+'\nartifacts/islands/island_02/canopy-distance-v001/*.png filter=lfs diff=lfs merge=lfs -text\n';p.write_text(s,encoding='utf-8',newline='\n')
p=H/'REVIEW.md';s=p.read_text()+'\nStorage incident: editor984 could not flush global EditorSettings.ini during shutdown because C: was full. All project assets had already saved/reloaded exactly. Recovered1.51GB by offloading14 unchanged repository Blender files with before/copy/junction SHA256 checks. Original workspace path remains a junction to D. Preference save failure is recorded, not misreported as repaired. Both editors/listeners closed.\n';p.write_text(s,encoding='utf-8',newline='\n')
print('Current checkpoint and resume state recorded; owners released')
