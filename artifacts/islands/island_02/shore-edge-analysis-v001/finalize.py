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
root=Path('D:/SeaplaneVR-Authoring/new-island/art-native'); runs=sorted(root.glob('aaa143-*'))
assert read(root/'aaa143-close-1/result.json')['result']=='INTEGRATED_BANK_RESTORED_CLOSED'
assert read(H/'aaa143-depth450-motion-1-complete.json')['result']=='SHORE_EDGE1_MOTION_RESTORED'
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
for p,d in read(H/'candidate-packages.json')['packages'].items():assert sha(R/p)==d,p
assets=list((R/'unreal/SeaplaneVR/Content/SeaplaneVR/Islands/Island02/ShoreDepthBalance_V1Trial').glob('*.uasset'))
assert {p.name for p in assets}=={'MI_DepthBalance01Beach.uasset','MI_DepthBalance01Volume.uasset'}
assert read(H/'depth-balance-manifest.json')['result']=='DEPTH_BALANCE_CANDIDATES_SAVED'
write(H/'depth-packages.json',dict(result='DEPTH_BALANCE_SAVED_UNASSIGNED',packages={p.relative_to(R).as_posix():sha(p) for p in assets},fresh_editor_reopen=False,map_promoted=False))
write(H/'preservation.json',dict(result='NATIVE_TRIAL_PRESERVATION_PASS',current_map=s['map_sha256'],selected_packages=len(s['packages']),unrelated=len(b['unrelated']),external=len(b['external_files']),selectors_exact=len(b['selectors']),owners=owners,prior_full_package_check=b['prior_full_package_check'],scope='Fresh map/BuiltData/current selected packages/source/package receipt and unrelated/external/selectors checked; prior full archive audit linked, not rerun.',whole_goal_accepted=False))
block='**AAA143 - shoreline contrast softened; material candidates SAVED; NI-AAA ACTIVE.**\nH143=artifacts/islands/island_02/shore-edge-analysis-v001; read REVIEW.md.\nPROGRESS: native camera/ray correspondence identifies near-bed silhouette accentuated\nby depth tint. Native projection within0.000126pixel, nearest hits within8.703cm.\nAt x800/y440..450 depth jumps7.559->3.738m within the same seabed section. Water-hidden\ncontrol confirms edge persists. Stop blind broad geometry changes for this boundary.\nReviewed SandDeepDepth850->450cm reduces edge contrast while retaining turquoise\nshallows, sand detail and deep lagoon colour. Absorption160cm and all other parameters\nexact. Two separate saved Beach/Volume instances in ShoreDepthBalance_V1Trial remain\nunassigned in production; prefer them for integration with H141/H142 geometry.\nExact-camera, overhead and waterline views opened;41native moving frames retained,\nframes000/020/040 opened. Sampled view acceptance only; no final/continuous/stereo pass.\nInitial scalar-setter return assertion stopped save; inspected partial Beach450 then\nrecovered with value verification and saved both. Raw failure/recovery retained.\nFirst450capture had editor overlays; depth450-clean.png is the valid comparison.\nNine prior H142 assets freshly loaded/hash-verified; two new MIs need fresh reopen.\nCanonical625world restored, editor25656 closed, listeners released. Currentmap,\n23selected packages,9prior trial assets,19unrelated/31external and2selectors exact.\nNEXT integrate retained sourcebbca346d, H142 mesh/water/392stone shifts and saved450MIs;\npreserve current distance LOD benefit in a versioned mesh with exact LOD0/collision.\nThen fresh save/reopen, native near/far and moving packaged review, affected berth/\nperformance checks before production/launcher adoption. Do not repeat unchanged\nshore diagnosis. Current playable remains canopy-distance-1. Final user visuals,\nnormal played arrival/berth and stereo performance remain open.\n\n'
p=R/'docs/goals/GAME-STATE.md'; t=p.read_text(encoding='utf-8'); a=t.index('**AAA143'); z=t.index('**AAA142',a); p.write_bytes((t[:a]+block+t[z:]).encode())
(R/'docs/goals/NEW-ISLAND-PROMPT.md').write_bytes(('# Resume NI-AAA\nRead CLAUDE.md, goal and GAME-STATE.\n\n'+block.rstrip()+'\n').encode())
attrs=R/'.gitattributes'; t=attrs.read_bytes(); rule=b'artifacts/islands/island_02/shore-edge-analysis-v001/** -text whitespace=cr-at-eol'
if rule not in t:
    t+=b'\n'+rule+b'\n'
    for ext in ['png','bin','gz']: t+=('artifacts/islands/island_02/shore-edge-analysis-v001/*.'+ext+' filter=lfs diff=lfs merge=lfs -text\n').encode()
    t+=b'artifacts/islands/island_02/shore-edge-analysis-v001/*.log -text -whitespace\n'; attrs.write_bytes(t)
print(json.dumps(dict(result='NATIVE_TRIAL_RETAINED',runs=len(runs),files=len(retained),assets=len(assets),owners=owners)))
