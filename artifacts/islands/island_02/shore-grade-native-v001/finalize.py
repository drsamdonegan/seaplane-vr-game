"""Retain the bounded native trial without changing playable delivery."""
from pathlib import Path
import json, hashlib, shutil, subprocess
H=Path(__file__).parent; R=H.parents[3]
def read(p): return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
    with p.open('rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()
def write(p,v): p.write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8')
b=read(H/'baseline.json'); s=b['saved']
for p,h in b['unrelated'].items(): assert sha(R/p)==h,p
for row in b['external_files']: assert sha(R/row['path'])==row['sha256'],row['path']
for row in b['selectors']: assert sha(Path(row['config']))==row['after_sha256']
for name,key in [('L_IslandJourney_V1.umap','map_sha256'),('L_IslandJourney_V1_BuiltData.uasset','built_data_sha256')]: assert sha(R/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps'/name)==s[key]
for p,h in s['packages'].items(): assert sha(R/p)==h,p
assert sha(Path(s['package']))==s['package_sha256']
assert sha(Path(s['source']['source']))==s['source']['sha256']
assert sha(Path(b['prior_full_package_check']))==b['prior_full_package_check_sha256']
owners=subprocess.check_output(['pwsh','-NoProfile','-Command',"$p=@(Get-Process -ErrorAction SilentlyContinue | Where-Object {$_.ProcessName -match '^(UnrealEditor|Blender|SeaplaneVR|UnrealBuildTool)'}); if($p.Count){throw 'GPU owner remains'}; $l=@(Get-NetTCPConnection -State Listen -ErrorAction SilentlyContinue | Where-Object {$_.LocalPort -in 8000,9876}); if($l.Count){throw 'Listener remains'}; 'OWNERS_RELEASED'"],text=True).strip(); assert owners=='OWNERS_RELEASED'
root=Path('D:/SeaplaneVR-Authoring/new-island/art-native'); runs=sorted(root.glob('aaa142-*'))
assert read(root/'aaa142-close-1/result.json')['result']=='INTEGRATED_BANK_RESTORED_CLOSED'
assert read(H/'aaa142-bank-motion-1-complete.json')['result']=='SHORE_GRADE1_MOTION_RESTORED'
assert read(H/'native-fidelity-review.json')['result']=='SHORELINE_FORM1_NATIVE_FIDELITY_PASS'
assert read(H/'color-fidelity.json')['result']=='SHORELINE_FORM1_RENDER_COLORS_PASS'
retained=[]
for folder in runs:
    for p in sorted(folder.rglob('*')):
        if not p.is_file(): continue
        dest=H/(folder.name+'--'+p.relative_to(folder).as_posix().replace('/','--'))
        if dest.exists(): assert sha(dest)==sha(p),dest
        else: shutil.copyfile(p,dest)
        retained.append(dict(source=str(p),retained=dest.name,sha256=sha(p)))
write(H/'raw-evidence.json',dict(result='NATIVE_TRIAL_EVIDENCE_RETAINED',runs=len(runs),files=retained))
assets=[]
for folder in ('ShoreGrade_V1Trial','ShoreGradeWater_V1Trial'):
    assets+=list((R/'unreal/SeaplaneVR/Content/SeaplaneVR/Islands/Island02'/folder).glob('*.uasset'))
assert {p.name for p in assets}=={'SM_Island02_ShoreGrade01.uasset','M_ShoreGrade01_Water.uasset','MI_ShoreGrade01_Water.uasset','T_ShoreGrade01_Bathymetry.uasset',*[f'Island02_{n}.uasset' for n in ('rock','sand','ground','seabed','beach_contact')]}
write(H/'candidate-packages.json',dict(result='SAVED_UNASSIGNED_TRIAL_ASSETS',packages={p.relative_to(R).as_posix():sha(p) for p in assets},fresh_editor_reopen=False,map_promoted=False))
write(H/'preservation.json',dict(result='NATIVE_TRIAL_PRESERVATION_PASS',current_map=s['map_sha256'],selected_packages=len(s['packages']),unrelated=len(b['unrelated']),external=len(b['external_files']),selectors_exact=len(b['selectors']),owners=owners,prior_full_package_check=b['prior_full_package_check'],scope='Fresh map/BuiltData/current selected packages/source/package receipt and unrelated/external/selectors checked; prior full archive audit linked, not rerun.',whole_goal_accepted=False))
block='''**AAA142 — broad seabed grade NATIVE TRIAL RETAINED; NI-AAA ACTIVE.**
H142=artifacts/islands/island_02/shore-grade-native-v001; read REVIEW.md.
PROGRESS: six matched native camera pairs opened. Candidate improves the central/right
shore grade; left bright shelf and near-straight dark boundary remain. Retain the
beneficial geometry foundation, but do not call the shoreline resolved or adopt yet.
All3045530triangle positions and UVs exact to source; normals within0.390degrees;
4921625render colors verified.392stone Z adjustments exact; all other625world
fields exact. Current OceanWave graph copied with only destination atlas replaced;
zero compile errors. Four primary trial assets and five FBX-import materials saved; unassigned in production.
4644static berth sweeps clear with2positive controls; not a played route proof.
40native moving-camera frames retained; frames000/020/039 visually inspected.
Camera traverses approximately12m along beach; left residual remains. Existing moving cliff light
is visible and water/jetty remain coherent in sampled frames. No full motion-quality,
performance or stereo acceptance. SingleLOD candidate still lacks current3LOD benefit.
All transient changes restored; editor15856 closed and listeners released. Map,
23current packages,19unrelated/31external and both selectors exact. Current playable
remains canopy-distance-1. No trial source/native fidelity reruns needed unchanged.
NEXT isolate the left residual using exact native camera/pixel-to-surface evidence;
do not repeat broad blind fairing or washed-out depth-tint tests. Preserve candidate
improvement. Before adoption, preserve terrain distance LODs, fresh-editor asset
reopen, affected collision and moving package/performance review. Final user visual
acceptance, normal played arrival/berth and stereo performance remain open.

'''
p=R/'docs/goals/GAME-STATE.md'; t=p.read_text(encoding='utf-8'); a=t.index('**AAA142'); z=t.index('**AAA141',a); p.write_bytes((t[:a]+block+t[z:]).encode())
(R/'docs/goals/NEW-ISLAND-PROMPT.md').write_bytes(('# Resume NI-AAA\nRead CLAUDE.md, goal and GAME-STATE.\n\n'+block.rstrip()+'\n').encode())
attrs=R/'.gitattributes'; t=attrs.read_bytes(); rule=b'artifacts/islands/island_02/shore-grade-native-v001/** -text whitespace=cr-at-eol'
if rule not in t:
    t+=b'\n'+rule+b'\n'
    for ext in ['png','bin','gz']: t+=('artifacts/islands/island_02/shore-grade-native-v001/*.'+ext+' filter=lfs diff=lfs merge=lfs -text\n').encode()
    t+=b'artifacts/islands/island_02/shore-grade-native-v001/*.log -text -whitespace\n'; attrs.write_bytes(t)
print(json.dumps(dict(result='NATIVE_TRIAL_RETAINED',runs=len(runs),files=len(retained),assets=len(assets),owners=owners)))
