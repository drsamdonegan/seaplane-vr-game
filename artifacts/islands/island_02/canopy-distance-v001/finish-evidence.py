from pathlib import Path
import json,hashlib,shutil,ast,subprocess
R=Path.cwd();H=R/'artifacts/islands/island_02/canopy-distance-v001';N=Path('D:/SeaplaneVR-Authoring/new-island/art-native')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def write(p,v):p.write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8',newline='\n')
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
# All JSON receipts, failed attempts and stills; representative motion frames only.
rows=[]
for folder in sorted(N.glob('aaa137-*')):
 for p in sorted(folder.iterdir()):
  if not p.is_file():continue
  moving=p.name.startswith('native-');keep=(p.suffix=='.json' or p.suffix=='.png' and (not moving or p.stem[-3:] in ('000','010','020','035')))
  row=dict(path=str(p),sha256=sha(p),retained=keep)
  if keep:
   q=H/(folder.name+'-'+p.name);shutil.copyfile(p,q);row['file']=q.name
  rows.append(row)
write(H/'evidence-index.json',dict(files=rows,motion_frames=72,opened_motion_frames=['000','010','020','035'],whole_goal_accepted=False))
b=read(H/'baseline.json');checks={}
for name,digest in b['unrelated'].items():assert sha(R/name)==digest;checks[name]=digest
for row in b['external_files']:assert sha(R/row['path'])==row['sha256'];checks[row['path']]=row['sha256']
for p,d in b['saved']['packages'].items():assert sha(R/p)==d;checks[p]=d
for row in b['selectors']:assert sha(Path(row['config']))==row['after_sha256'];checks[row['config']]=row['after_sha256']
for src,row in read(H/'prepared.json').items():
 p='unreal/SeaplaneVR/Content/'+src.split('.')[0][6:]+'.uasset';assert sha(R/p)==row['source_sha256'];assert sha(R/row['package'])==row['sha256'];checks[p]=row['source_sha256'];checks[row['package']]=row['sha256']
assert len(read(H/'reloaded-984.json'))==18
for p in H.glob('*.py'):ast.parse(p.read_text(encoding='utf-8-sig'),filename=str(p))
ast.parse((R/'scripts/game/new_island_rock_patch_native.py').read_text(encoding='utf-8-sig'))
write(H/'post-preservation.json',dict(result='SCOPED_POST_PRESERVATION_PASS',files=checks,previous_full_audit='preservation.json',whole_goal_accepted=False))
write(H/'syntax-check.json',dict(result='PYTHON_SYNTAX_PASS',helpers=len(list(H.glob('*.py')))+1))
log=(R/'gates/mcp/aaa137-canopy-distance-native-2/editor.log').read_text(encoding='utf-8',errors='replace');errors=[x for x in log.splitlines() if 'EditorSettings.ini' in x and ('flushing' in x or 'IsError()' in x)]
write(H/'shutdown-storage-incident.json',dict(result='GLOBAL_EDITOR_PREFERENCES_SAVE_FAILED_DISK_FULL',project_assets_saved_and_fresh_verified=True,error_lines=errors,resolution='Checksum-verified Blender source storage offload to D with original path junction; 1.51GB free after. Global preference save is not claimed repaired.',orphan_lfs_preserved=dict(pid=2000,parent_pid=15692,parent_absent=True,command='git-lfs.exe filter-process',cpu_seconds=0),source_offload_receipt='storage-offload.json'))
print(json.dumps(dict(result='EVIDENCE_AND_POST_PRESERVATION_RECORDED',evidence_files=len(rows),checked_files=len(checks))))
