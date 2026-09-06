from pathlib import Path
import hashlib,json,shutil,subprocess
ROOT=Path(__file__).resolve().parents[2]
RUN=ROOT/'gates/p3-powerplant'
OUT=ROOT/'docs/audits/2026-09-07-powerplant'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
world_audit=json.loads((ROOT/'gates/mcp/p3-engine-20260907-world-1/result.json').read_text(encoding='utf-8'))
baseline_path='docs/audits/2026-09-06-canopy-normals/native/p3-canopy-normals-scene-audit-1/result.json'
assert world_audit['result']=='VERIFIED' and world_audit['protected_unchanged'] and world_audit['content_packages']==1079
assert world_audit['input_sha256'][baseline_path]==sha(ROOT/baseline_path)
baseline=json.loads((ROOT/baseline_path).read_text(encoding='utf-8'))
content=ROOT/'unreal/SeaplaneVR/Content'
current={p.relative_to(content).as_posix():sha(p) for p in content.rglob('*') if p.is_file() and p.suffix in ('.uasset','.umap','.uexp','.ubulk')}
assert current==baseline['content_after'] and len(current)==1079
(RUN/'content-final.json').write_text(json.dumps({'result':'UNCHANGED','count':len(current),'content':current},indent=2)+'\n',encoding='utf-8',newline='')
for folder, label in [('kernel-3','source-final')]:
 for rel in ['Public/Flight/SeaplanePowerplant.h','Private/Flight/SeaplanePowerplant.cpp']:
  shutil.copyfile(ROOT/'unreal/SeaplaneVR/Source/SeaplaneVR'/rel,RUN/folder/('source-'+Path(rel).name))
 shutil.copyfile(ROOT/'unreal/SeaplaneVR/BuildScripts/Engineering/powerplant_probe.cpp',RUN/folder/'source-powerplant_probe.cpp')
notes={'scope':'host attempt descriptions are retrospective; native logs/reports are raw',
 'attempts':[
  {'operation':'standalone probe','attempt':1,'result':'FAIL','reason':'8s idle observation577.692rpm outside600+/-10; original sources/trajectory retained'},
  {'operation':'standalone probe','attempt':2,'result':'PASS','reason':'12s observation and explicit applied-load accounting;17763 checks'},
  {'operation':'standalone probe','attempt':3,'result':'PASS','reason':'Physical-X rotation corrected to match authored blade;17763 checks; no fourth probe'},
  {'operation':'MCP inspect','attempt':1,'result':'REFUSED','reason':'Existing p3-powerplant-inspect-1 directory; no mutation'},
  {'operation':'MCP inspect','attempt':2,'result':'PASS','reason':'Fresh p3-engine-20260907-inspect-1'},
  {'operation':'documentation update','attempt':1,'result':'PARTIAL','reason':'ValueError locating CRLF Implement delimiter in mixed-line-ending file after first sections written'},
  {'operation':'documentation update','attempt':2,'result':'PASS','reason':'Continuation uses text marker independent of line ending'},
  {'operation':'initial read-only shell searches','result':'ERRORS_CORRECTED','reason':'PowerShell brace path syntax and guessed Tests/VR/Recovery paths did not exist; rg --files found actual module paths; no mutation'},
  {'operation':'builds','result':'3 PASS','reason':'147.04/22.55/74.90s; no fourth build; final proof1329f17f'},
  {'operation':'archive','attempt':1,'result':'FAIL','reason':'Wrong assumed content_after key on compact world receipt; corrected by verifying its bound baseline file before comparing all Content hashes'}]}
(RUN/'attempts.json').write_text(json.dumps(notes,indent=2)+'\n',encoding='utf-8',newline='')
assert not (OUT/'raw').exists(),'Archive already exists'
def copy(p,prefix='raw'):
 dest=OUT/prefix/p.relative_to(ROOT);dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,dest)
for p in sorted(RUN.rglob('*')):
 if p.is_file() and p.name!='archive.log':copy(p)
for name in ['p3-engine-20260907-inspect-1','p3-engine-20260907-world-1','p3-engine-20260907-end-1']:
 for p in sorted((ROOT/'gates/mcp'/name).rglob('*')):
  if p.is_file():copy(p)
# Exact native adapter reports named by this checkpoint's retained logs.
reports=[]
for log in ['adapter-1.log','editor-suite-1-editor.stdout.log','editor-suite-2-stdout.log']:
 import re
 text=(RUN/log).read_text(encoding='utf-8-sig',errors='strict')
 paths=re.findall(r'SEAPLANE_ADAPTER_EVIDENCE path=(.+?\.json) status=',text)
 assert len(paths)==1,(log,paths)
 p=Path(paths[0]);copy(p);reports.append(p.relative_to(ROOT).as_posix())
changed=subprocess.check_output(['git','diff','--name-only','--','unreal/SeaplaneVR/Source'],cwd=ROOT,text=True).splitlines()
extra=['unreal/SeaplaneVR/Source/SeaplaneVR/Public/Flight/SeaplanePowerplant.h',
 'unreal/SeaplaneVR/Source/SeaplaneVR/Private/Flight/SeaplanePowerplant.cpp',
 'unreal/SeaplaneVR/Source/SeaplaneVRTests/Private/Physics/SeaplanePowerplantTest.h',
 'unreal/SeaplaneVR/BuildScripts/Engineering/powerplant_probe.cpp',
 'unreal/SeaplaneVR/BuildScripts/Engineering/validate_powerplant_binding.py',
 'docs/vr/powerplant-v1.json','docs/vr/POWERPLANT_IMPLEMENTATION.md','docs/PSVR2_UNREAL_IMPLEMENTATION_PLAN.md']
for rel in sorted(set(changed+extra)):copy(ROOT/rel,'source')
(OUT/'.gitattributes').write_text('* -text\n',encoding='utf-8',newline='')
shutil.copyfile(ROOT/'docs/audits/2026-09-06-instrument-motion/verify.py',OUT/'verify.py')
files=[]
for prefix in ['raw','source']:
 for p in sorted((OUT/prefix).rglob('*')):
  if p.is_file():files.append({'path':p.relative_to(OUT).as_posix(),'bytes':p.stat().st_size,'sha256':sha(p)})
manifest={'schema':1,'count':len(files),'bytes':sum(r['bytes'] for r in files),
 'scope':'raw checkpoint evidence plus current source; no whole-game acceptance',
 'compiled_proof':'1329f17f86c3701a2405d69432b60859153e2723769c6698eba3a05c730b1a98',
 'adapter_reports':reports,'files':files}
(OUT/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf-8',newline='')
(RUN/'stage-source-paths.bin').write_bytes(b'\0'.join(r.encode() for r in sorted(set(changed+extra)))+b'\0')
(RUN/'stage-archive-paths.bin').write_bytes(b'\0'.join(p.relative_to(ROOT).as_posix().encode() for p in sorted(OUT.rglob('*')) if p.is_file())+b'\0')
print({k:v for k,v in manifest.items() if k not in ['files','adapter_reports']})
