"""Archive the serial source session and verify production and unrelated work."""
from pathlib import Path
import json,hashlib,zipfile,subprocess
from PIL import Image
H=Path(__file__).parent;R=H.parents[3]
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
b=read(H/'baseline.json');s=b['saved'];owner=read(H/'owners-released.json');assert owner['processes']==[] and owner['listeners']==[]
assert read(H/'source-closed.json')['clean'];a=read(H/'source-manifest.json');c=read(H/'source-manifest02.json')
for q in (a,c):assert sha(Path(q['source']))==q['sha256'] and q['clean'] and q['protected_objects_exact']==8508
frames=[]
for q in sorted(H.glob('*-neutral.json')):
 d=read(q);png=Path(d['output']);assert sha(png)==d['sha256']
 with Image.open(png) as im:assert im.size==(1280,720)
 frames.append(dict(path=png.name,sha256=d['sha256'],variant=d['variant'],view=d['view'],camera=d['camera'],rotation=d['rotation']))
assert len(frames)==7
for view in ('close','down'):
 rows=[r for r in frames if r['view']==view];assert all(r['camera']==rows[0]['camera'] and r['rotation']==rows[0]['rotation'] for r in rows)
assert read(H/'geometry-verification.json')['new_nonmanifold_edges']==0
for suffix in ('','02'):
 q=read(H/('intersection-check'+suffix+'.json'));assert q['finite_edge_intersections']==[] and q['coplanar_pending']==[]
assert read(H/'normal-analysis.json')[1]['negative_corners']==0
gate=R/'gates/mcp/aaa166-arch-junction-dense-source-1';raw=[p for p in gate.rglob('*') if p.is_file()];archive=H/'source-evidence.zip';assert not archive.exists();manifest=[]
with zipfile.ZipFile(archive,'x',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
 for p in sorted(raw):
  name=p.relative_to(gate).as_posix();digest=sha(p);z.write(p,name);assert sha(p)==digest;manifest.append(dict(path=name,sha256=digest,bytes=p.stat().st_size))
with zipfile.ZipFile(archive) as z:
 for row in manifest:
  with z.open(row['path']) as f:assert hashlib.file_digest(f,'sha256').hexdigest()==row['sha256']
(H/'source-evidence-manifest.json').write_text(json.dumps(dict(archive=archive.name,sha256=sha(archive),files=manifest),indent=2)+'\n')
for p,d in {**b['unrelated'],**s['packages'],**b['prior_study_packages'],**b['material_study_packages']}.items():assert sha(R/p)==d,p
for row in b['external_files']:assert sha(R/row['path'])==row['sha256']
for row in b['selectors']:assert sha(Path(row['config']))==row['after_sha256']
maps=R/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps';assert sha(maps/'L_IslandJourney_V1.umap')==s['map_sha256'];assert sha(maps/'L_IslandJourney_V1_BuiltData.uasset')==s['built_data_sha256'];assert sha(Path(s['source']['source']))==s['source']['sha256']
package_path=Path(s['package']);assert sha(package_path)==s['package_sha256'];package=read(package_path)
for row in package['package_files']:assert sha(Path(row['path']))==row['sha256']
allowed=set(b['unrelated'])|{'.gitattributes','docs/goals/GAME-STATE.md','docs/goals/NEW-ISLAND-PROMPT.md'}
changed=set(subprocess.check_output(['git','diff','--name-only'],cwd=R).decode().splitlines());assert changed<=allowed,changed-allowed
r=dict(result='DENSE_SOURCE_EVIDENCE_VERIFIED_PRODUCTION_EXACT',retained_candidate_source_sha256=c['sha256'],rejected_first_source_sha256=a['sha256'],source_frames=frames,raw_archive_files=len(raw),map_sha256=s['map_sha256'],built_data_sha256=s['built_data_sha256'],production_source_sha256=s['source']['sha256'],production_packages=24,prior_study_packages=13,unrelated=19,external=31,selectors=2,archive_payload_files=51,package_sha256=s['package_sha256'],scope='Two versioned full-resolution sources; first rejected due boundary sliver, second retained for material localization and Unreal review. Seven neutral source frames opened. No native import, shader/production edit, export or cook this turn. H160 current water-facet-1 remains selected.',whole_goal_accepted=False)
(H/'preservation.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({k:v for k,v in r.items() if k not in ['source_frames','scope']}))
