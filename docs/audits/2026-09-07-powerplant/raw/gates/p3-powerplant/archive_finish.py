from pathlib import Path
import hashlib,json,shutil,subprocess
ROOT=Path(__file__).resolve().parents[2]
RUN=ROOT/'gates/p3-powerplant'
OUT=ROOT/'docs/audits/2026-09-07-powerplant'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def assert_same_or_copy(p,dest):
 if dest.exists():assert sha(p)==sha(dest),str(dest)
 else:shutil.copyfile(p,dest)
def copy(p,prefix='raw'):
 dest=OUT/prefix/p.relative_to(ROOT);dest.parent.mkdir(parents=True,exist_ok=True);assert_same_or_copy(p,dest)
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
 p=ROOT/'unreal/SeaplaneVR/Saved/Automation'/Path(paths[0]).name
 assert p.is_file() and p.resolve()==Path(paths[0]).resolve(), 'Native Saved junction target differs'
 copy(p);reports.append(p.relative_to(ROOT).as_posix())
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
