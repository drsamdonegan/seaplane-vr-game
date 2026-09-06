"""Verify the retained tachometer evidence and optionally archive exact payloads."""
from pathlib import Path
import argparse
import hashlib
import json
import re
import shutil
import subprocess

ROOT=Path(__file__).resolve().parents[3]
AUDIT=ROOT/'docs/audits/2026-09-07-tachometer'
CONTROL=ROOT/'gates/p3-tachometer'


def sha(p):
    with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()


def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def native(name):return read(ROOT/'gates/mcp'/('p3-tachometer-'+name)/'result.json')
def content(name):return read(ROOT/'gates/mcp'/('p3-tachometer-'+name)/'content-after.json')


def verify():
    for name in ('preflight-1','audit-1','binding-1','gangway-baseline-1'):
        r=native(name);assert r['result']=='VERIFIED' and r['protected_unchanged'],name
    for name in ('import-1','apply-1'):
        r=native(name);assert r['result']=='SAVED_VERIFIED' and r['protected_unchanged'],name
    assert native('apply-1')['pid']!=native('audit-1')['pid']
    old=content('preflight-1');current=content('audit-1')
    assert len(old)==1079 and len(current)==1081 and current==content('apply-1')
    changed={p for p,h in current.items() if old.get(p)!=h}
    allowed=set(native('import-1')['allowed_content_changes']+native('apply-1')['allowed_content_changes'])
    assert changed==allowed and len(changed)==5 and not set(old)-set(current)
    for p,h in current.items():assert sha(ROOT/'unreal/SeaplaneVR/Content'/p)==h,p
    for p,h in read(CONTROL/'unrelated-before.json').items():assert sha(ROOT/p)==h,p
    candidate=read(ROOT/'artifacts/aircraft/tachometer-v1/cycle-1/candidate.json')
    assert sha(ROOT/candidate['blend'])==candidate['blend_sha256']
    assert sha(ROOT/candidate['source'])==candidate['source_sha256']
    assert len(candidate['preserved_objects'])==84 and candidate['preserved_panel_polygons']==12874
    assert candidate['removed_letter_polygons']==990 and set(candidate['parts'])=={'Panel','Needle_RPM'}
    for folder in ('focused-1','editor-report-1'):
        r=read(CONTROL/folder/'index.json')
        assert r['succeeded']==(1 if folder=='focused-1' else 27)
        assert all(r[k]==0 for k in ('failed','succeededWithWarnings','notRun','inProcess'))
    suite=read(CONTROL/'editor-tests-1.json')
    assert suite['result']=='PASS' and suite['inputs_unchanged'] and suite['process']['exit_code']==0
    messages=[e['event']['message'] for t in read(CONTROL/'focused-1/index.json')['tests'] for e in t['entries']]
    assert any('INSTRUMENT_COMPONENT_MOTION_PASS observations=1080' in m for m in messages)
    assert any('TACHOMETER_COAST' in m and 'observations=180' in m for m in messages)
    r=native('runtime-1');assert r['ready'] and r['data_valid'] and not r['error'] and len(r['meshes'])==7
    assert r['readings']['engine_rpm']==r['telemetry']['engine_rpm'] and abs(r['readings']['engine_rpm'])<.01
    for name,c in r['meshes'].items():
        flag=name.endswith(':DataFlag')
        assert c['visible']!=flag and c['hidden_in_game']==flag
        assert c['use_attach_parent_bound'] and c['bounds']==c['parent_bounds']
    for n in ('blender-close-1.json','editor-close-1.json','editor-close-2.json'):
        c=read(CONTROL/n);assert c['clean_verified'] and c['exited']
    print('TACHOMETER_SCOPED_EVIDENCE_PASS: 2 meshes, 3 maps, 27 editor tests; no game/device acceptance')
    return current,changed


