"""Preserve a verified source candidate and its exact native handoff."""
from pathlib import Path
import hashlib,json,subprocess,shutil
H=Path(__file__).parent;R=H.parents[3];G=R/'gates/mcp/aaa141-shore-grade-source-1'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(p,v):p.write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8')
b=read(H/'baseline.json');source=read(H/'source-manifest.json');export=read(H/'export-manifest.json');atlas=read(H/'atlas-manifest.json')
assert source['result']=='SHORE_GRADE_SOURCE_SAVED_REOPENED' and source['clean']
assert sha(Path(source['source']))==source['sha256']==export['source_sha256']==atlas['source_sha256']
assert sha(Path(export['fbx']))==export['fbx_sha256']
assert sha(H/'native-expectations.npz')==export['expectations_sha256']
assert sha(H/'expected-colors.npz')==export['colors_sha256']
assert sha(H/'T_ShoreGrade01_Bathymetry.png')==atlas['image_sha256']
assert sha(H/'depth-atlas.npz')==atlas['arrays_sha256']
assert read(H/'invariants.json')['proposal_sha256']==source['proposal_sha256']==sha(H/'proposal.npz')
assert read(H/'source-closed.json')['clean']
for p,h in b['unrelated'].items():assert sha(R/p)==h,p
for row in b['external_files']:assert sha(R/row['path'])==row['sha256'],row['path']
for row in b['selectors']:assert sha(Path(row['config']))==row['after_sha256']
s=b['saved']
for name,key in [('L_IslandJourney_V1.umap','map_sha256'),('L_IslandJourney_V1_BuiltData.uasset','built_data_sha256')]:assert sha(R/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps'/name)==s[key]
for p,h in s['packages'].items():assert sha(R/p)==h,p
assert sha(Path(s['package']))==s['package_sha256']
assert sha(Path(s['source']['source']))==s['source']['sha256']
assert sha(Path(b['prior_full_package_check']))==b['prior_full_package_check_sha256']
owners=subprocess.check_output(['pwsh','-NoProfile','-Command',"$p=@(Get-Process -ErrorAction SilentlyContinue | Where-Object {$_.ProcessName -match '^(UnrealEditor|Blender|SeaplaneVR|UnrealBuildTool)'}); if($p.Count){throw 'GPU owner remains'}; $l=@(Get-NetTCPConnection -State Listen -ErrorAction SilentlyContinue | Where-Object {$_.LocalPort -in 8000,9876}); if($l.Count){throw 'Listener remains'}; 'OWNERS_RELEASED'"],text=True).strip();assert owners=='OWNERS_RELEASED'
files=[]
for p in sorted(G.iterdir()):
    if p.is_file():
        dest=H/('mcp-'+p.name);shutil.copyfile(p,dest);files.append(dict(source=str(p),retained=dest.name,sha256=sha(p)))
write(H/'raw-evidence.json',dict(result='SOURCE_MCP_EVIDENCE_RETAINED',files=files))
write(H/'preservation.json',dict(result='SOURCE_CANDIDATE_PRESERVATION_PASS',current_map=s['map_sha256'],current_source=s['source']['sha256'],candidate_source=source['sha256'],selected_packages=23,unrelated=19,external=31,selectors_exact=2,owners=owners,prior_full_package_check=b['prior_full_package_check'],scope='Fresh current source/map/BuiltData/selected packages/package receipt, candidate bundle and unrelated/external/selectors checked. Prior full archive audit linked, not rerun.',native_promoted=False,whole_goal_accepted=False))
block='''**AAA141 — broad seabed grade SOURCE SAVED; native trial pending; NI-AAA ACTIVE.**
H141=artifacts/islands/island_02/shore-grade-v001; read REVIEW.md.
Previous turn PROGRESS: AAA140 isolated the deep-bank transition. Current turn
PROGRESS: separate source bbca346d and FBX5e5a2d09 saved/reopened/exported by
official Blender MCP. Eight matched neutral source views opened across two studies.
Broader grade rounds shelf shoulder; coarse first study refined before final fairing.
Candidate1522787verts/3045530triangles;8332addedverts/16664addedtriangles.
2970705outside triangles UV/material/normal exact;6054protected objects exact.
Lower-only up to3m; dry vertices fixed.392of2454stones reseated max2.061m;
mesh/XY/rotation/scale exact, other props retain support.16050whole berth sediment
triangles below-3.1205m versus required-3.001m. Source bound, not played/native proof.
Refinement initial midpoint-boundary nonconvergence retained; corrected endpoint
selection converged in5passes. One profile point outside selected sediment recorded.
Matching optical atlas prepared:24197changed geometry pixels, maxdepthchange299.976cm;
unchanged raw pixels exact. Current pre-edit atlas error below0.00075cm.
Blender9760 closed cleanly; listeners absent. No Unreal/source-original/package/
launcher changes. Currentmapd4d8b1da,23packages,19unrelated/31external and2selectors exact.
NEXT serial Unreal inspect/import/render fidelity, stone instance height mapping and
versioned water atlas using CURRENT OceanWave M_SeaGroups02/MI_SeaGroups02; preserve
wave/colour/caustic graph. Compare exact beach-back plus overhead/jetty/waterline.
Restore canonical map unless actual visual review accepts candidate. Preserve current
terrain distance LOD benefit and validate affected collision/berth, saves/reopen and
package/motion/performance before delivery. Do not rerun existing author/export files.
Current playable remains canopy-distance-1 with flowing cliff light. Final user art
acceptance, played arrival/berth and stereo performance remain open.

'''
p=R/'docs/goals/GAME-STATE.md';t=p.read_text(encoding='utf-8');a=t.index('**AAA141');z=t.index('**AAA140',a);p.write_bytes((t[:a]+block+t[z:]).encode())
(R/'docs/goals/NEW-ISLAND-PROMPT.md').write_bytes(('# Resume NI-AAA\nRead CLAUDE.md, goal and GAME-STATE.\n\n'+block.rstrip()+'\n').encode())
attrs=R/'.gitattributes';text=attrs.read_bytes();rule=b'artifacts/islands/island_02/shore-grade-v001/** -text whitespace=cr-at-eol'
if rule not in text:
    text+=b'\n'+rule+b'\n'
    for ext in ['png','npz','blend','fbx','gz']:text+=('artifacts/islands/island_02/shore-grade-v001/*.'+ext+' filter=lfs diff=lfs merge=lfs -text\n').encode()
    text+=b'artifacts/islands/island_02/shore-grade-v001/*.log -text -whitespace\n';attrs.write_bytes(text)
print('Source candidate, atlas and evidence retained; original playable delivery preserved.')
