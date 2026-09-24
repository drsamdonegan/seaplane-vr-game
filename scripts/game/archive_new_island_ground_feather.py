"""Archive the limited ground boundary correction and fresh retained-map evidence."""
from pathlib import Path
import hashlib,json,shutil,zipfile
ROOT=Path(__file__).resolve().parents[2];BASE=Path('D:/SeaplaneVR-Authoring/new-island')
OUT=ROOT/'docs/audits/new-island/2026-09-14-ground-feather'
RUNS=['aaa05-ground-streak-'+s for s in ('baseline-1','inspect-1','inspect-2','inspect-3','inspect-4','prepare-1','no-litter-1','no-slope-1')]
RUNS+=['aaa05-ground-feather-'+s for s in ('baseline-1','prepare-1','view-1','aerial-baseline-1','aerial-1','cost-1','motion-1',
 'retain-inspect-1','retain-preview-1','retain-save-1','retain-close-1','retain-aerial-1','fresh-audit-1','fresh-arch-1')]
SCRIPTS=['new_island_art_native.py','shore_cost_motion.py','new_island_ground_streak_v1.json','new_island_ground_streak_native.py',
 'analyze_new_island_ground_normals.py','new_island_ground_feather_v1.json','author_new_island_ground_feather.py',
 'new_island_ground_feather_native.py','new_island_ground_feather_review.py','analyze_new_island_ground_cost.py',
 'capture_new_island_ground_motion.ps1','qualify_new_island_ground_feather.py','new_island_surfaces_v7.json','new_island_surfaces.json',
 'archive_new_island_ground_feather.py']
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def main():
 assert OUT.resolve()==Path('D:/SeaplaneVR-SourceStorage/audits/2026-09-14-ground-feather').resolve()
 target=OUT/'raw.zip';assert not target.exists();entries={}
 def collect(folder,prefix):
  assert folder.is_dir(),folder
  for file in folder.rglob('*'):
   if file.is_file():entries[prefix+'/'+file.relative_to(folder).as_posix()]=file
 for name in ('aaa05-ground-feather-source-1','aaa05-ground-feather-qualification-1'):collect(BASE/name,name)
 collect(ROOT/'artifacts/islands/island_02/ground-feather-v001','source-files-including-unqualified-backup')
 for run in RUNS:collect(BASE/'art-native'/run,'native/'+run)
 for name in ('aaa05-ground-streak-editor-1','aaa05-ground-feather-editor-1','aaa05-ground-feather-reopen-1'):
  collect(ROOT/'gates/new-island'/name,'editor/'+name)
 for name in ('aaa05-ground-streak-source-close-1','aaa05-ground-feather-retain-close-editor-1','aaa05-ground-feather-final-close-1'):
  collect(BASE/'native'/name,'close/'+name)
 for file in (ROOT/'unreal/SeaplaneVR/Saved/Profiling/CSV').glob('aaa05-ground-feather-cost-1-*.csv'):entries['profiling/'+file.name]=file
 assert len([k for k in entries if k.startswith('profiling/')])==6
 for name in SCRIPTS:entries['helpers/'+name]=ROOT/'scripts/game'/name
 pins=[ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap']
 pins+=[p for p in (ROOT/'artifacts/islands/island_02/ground-feather-v001').iterdir() if p.is_file() and p.suffix!='.blend1']
 for name in ('GroundDiagnostic_V1','GroundFeather_V1','Surface_V7'):pins+=list((ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Islands/Island02'/name).glob('*.uasset'))
 manifest=dict(payloads=[dict(path=n,sha256=sha(p),bytes=p.stat().st_size) for n,p in sorted(entries.items())],
  tracked_assets=[dict(path=p.relative_to(ROOT).as_posix(),sha256=sha(p),bytes=p.stat().st_size) for p in sorted(pins)])
 with zipfile.ZipFile(target,'x',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
  for name,file in sorted(entries.items()):z.write(file,name)
  z.writestr('MANIFEST.json',json.dumps(manifest,indent=2)+'\n')
 with zipfile.ZipFile(target) as z:
  assert z.testzip() is None
  for row in manifest['payloads']:assert hashlib.sha256(z.read(row['path'])).hexdigest()==row['sha256']
 for name,run,view in [('baseline-close','baseline-1','cliff_crown_transition'),('candidate-close','view-1','cliff_crown_transition'),
  ('baseline-aerial','aerial-baseline-1','whole_island'),('candidate-aerial','aerial-1','whole_island'),
  ('retained-close','retain-close-1','cliff_crown_transition'),('retained-aerial','retain-aerial-1','whole_island'),('retained-arch','fresh-arch-1','entrance_taxi')]:
  shutil.copy2(BASE/'art-native'/('aaa05-ground-feather-'+run)/(view+'.png'),OUT/(name+'.png'))
 result=dict(archive_sha256=sha(target),archive_bytes=target.stat().st_size,payloads=len(entries),tracked_assets=manifest['tracked_assets'],verified=True)
 (OUT/'archive-verification.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items() if k!='tracked_assets'}))
if __name__=='__main__':main()
