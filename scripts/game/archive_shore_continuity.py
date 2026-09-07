"""Archive diagnosed substrate seam, corrected bindings and fresh persistence."""
from pathlib import Path
import hashlib,json,shutil,subprocess,zipfile
from PIL import Image
ROOT=Path(__file__).resolve().parents[2];OUT=ROOT/'docs/audits/2026-09-08-shore-continuity';WORK=ROOT/'gates/water-discontinuity'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(p,v):p.write_text(json.dumps(v,indent=2)+'\n')
p=read(ROOT/'scripts/game/shore_material_continuity.json');assert p['stage']=='SAVED_PARTIAL' and p['visual_cycles_used']==1 and not (OUT/'evidence.zip').exists()
for folder in ['editor-1','fresh-1']:
    r=read(WORK/folder/'exit.json');assert r['process_absent'] and r['normal_exit']
fresh=read(ROOT/'gates/mcp/shore-continuity-fresh-audit-1/result.json');saved=read(ROOT/p['saved_receipt']);assert fresh['result']=='SHORE_CONTINUITY_AUDIT_PASS' and fresh['pid']!=saved['pid'] and fresh['actors']==335 and not fresh['dirty_after']
content=ROOT/'unreal/SeaplaneVR/Content';actual={f.relative_to(content).as_posix():sha(f) for f in content.rglob('*') if f.suffix in ['.uasset','.umap']};assert actual==fresh['packages']==saved['packages'] and len(actual)==1251
before=read(ROOT/p['baseline']/'packages.json');assert set(before)==set(actual) and [k for k in before if before[k]!=actual[k]]==['SeaplaneVR/Maps/L_IslandJourney_V1.umap']
unrelated=read(ROOT/'docs/audits/2026-09-07-shore-rocks/unrelated-preserved.json');assert all(sha(ROOT/k)==v for k,v in unrelated.items())
builder='unreal/SeaplaneVR/Content/Python/seaplane_toolset/builders.py';assert (ROOT/builder).read_bytes().startswith(subprocess.check_output(['git','show','7768646d:'+builder],cwd=ROOT))
for folder,count in [('before',3),('before-wide',3),('no-water',3),('preview-1',6),('final',3)]:
    images=list((WORK/folder).glob('*.png'));assert len(images)==count
    for f in images:
        meta=read(f.with_suffix('.json'));assert meta['cameraFOV']==90 and not meta['labeledActors'] and meta['grid']['spacingCm']==0
        with Image.open(f) as im:assert im.size==(2038,788)
for name in ['boarding-close','aircraft-three-quarter']:
    shutil.copyfile(WORK/'final'/(name+'.png'),OUT/(name+'.png'));shutil.copyfile(WORK/'before'/(name+'.png'),OUT/('before-'+name+'.png'))
shutil.copyfile(WORK/'no-water/aircraft-three-quarter.png',OUT/'diagnostic-no-water.png')
write(OUT/'preservation.json',dict(result='SAVED_PARTIAL_FRESH_VERIFIED',actors=335,packages=1251,unchanged_non_map_packages=1250,changed_material_assignments=4,new_assets=0,map_sha256=actual['SeaplaneVR/Maps/L_IslandJourney_V1.umap'],unrelated_preserved=unrelated,visual_cycles_used=1,maximum_visual_cycles=3,water_shader_provider_geometry_gameplay_preserved=True,AAA_accepted=False))
files=list(WORK.rglob('*'))
for pattern in ['water-discontinuity-*','shore-continuity-*']:
    for folder in (ROOT/'gates/mcp').glob(pattern):files+=list(folder.rglob('*'))
files+=[ROOT/builder,OUT/'DECISIONS.md']+[ROOT/'scripts/game'/name for name in ['water_discontinuity.py','water_discontinuity.json','measure_water_substrate.py','shore_material_continuity.py','shore_material_continuity.json','archive_shore_continuity.py','probe_production_water.py','capture_environment_views.ps1']]
files=sorted(set(f for f in files if f.is_file()));known_helpers={sha(f) for f in files if f.suffix=='.py'}
for pattern in ['water-discontinuity-*/result.json','shore-continuity-*/result.json']:
    for receipt in (ROOT/'gates/mcp').glob(pattern):assert read(receipt)['helper_sha256'] in known_helpers,'Missing executed helper '+str(receipt)
inventory={f.relative_to(ROOT).as_posix():dict(bytes=f.stat().st_size,sha256=sha(f)) for f in files}
with zipfile.ZipFile(OUT/'evidence.zip','w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
    for f in files:z.write(f,f.relative_to(ROOT).as_posix())
with zipfile.ZipFile(OUT/'evidence.zip') as z:
    for name,row in inventory.items():
        b=z.read(name);assert len(b)==row['bytes'] and hashlib.sha256(b).hexdigest()==row['sha256']
write(OUT/'index.json',dict(files=inventory,evidence_zip_sha256=sha(OUT/'evidence.zip')));print(json.dumps(dict(payloads=len(files),bytes=sum(r['bytes'] for r in inventory.values()),map_sha256=actual['SeaplaneVR/Maps/L_IslandJourney_V1.umap'])))
