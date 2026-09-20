"""Host checkpoint and guarded authoring controls; no scene or asset edits."""
from pathlib import Path
import json,hashlib,subprocess
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;P=H.with_name('water-radiance-v001');A=R/'docs/audits/new-island/2026-09-20-water-radiance'
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(p,x):p.write_text(json.dumps(x,indent=2)+'\n')
assert not (H/'baseline.json').exists()
base=json.loads((P/'resume-baseline.json').read_text());saved=json.loads((H.with_name('beach-occlusion-v001')/'saved-manifest.json').read_text())
external={x['path']:x['sha256'] for x in base['preserve_external_files']};protected=[]
for x in json.loads((P/'protected-before.json').read_text()):
 x=dict(x);x['sha256']=external.get(x['path'],x['sha256']);assert sha(R/x['path'])==x['sha256'],x['path'];protected.append(x)
for path,digest in external.items():assert sha(R/path)==digest,path
assert sha(Path(saved['source_file']))==saved['source_sha256']
for path,digest in saved['tree_derivatives'].items():assert sha(Path(path))==digest,path
for row in base['selectors']:assert sha(Path(row['config']))==row['after_sha256']
write(H/'baseline.json',dict(previous_stage='AAA42 rejected controls; no retained art',saved=saved,external=base,current_head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip()))
write(H/'protected-before.json',protected)
(H/'world-before.json.gz').write_bytes((P/'world-before.json.gz').read_bytes())
review=dict(result='WATER_RADIANCE_CONTROLS_REJECTED',production_art_changed=False,whole_goal_accepted=False,map_sha256=saved['map_sha256'],controls={},actually_viewed=[])
notes={'FrozenOriginal':'42-second comparison baseline only.','ManualOnly':'Unlit full-coverage manual cube radiance retains arch-shaped bright reflection. The reflection contributes; this does not prove every horizontal edge is reflection-only.','OpaqueFull':'Full shader with opacity/refraction one retains band and harms clear shore appearance; reject.','NoSurfaceFog':'Removing material surface fog does not resolve the band; reject.','VarianceRays':'Five visibility-weighted reflection directions produce little benefit; prominent bright region remains; reject additional sample cost.','RippleEnergy':'Existing resolved wave slope 1.5 to 2.4 slightly breaks highlights but broad near-water dark patches look blotchy; reject.'}
for name,note in notes.items():
 p=json.loads((P/(name+'-prepared.json')).read_text());review['controls'][name]=dict(signature=p['signature'],material=p['material'],decision='diagnostic_only_unassigned',observation=note,compile_errors=p['compile_errors'])
views=[('frozen-back','beach_to_water'),('manual-back','beach_to_water'),('opaque-back','beach_to_water'),('surfacefog-back','beach_to_water'),('surfacefog-water','water_detail'),('manual-water','water_detail'),('variancerays-water','water_detail'),('frozen-water','water_detail'),('rippleenergy-water','water_detail'),('rippleenergy-back','beach_to_water'),('current-grass-mid','grass_mid')]
for name,view in views:
 p=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/('aaa42-'+name+'-1')/(view+'.png');assert p.is_file();review['actually_viewed'].append(dict(path=str(p),sha256=sha(p)))
review['limits']='No motion, timings, fresh-editor control reopen, package or user acceptance. Original saved map restored and all controls left unassigned. Legitimate sky-aperture reflection must remain. Thin beach grass is next; do not repeat rejected water variants.'
write(P/'visual-review.json',review);write(A/'visual-review.json',review)
summary='''# AAA42 water reflection controls — rejected

The six material controls did not establish a water improvement worth retaining.
The saved production map and launcher selection remain AAA41 art plus aerial-combat-1.
The unlit manual reflection control confirms a reflection contribution to the bright
arch-shaped area; it does not establish that every horizontal band has one cause.
Full coverage harms shore clarity, surface fog removal does not solve the shape,
five reflection directions offer little benefit, and stronger ripples look blotchy.
See visual-review.json for the 11 native images actually inspected and exact signatures.
No motion, performance, package or final visual approval is claimed for these controls.

Combat release was reconciled against the current 593-actor world: only the delivered
Guns component was added to the prior art baseline. All 31 external files are protected.
Six historical source directories moved to D with exact hashes and original-path
junctions to recover C space; no source content changed. See the stage receipts.

Next: source-aware beach grass prototype work, preserving the existing 283 poses,
4,606 upper-island grass placements, full master and 18 current tree derivatives.
'''
(A/'README.md').write_text(summary)
old=(P/'AUTHORING.md').read_text();(P/'AUTHORING.md').write_text('''# AAA42 — resumed 20 September, controls rejected

User resumed after combat task release. Owned editor17836 executed six controls,
restored the original map and received QUIT_EDITOR; inspect process inventory for exit.
Read visual-review.json and docs/audits/new-island/2026-09-20-water-radiance/README.md.
No retained production art. Accepted AAA41 map plus combat delivery remain current.
All six controls are saved but unassigned. Do not run their setup again.
The following blocked checkpoints are historical, superseded by this resume.

'''+old)
for stage,template in [('source',R/'gates/mcp/aaa40-beach-source-1/launch.ps1'),('native',R/'gates/mcp/aaa42-water-radiance-native-1/launch.ps1')]:
 c=R/'gates/mcp'/('aaa43-beach-tufts-'+stage+'-1');t=template.read_text().replace('aaa40-beach-source-1',c.name).replace('aaa42-water-radiance-native-1',c.name).replace('scratch/aaa42','scratch/aaa43');(c/'launch.ps1').write_text(t)
t=(H.with_name('beach-occlusion-v001')/'source-client.py').read_text().replace('aaa41-beach-occlusion-source-1','aaa43-beach-tufts-source-1');(H/'source-client.py').write_text(t)
state=R/'docs/goals/GAME-STATE.md';text=state.read_text();start=text.index('**Current AAA-42');end=text.index('**Delivered AAA-41',start)
text=text[:start]+'''**Current AAA43 / BeachTufts source inspection.**
User resumed after combat release. AAA42 completed six fixed-time water controls;
all rejected, original map restored. No retained art from AAA42; the arch sky reflection
is legitimate in part and should not be removed wholesale. See
[AAA42 review](../audits/new-island/2026-09-20-water-radiance/README.md) and
water-radiance-v001/visual-review.json. No motion/performance/package claim.
Combat's sole delivered Guns component is reconciled into the593-actor baseline;
31 external files and both aerial-combat-1 launchers are protected.

**Next:** inspect scanned ShoreGrass source through official Blender MCP, then author
separate beach-only prototype derivatives with fuller narrow-blade coverage. Preserve
283 poses/heights, 4,606 upper-island grass, full BeachStones01 master,18 tree derivatives,
accepted cliffs/materials, jetty, water and gameplay. Do not reimport historical trees.
Current stage artifacts/islands/island_02/beach-tufts-v001; source and native controls
aaa43-beach-tufts-source-1 / aaa43-beach-tufts-native-1. AAA42 editor17836 has received
QUIT_EDITOR; verify actual exit/port absence before Blender launch. No AAA43 owner yet.
Ni-AAA work is resumed, whole goal unfinished. Saved goal tool reported historical
blocked status; its status-only API does not provide a resume operation.

'''+text[end:]
text=text.replace('Priority: NI-AAA; saved goal BLOCKED, combat ownership now released for reconciliation.','Priority: NI-AAA; work resumed after combat release; AAA43 in progress.')
state.write_text(text)
print(json.dumps(dict(result='AAA42_REJECTED_AAA43_PREPARED',protected=len(protected),external=len(external),actually_viewed=len(views))))
