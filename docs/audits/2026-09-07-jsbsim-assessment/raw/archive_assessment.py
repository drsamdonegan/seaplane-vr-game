from pathlib import Path
import difflib, hashlib, json, re, shutil, subprocess, sys, zipfile

ROOT = Path.cwd()
SCOPE = ROOT / 'gates/p3-jsbsim-assessment'
UP = SCOPE / 'upstream'
AUDIT = ROOT / 'docs/audits/2026-09-07-jsbsim-assessment'
assert not AUDIT.exists(), 'Do not overwrite assessment evidence'
AUDIT.mkdir(parents=True)
RAW = AUDIT / 'raw'
RAW.mkdir()

def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()
def read(path): return json.loads(path.read_text(encoding='utf-8-sig'))
def write(path, data): path.write_text(json.dumps(data, indent=2)+'\n', encoding='utf-8')
def copy(path, destination):
    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(path, destination)
    assert sha(path)==sha(destination)

revision=subprocess.check_output(['git','rev-parse','HEAD'],cwd=UP,text=True).strip()
assert revision=='506773ad3790a5a621445631613faf51a15284e7'
assert not subprocess.check_output(['git','status','--porcelain','--untracked-files=no'],cwd=UP).strip()

# Include the exact Windows working bytes used by MSBuild, plus all upstream notices.
paths=subprocess.check_output(['git','ls-files','-z','--','src','cmake','CMakeLists.txt',
    'JSBSimForUnreal.sln','JSBSimForUnreal.vcxproj','README.md','COPYING',
    'UnrealEngine/README.md','UnrealEngine/LICENSE.txt',
    'UnrealEngine/Plugins/JSBSimFlightDynamicsModel'],cwd=UP).decode().split('\0')
source_rows=[]
with zipfile.ZipFile(RAW/'upstream-build-source.zip','w',zipfile.ZIP_DEFLATED) as z:
    for relative in sorted(filter(None,paths)):
        p=UP/relative
        assert p.is_file(), relative
        data=p.read_bytes()
        z.writestr(relative,data)
        source_rows.append({'path':relative,'bytes':len(data),'sha256':sha(p)})
write(RAW/'upstream-source-manifest.json',{'revision':revision,'files':source_rows,
    'scope':'Exact clean Windows working bytes; Git may store different line endings.'})

plugin=UP/'UnrealEngine/Plugins/JSBSimFlightDynamicsModel'
stage=plugin/'Source/ThirdParty/JSBSim'
header_rows=[]
for p in sorted((UP/'src').rglob('*')):
    if p.is_file() and p.suffix in ('.h','.hxx'):
        target=stage/'Include'/p.relative_to(UP/'src')
        assert target.is_file() and sha(p)==sha(target)
        header_rows.append({'path':p.relative_to(UP/'src').as_posix(),'sha256':sha(p)})
resources=[]
for folder in ('aircraft','engine','systems'):
    originals={p.relative_to(UP/folder).as_posix():sha(p) for p in (UP/folder).rglob('*') if p.is_file()}
    target=plugin/'Resources/JSBSim'/folder
    staged={p.relative_to(target).as_posix():sha(p) for p in target.rglob('*') if p.is_file()}
    assert originals==staged, folder
    resources.extend({'path':folder+'/'+p,'sha256':h} for p,h in sorted(originals.items()))
write(RAW/'staging-verification.json',{'result':'PASS','headers':header_rows,'resources':resources,
    'scope':'DLL/library/header/resource source staging only. No UE cook or packaged plugin pass.'})
copy(stage/'Lib/JSBSim.dll',RAW/'native/JSBSim.dll')
copy(stage/'Lib/JSBSim.lib',RAW/'native/JSBSim.lib')
copy(SCOPE/'force-probe-1.exe',RAW/'native/force-probe-1.exe')
copy(SCOPE/'probe-build-1/Release/force_probe.exe',RAW/'native/force-probe-2.exe')
assert sha(stage/'Lib/JSBSim.dll')==sha(SCOPE/'probe-build-1/Release/JSBSim.dll')
for p in SCOPE.iterdir():
    if p.is_file() and p.suffix in ('.log','.json','.binlog','.py','.txt'):
        copy(p,RAW/p.name)
for name in ('probe','plugin-build-1-native','plugin-build-2-native','plugin-build-3-native'):
    for p in (SCOPE/name).rglob('*'):
        if p.is_file(): copy(p,RAW/name/p.relative_to(SCOPE/name))

# Preserve each actual attempted wrapper, and a distinct, UNBUILT correction.
rels=['Source/JSBSimFlightDynamicsModel/Public/FDMTypes.h',
      'Source/JSBSimFlightDynamicsModel/Public/JSBSimMovementComponent.h',
      'Source/JSBSimFlightDynamicsModel/Private/JSBSimMovementComponent.cpp']
