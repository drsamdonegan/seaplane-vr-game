"""Retain the qualified, unassigned terrain trial and exact continuation state."""
from pathlib import Path
import json,hashlib,shutil,subprocess
H=Path(__file__).parent;R=H.parents[3];native=Path('D:/SeaplaneVR-Authoring/new-island/art-native')
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(p,v):p.write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8')
assert json.loads((H/'asset-verification-15576.json').read_text())['result']=='TERRAIN_DISTANCE_SAVED_ASSET_VERIFIED'
assert json.loads((H/'lod0-proof.json').read_text())['result']=='TERRAIN_DISTANCE_RENDER_LOD0_EXACT'
rows=[]
for run in sorted(native.glob('aaa135-*')):
 if not run.is_dir():continue
 for p in sorted(run.iterdir()):
  if not p.is_file():continue
  # Retain all receipts and stills; record every moving frame without duplicating 45 PNGs.
  moving=p.name.startswith('native-')
  retain=p.suffix in ('.json','.png') and (not moving or any(p.stem.endswith(n) for n in ('000','009','010','023','024','044')))
  row=dict(path=str(p),sha256=sha(p),retained=retain)
  if retain:
   dest=H/(run.name+'-'+p.name);shutil.copyfile(p,dest);row['file']=dest.name
  rows.append(row)
write(H/'evidence-index.json',dict(files=rows,whole_goal_accepted=False))
owner_check=subprocess.check_output(['pwsh','-NoProfile','-Command',"$p=@(Get-Process UnrealEditor,blender,SeaplaneVR -ErrorAction SilentlyContinue); $l=@(Get-NetTCPConnection -State Listen -LocalPort 8000,9876 -ErrorAction SilentlyContinue); if($p.Count -or $l.Count){throw 'Owner remains'}; 'OWNERS_RELEASED'"],text=True).strip()
assert owner_check=='OWNERS_RELEASED'
write(H/'owners-released.json',dict(result=owner_check,editor_pids=[15324,15576],listeners_absent=[8000,9876],production_changed=False))
block='''**AAA135 — terrain distant LOD trial QUALIFIED, NOT INTEGRATED; NI-AAA ACTIVE.**
H135=artifacts/islands/island_02/terrain-distance-v001; parent85071505.
Previous turn PROGRESS: AAA134 identified the single-LOD terrain aerial cost.
Saved unassigned TerrainDistance_V1Trial/SM_Island02_TerrainDistance01 package223a9fc8.
Render LOD triangles3028866/1514432/757216; screen thresholds2/1.5/.85.
Original render LOD0 positions/indices/normals/UV0/tangents/vertex colours EXACT.
Five sections/materials, complex collisionLOD0 and build settings preserved.
Initial generation failed exact aggregate bounds check after~14min; receipt retained.
All original bounds enclosed; generated distant LODs expand them at most2.061cm.
DECISIONS.md records the corrected criterion; actual renderUVs verified on both LODs.
Paired shore, arch, overhead, whole-island and offshore views opened: no evident damage.
45 actual moving frames120->520m captured; six representative/transition-neighbour
frames opened, no obvious pops there. Not every frame or stereo visually approved.
ABA600frames/phase: GPU median original13.16935ms versus candidate12.61435ms,
4.214% reduction, baseline drift0.222%. Whole-frame primitives16.34M->12.55M.
Mono fixed editor overhead only; NOT packaged/stereo90Hz acceptance.
Fresh editor15576 reloaded package and verified facts/hash plus fullLOD0 fingerprint.
Editors15324/15576 closed cleanly; no owners/listeners8000/9876 remain.
Current625world/map6e835473/BuiltData148e438f and source dbe13ab8 unchanged.
Both launchers retain D:/SeaplaneVR-Builds/new-island-shallow-colour-1/archive/Windows.
Moving cliff caustics, water, canopy, jetty, boulders and home remain delivered as H132.
NEXT integrate this qualified copy: check berth/arch collision, single-component swap
with original five effective material overrides, explicit save/reopen and exact-world
audit, fresh package and matched packaged visuals/performance before launcher selection.
Do not regenerate the expensive mesh or repeat the failed aggregate-bounds assertion.
Source original stays authoritative; render-only copy has no Blender geometry changes.
Played arrival/berthing, stereo90Hz and user AAA review remain open.
Scoped checkpoint receipt: gates/mcp/aaa135-terrain-distance-checkpoint/head-verified.json.

'''
p=R/'docs/goals/GAME-STATE.md';text=p.read_text(encoding='utf-8');start=text.index('**AAA135');end=text.index('**AAA134',start);p.write_text(text[:start]+block+text[end:],newline=chr(10),encoding='utf-8')
(R/'docs/goals/NEW-ISLAND-PROMPT.md').write_text('# Resume NI-AAA\nRead CLAUDE.md, goal and GAME-STATE.\n\n'+block.rstrip()+'\n',newline=chr(10),encoding='utf-8')
attrs=R/'.gitattributes';old=attrs.read_bytes();rule=b'\nartifacts/islands/island_02/terrain-distance-v001/** -text whitespace=cr-at-eol\nartifacts/islands/island_02/terrain-distance-v001/*.png filter=lfs diff=lfs merge=lfs -text\n'
if b'artifacts/islands/island_02/terrain-distance-v001/**' not in old:attrs.write_bytes(old+rule)
print(json.dumps(dict(result='QUALIFIED_TRIAL_RECORDED',evidence=len(rows))))
