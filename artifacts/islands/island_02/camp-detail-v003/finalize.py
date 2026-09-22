from pathlib import Path
import json,hashlib,gzip,re,shutil,subprocess
R=Path.cwd();H=R/'artifacts/islands/island_02/camp-detail-v003'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(p,v):p.write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8')
assert read(H/'launcher-selection.json')['result']=='CURRENT_INTEGRATED_BUILD_SELECTED'
owners=[15896,24344,17324,read(R/'gates/journey-package/runtime-camp-detail-review-1/launch.json')['pid'],read(R/'gates/journey-package/build-new-island-camp-detail-1/build-process.json')['pid']]
for pid in owners:
 assert subprocess.check_output(['powershell','-NoProfile','-Command',f'if (Get-Process -Id {pid} -ErrorAction SilentlyContinue) {{ Write-Output "LIVE" }} else {{ Write-Output "CLOSED" }}']).strip()==b'CLOSED'
write(H/'ownership-released.json',dict(result='ALL_STAGE_OWNERS_RELEASED',pids=owners))
def norm(w):return json.loads(re.sub(r'0x[0-9A-Fa-f]+','ADDR',json.dumps(w)))
a=norm(json.loads(gzip.decompress((H.with_name('horizon-water-v001')/'production-world.json.gz').read_bytes())));b=norm(json.loads(gzip.decompress((H/'production-world.json.gz').read_bytes())))
cp=read(H/'native-inspection.json')['target'];ap=cp.rsplit('.',1)[0];old=a['actors'][ap]['components'][cp];new=b['actors'][ap]['components'][cp];diff={key:dict(before=old[key],after=new[key]) for key in old if old[key]!=new[key]};assert set(diff)=={'mesh','materials','override_materials'}
for key in diff:new[key]=old[key]
assert a==b
write(H/'world-delta.json',dict(result='ONLY_TENT_MESH_AND_CANVAS_BINDINGS_CHANGED',component=cp,fields=diff,actors=625))
raw=[];base=Path('D:/SeaplaneVR-Authoring/new-island/art-native')
folders=[*sorted(base.glob('aaa122-*')),*sorted((R/'gates/mcp').glob('aaa122-camp-*')),R/'gates/journey-package/runtime-camp-detail-review-1']
for folder in folders:
 for p in sorted(folder.rglob('*')):
  if p.is_file():raw.append(dict(path=str(p),bytes=p.stat().st_size,sha256=sha(p)))
write(H/'raw-evidence.json',raw)
for run,name,dest in [('aaa122-original-cloth-1','cloth_detail.png','original-cloth.png'),('aaa122-refined-cloth-1','cloth_detail.png','revised-cloth.png'),('aaa122-camp-orbit-1','native-005.png','orbit-005.png'),('aaa122-camp-orbit-1','native-021.png','orbit-021.png'),('aaa122-camp-orbit-1','native-039.png','orbit-039.png')]:shutil.copy2(base/run/name,H/dest)
runtime=R/'gates/journey-package/runtime-camp-detail-review-1';shutil.copy2(runtime/'cloth_detail.png',H/'delivered-cloth.png')
saved=read(H/'production-manifest.json');saved['package_pending']=False;write(H/'production-manifest.json',saved)
package=read(H/'package-reverified.json');cost=read(H/'cost-summary.json')
text=f'''**AAA122 — tent construction and weathered canvas delivered; NI-AAA ACTIVE.**
Previous AAA121 PROGRESS: integrated review identified simplified camp cloth.
H122=artifacts/islands/island_02/camp-detail-v003; parent b5966713.
Tent03 adds four reinforced guy patches/eyelets and one sewn roof repair; source
ef73d399 / FBX bbc28f20. Original tent vertices/faces/UVs and other two source props
exact;31664tri vs27068, all within original overall bounds. Blender15896 closed.
Native imported every triangle/UV faithfully. Canvas03 adds bleaching/rain/hem
weathering. Repair03 looked ribbed; Repair04 retains fine weave without compressed
full-roof creases. Five stills and three of42actual orbit frames inspected.
Six peg contacts, original support triangles and roof collision pass. Mono close
ABAB600frames/phase averages8.2067/8.20325ms: no measurable added GPU cost, not VR.
Production saved/reloaded then fresh17324 verified full625world and asset/graph
hashes; native24344/17324 closed. Exactly one tent mesh and its canvas bindings
changed; other actors/props, home, controls, cliffs, trees, water and jetty exact.
Map {saved['map_sha256']};
BuiltData148e438f unchanged. Rollback JourneyBeforeCampDetail.umap.rollback is AAA115.
Both launchers select {package['archive']}.
Current source/cook/archive integrity, selected dependencies, native initial
player/aircraft/gangway/rival startup and three packaged camera views verified.
Packaged CSVs check600frames per actual camera at1600x900D3D11SM5. These are scoped
desktop diagnostics, not flown/taxied/headset acceptance. All owners released.
Earlier fresh launch was refused while shutdown was finishing; inspected missing
owner/listeners then launched once. Motion-client teardown reported202 after a
successful completed capture;42frames and restoration receipt retained. A UTF8
state read failed before writing, then recovered explicitly; no lost source data.

NEXT: review the integrated approach and beach-to-water experience for the largest
remaining reference gap. Avoid another small tent colour/stitch iteration. The
underwater hard corner remains open; tiny normal/relief/footing studies were rejected.
Normal played journey requires new focus/readiness evidence rather than repeated
unchanged resume attempts. Final user visual review and headset acceptance remain
open. Do not mark NI-AAA complete on this local art improvement.
'''
text+='\nBuild succeeded with0errors and11slow-cache warnings. Original cook-order logs\nwere restored with same-volume replacement after a cross-volume replacement failed;\nall19unrelated files exact and generated logs preserved.\n'
state=R/'docs/goals/GAME-STATE.md';s=state.read_text(encoding='utf-8');a=s.index('**AAA122 —');b=s.index('**AAA121 —',a);state.write_text(s[:a]+text+'\n'+s[b:],encoding='utf-8',newline='\n')
(R/'docs/goals/NEW-ISLAND-PROMPT.md').write_text('# Resume NI-AAA\nRead CLAUDE.md, NEW-ISLAND-AAA-GOAL.md and GAME-STATE first.\n\n'+text,encoding='utf-8',newline='\n')
(H/'RESUME.md').write_text(text,encoding='utf-8');(H/'AUTHORING.md').write_text('# Tent construction and canvas — AAA122\n\n'+text+'\nOriginal procedural geometry via official Blender MCP, serial native import/material authoring. No external texture inputs. Source03 is a three-object camp source, never a full-island replacement. Importer materials and rejected Repair03 remain unassigned; production uses Canvas03 and Repair04. Full graph and raw capture/cost/contact/package evidence are pinned alongside the helpers.\n',encoding='utf-8')
attrs=R/'.gitattributes';s=attrs.read_text();rule='artifacts/islands/island_02/camp-detail-v003/** -text whitespace=cr-at-eol'
if rule not in s:s=s.rstrip()+'\n'+rule+'\n'
for suffix in ('*.rollback','*.png','*.gz'):
 rule='artifacts/islands/island_02/camp-detail-v003/'+suffix+' filter=lfs diff=lfs merge=lfs -text'
 if rule not in s:s=s.rstrip()+'\n'+rule+'\n'
attrs.write_text(s,newline='\n')
print('Delivery state and evidence persisted; full NI-AAA goal remains active.')