for attempt in (2,3):
    for relative in rels:
        copy(SCOPE/f'plugin-source-{attempt}'/relative,RAW/f'wrapper-attempt-{attempt}'/relative)
patch=[]
for relative in rels:
    before=(plugin/relative).read_bytes()
    after=(SCOPE/'plugin-source-3'/relative).read_bytes()
    after=after.replace(b'UPROPERTY(Category = "JSBSim", )',b'UPROPERTY()')
    p=RAW/'wrapper-next-pass-unbuilt'/relative
    p.parent.mkdir(parents=True,exist_ok=True); p.write_bytes(after)
    patch.extend(difflib.unified_diff(before.decode().splitlines(True),after.decode().splitlines(True),
        fromfile='a/'+relative,tofile='b/'+relative))
(RAW/'wrapper-next-pass-unbuilt.patch').write_bytes(''.join(patch).encode())

sys.path.insert(0,str(ROOT/'scripts/game'))
import journey_package_check
receipt=ROOT/'gates/journey-package/build-p3-berth-checkpoint-1/package.json'
package=journey_package_check.check_package(receipt.absolute())
write(RAW/'production-package-verification.json',{'result':'PASS','receipt':str(receipt),
    'receipt_sha256':sha(receipt),'archive':package['archive'],
    'scope':'Current source/config/content/cooked/archive inventory verification; no launch or acceptance.'})

previous=read(ROOT/'docs/audits/2026-09-07-pass3-checkpoint/payloads.json')
for p,h in previous['active_sources'].items(): assert sha(ROOT/p)==h,p
baseline=read(ROOT/'docs/audits/2026-09-07-keel-pressure/baseline.json')['content_after']
content=ROOT/'unreal/SeaplaneVR/Content'
assert {p.relative_to(content).as_posix():sha(p) for p in content.rglob('*') if p.is_file()
    and p.suffix in ('.uasset','.umap','.uexp','.ubulk')}==baseline
for p,h in read(SCOPE/'unrelated-before.json').items(): assert sha(ROOT/p)==h,p
write(RAW/'production-preservation.json',{'result':'PASS','native_sources':len(previous['active_sources']),
    'content_packages':len(baseline),'unrelated_files':6,'package_current':True})

build=read(SCOPE/'library-build-1.json')
probes=[read(SCOPE/f'force-probe-{i}.json') for i in (1,2)]
assert build['native_exit']==0 and all(p['native_exit']==0 for p in probes)
wrapper=[read(SCOPE/f'plugin-build-{i}.json') for i in (1,2,3)]
assert all(p['native_exit']==6 for p in wrapper)
log=(SCOPE/'library-build-1.log').read_text(encoding='utf-8-sig',errors='replace')
write(AUDIT/'assessment.json',{
    'schema':'jsbsim-local-assessment-v1','upstream_revision':revision,
    'library_build':build,'library_warning_lines':len(re.findall(r': warning ',log)),
    'library_dll_sha256':sha(stage/'Lib/JSBSim.dll'),
    'headers_verified':len(header_rows),'resources_verified':len(resources),
    'wrapper_build_attempts':wrapper,'wrapper_status':'PARKED 3/3; no successful UHT/C++ wrapper build',
    'third_failure_owner':'Our patch inserted a trailing comma in an empty UPROPERTY. Corrected unbuilt candidate retained.',
    'force_probe_runs':probes,'force_api_result':'PASS at fixed 1/180 s with arithmetic fixture',
    'force_api_steps_per_instance':10800,'force_api_instances':2,
    'variable_timestep_compatible':False,'variable_dt_lag_error':0.23179089515649909,
    'production_integration':False,'allocation_instrumented':False,'chaos_callback_tested':False,
    's21_model_authored':False,'psvr2_acceptance':False,'visual_acceptance':False,
    'package_current':True,'previous_caps_preserved':True,
    'next':'Continue independent zone/player/clearance/recovery work. Retain diagnosed wrapper, timing and force-provider design for an explicit later integration work boundary; no unchanged fourth wrapper attempt.'})

rows=[{'path':p.relative_to(AUDIT).as_posix(),'bytes':p.stat().st_size,'sha256':sha(p)}
      for p in sorted(RAW.rglob('*')) if p.is_file()]
write(AUDIT/'payloads.json',{'payloads':rows,'active_sources':previous['active_sources'],
    'content_baseline':'docs/audits/2026-09-07-keel-pressure/baseline.json'})
(AUDIT/'.gitattributes').write_text('* -text whitespace=cr-at-eol\nraw/** -whitespace\n',encoding='utf-8')
print(json.dumps({'files':len(rows),'bytes':sum(r['bytes'] for r in rows),
    'upstream_sources':len(source_rows),'headers':len(header_rows),'resources':len(resources),
    'library_warnings':len(re.findall(r': warning ',log))},indent=2))