def archive(current,changed):
    assert not (AUDIT/'manifest.json').exists(),'Preserve earlier archive'
    files={}
    def tree(folder):
        for p in folder.rglob('*'):
            if p.is_file() and '__pycache__' not in p.parts:files['raw/'+p.relative_to(ROOT).as_posix()]=p
    tree(CONTROL);tree(ROOT/'artifacts/aircraft/tachometer-v1/cycle-1')
    for folder in (ROOT/'gates/mcp').glob('p3-tachometer-*'):tree(folder)
    # The native adapter receipt uses an engine-relative path and Saved is a
    # junction. Verify its resolved target but keep its workspace-relative name.
    log=(CONTROL/'editor-tests-1.stdout.log').read_text(encoding='utf-8-sig')
    paths=re.findall(r'SEAPLANE_ADAPTER_EVIDENCE path=(\S+) status=PASS',log)
    assert len(paths)==1
    observed=Path('C:/Program Files/Epic Games/UE_5.8/Engine/Binaries/Win64')/paths[0]
    lexical=ROOT/'unreal/SeaplaneVR/Saved/Automation'/Path(paths[0]).name
    assert lexical.resolve()==observed.resolve() and lexical.is_file()
    files['raw/'+lexical.relative_to(ROOT).as_posix()]=lexical
    sources=[
        'scripts/game/instruments/'+n for n in ('author_tachometer.py','export_tachometer.py','preview_tachometer.py',
        'unreal_tachometer.py','verify_tachometer.py','tachometer.json','author_panel.py','panel.json','lettering.json',
        'unreal_assets.py','unreal_scene.py','observe_runtime.py','probe_render.py')]
    sources+=['scripts/game/audit_gangway_pose_fixture.py','scripts/game/audit_instrument_binding.py',
        'unreal/SeaplaneVR/Content/Python/seaplane_toolset/builders.py',
        'unreal/SeaplaneVR/Source/SeaplaneVR/Public/Journey/SeaplaneInstrumentMath.h',
        'unreal/SeaplaneVR/Source/SeaplaneVR/Public/Journey/SeaplaneInstrumentComponent.h',
        'unreal/SeaplaneVR/Source/SeaplaneVR/Private/Journey/SeaplaneInstrumentComponent.cpp',
        'unreal/SeaplaneVR/Source/SeaplaneVRTests/Private/Journey/SeaplanePresentationMathTest.cpp',
        'unreal/SeaplaneVR/Source/SeaplaneVRTests/Private/Journey/SeaplaneInstrumentMotionTest.h',
        'docs/vr/powerplant-v1.json','docs/vr/POWERPLANT_IMPLEMENTATION.md','docs/PSVR2_UNREAL_IMPLEMENTATION_PLAN.md']
    for p in sources:files['source/'+p]=ROOT/p
    payloads=[]
    for path,source in sorted(files.items()):
        target=AUDIT/path;target.parent.mkdir(parents=True,exist_ok=True)
        if target.exists():assert sha(target)==sha(source),'Earlier retained payload differs: '+path
        else:shutil.copyfile(source,target)
        assert sha(target)==sha(source)
        payloads.append({'path':path,'source':source.relative_to(ROOT).as_posix(),'bytes':target.stat().st_size,'sha256':sha(target)})
    (AUDIT/'.gitattributes').write_bytes(b'* -text whitespace=cr-at-eol\n')
    manifest={'schema':'tachometer-archive-v1','payloads':payloads,'count':len(payloads),'bytes':sum(p['bytes'] for p in payloads),
              'saved_files':{p:current[p] for p in sorted(changed)},'content_packages':len(current),'whole_game_acceptance':False}
    (AUDIT/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf-8')
    print('ARCHIVE',manifest['count'],manifest['bytes'])


def verify_index():
    manifest=read(AUDIT/'manifest.json')
    for row in manifest['payloads']:
        p=AUDIT/row['path'];assert p.stat().st_size==row['bytes'] and sha(p)==row['sha256']
        relative=p.relative_to(ROOT).as_posix()
        blob=subprocess.check_output(['git','show',':'+relative],cwd=ROOT)
        if blob.startswith(b'version https://git-lfs.github.com/spec/v1\n'):
            oid=re.search(rb'oid sha256:([0-9a-f]{64})',blob).group(1).decode()
            lfs=ROOT/'.git/lfs/objects'/oid[:2]/oid[2:4]/oid
            assert sha(lfs)==row['sha256'] and lfs.stat().st_size==row['bytes']
        else:assert hashlib.sha256(blob).hexdigest()==row['sha256'] and len(blob)==row['bytes'],relative
    print('DISK_AND_ACTUAL_INDEX_PAYLOADS_PASS',manifest['count'],manifest['bytes'])


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--archive',action='store_true');parser.add_argument('--index',action='store_true')
    args=parser.parse_args();current,changed=verify()
    if args.archive:archive(current,changed)
    if args.index:verify_index()
