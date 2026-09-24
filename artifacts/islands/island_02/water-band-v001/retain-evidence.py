from pathlib import Path
import json,hashlib,zipfile,shutil
H=Path(__file__).parent;R=H.parents[3];A=R/'docs/audits/new-island/2026-09-20-water-band';B=Path('D:/SeaplaneVR-Authoring/new-island/art-native')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(p,v):p.write_text(json.dumps(v,indent=2))
baseline=read(H/'baseline.json');protected=read(H/'protected-before.json')
for row in protected:assert sha(R/row['path'])==row['sha256'],row['path']
for row in baseline['external_files']:assert sha(R/row['path'])==row['sha256'],row['path']
for row in baseline['selectors']:assert sha(Path(row['config']))==row['after_sha256']
content=R/'unreal/SeaplaneVR/Content';saved=baseline['saved']
for name,key in [('L_IslandJourney_V1.umap','map_sha256'),('L_IslandJourney_V1_BuiltData.uasset','built_data_sha256')]:assert sha(content/'SeaplaneVR/Maps'/name)==saved[key]
assert read(B/'aaa57-close-checkpoint-1/result.json')['result']=='WATER_BAND_CLOSED'
assets={p.relative_to(content).as_posix():sha(p) for p in (content/'SeaplaneVR/Islands/Island02/WaterBand_V1Trial').glob('*.uasset')}
write(H/'prototype-manifest.json',dict(result='SAVED_UNASSIGNED_PROTOTYPE',material=read(H/'live04-scope.json')['material'],signature=read(H/'live04-scope.json')['signature'],assets=assets,production_map_unchanged=True,production_map_sha256=saved['map_sha256'],built_data_sha256=saved['built_data_sha256'],source_cycles=0,diagnostic_comparators=5,exterior_candidates=4,retained_for_next_validation='Exterior04Live',whole_goal_accepted=False))
write(H/'protected-after.json',dict(result='EXACT',protected=len(protected),external=len(baseline['external_files']),selectors_exact=True,map_sha256=saved['map_sha256'],built_data_sha256=saved['built_data_sha256']))
viewed=[]
for name in ('frozen','foamoff','column','norefraction','noenginespecular','exterior','exterior02'):viewed.append(B/('aaa57-'+name+'-arch-1')/'arch.png')
for name in ('frozen','exterior02'):
 for view in ('outer','inner','aerial'):viewed.append(B/('aaa57-pairs-'+name+'-'+view)/(view+'.png'))
viewed.append(B/'aaa57-frozen-outer-repeat-1/outer.png')
for view in ('arch','outer','aerial'):viewed.append(B/('aaa57-pairs03-exterior03-'+view)/(view+'.png'))
runs=[]
for run,indices in [('aaa57-exterior03-motion-1',[3,16,29,42,55]),('aaa57-exterior04-motion-1',[16,29,34,42]),('aaa57-exterior04-exit-1',[4,23,42,63]),('aaa57-original-exit-1',[4,23])]:
 result=read(B/run/'result.json');receipt=read(H/(run+'-complete.json'));assert result['result']==receipt['result']=='WATER_BAND1_MOTION_RESTORED';assert len(list((B/run).glob('native-*.png')))==receipt['frames'];runs.append(dict(run=run,frames=receipt['frames'],actually_viewed=indices))
 for n in indices:viewed.append(B/run/f'native-{n:03d}.png')
rows=[]
for p in viewed:
 dst=A/(p.parent.name+'-'+p.name);assert not dst.exists();shutil.copy2(p,dst);rows.append(dict(source=str(p),file=dst.name,sha256=sha(dst),actually_viewed=True,valid_comparison=p!=B/'aaa57-pairs-frozen-outer/outer.png'))
write(H/'visual-review.json',dict(result='PROTOTYPE_REVIEWED_NOT_DELIVERED',runs=runs,viewed=rows,known_invalid_first_shader_readiness_frame='aaa57-pairs-frozen-outer/outer.png',whole_goal_accepted=False))
folders=[('native/'+p.name,p) for p in sorted(B.glob('aaa57-*')) if p.is_dir()]+[('controls/'+p.name,p) for p in sorted((R/'gates/mcp').glob('aaa57-water-band-native-*'))]
entries=[];archive=A/'raw-evidence.zip';assert not archive.exists()
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=3) as z:
 for prefix,folder in folders:
  for p in sorted(folder.rglob('*')):
   if p.is_file() and '__pycache__' not in p.parts and p.suffix!='.pyc':
    name=prefix+'/'+p.relative_to(folder).as_posix();z.write(p,name);entries.append(dict(file=name,sha256=sha(p),bytes=p.stat().st_size))
with zipfile.ZipFile(archive) as z:
 assert len(z.namelist())==len(entries)==len(set(z.namelist()))
 for row in entries:
  with z.open(row['file']) as f:assert hashlib.file_digest(f,'sha256').hexdigest()==row['sha256']
write(A/'evidence-manifest.json',dict(result='AAA57_EVIDENCE_RETAINED',archive=archive.name,sha256=sha(archive),entries=entries,viewed_images=rows,whole_goal_accepted=False))
print(json.dumps(dict(raw_records=len(entries),viewed=len(rows),motion_frames=sum(r['frames'] for r in runs),assets=len(assets),protected=len(protected),external=len(baseline['external_files']))))
