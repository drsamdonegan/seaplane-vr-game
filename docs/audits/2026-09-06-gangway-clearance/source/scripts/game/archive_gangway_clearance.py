"""Freeze this completed scoped change and its failed third campaign attempt."""
import hashlib
import json
from pathlib import Path
import shutil
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'docs/audits/2026-09-06-gangway-clearance'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
    assert not (OUT/'manifest.json').exists()
    sources=['scripts/game/author_gangway_clearance.py','scripts/game/export_gangway_clearance.py',
        'scripts/game/unreal_gangway_clearance.py','scripts/game/verify_gangway_clearance.py',
        'scripts/game/analyze_gangway_pose_precision.py','scripts/game/archive_gangway_clearance.py',
        'scripts/game/import_navigation_runtime.py','scripts/game/import_s21.py','scripts/game/verify_navigation_import.py',
        'scripts/game/run_journey_client.ps1','scripts/game/journey_client_evidence.ps1',
        'unreal/SeaplaneVR/Content/Python/seaplane_toolset/builders.py',
        'unreal/SeaplaneVR/Source/SeaplaneVR/Private/Journey/SeaplaneGangway.cpp',
        'unreal/SeaplaneVR/Source/SeaplaneVRTests/Private/Journey/JourneyClientBoardingTest.cpp',
        'unreal/SeaplaneVR/Source/SeaplaneVRTests/Private/Audit/SeaplaneNavigationAuditLibrary.cpp']
    folders=['gates/p2-gangway-clearance','artifacts/navigation/gangway-clearance-v1',
        'gates/journey-client/journey-gangway-p2-20260906/cycle-3',
        'unreal/SeaplaneVR/Saved/Automation/JourneyClientGangway/journey-gangway-p2-20260906-c3']
    for name in ('p2-clearance-import-1','p2-clearance-import-2','p2-clearance-apply-1','p2-clearance-audit-1'):
        folders+=['gates/mcp/'+name,'unreal/SeaplaneVR/Saved/NavigationImport/'+name]
    raw=[ROOT/'gates/test_build_provenance.json',ROOT/'gates/test_build_inputs.pending.json']
    for folder in folders: raw+=sorted(p for p in (ROOT/folder).rglob('*') if p.is_file())
    copied=[]
    for prefix,files in [('raw',raw),('source',[ROOT/p for p in sources])]:
        for source in files:
            target=OUT/prefix/source.absolute().relative_to(ROOT)
            assert not target.exists()
            target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(source,target)
            assert sha(source)==sha(target)
            copied.append({'path':target.relative_to(OUT).as_posix(),'bytes':target.stat().st_size,'sha256':sha(target)})
    manifest={'payloads':len(copied),'bytes':sum(r['bytes'] for r in copied),'files':copied}
    (OUT/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf-8')
    assert all((OUT/r['path']).stat().st_size==r['bytes'] and sha(OUT/r['path'])==r['sha256'] for r in copied)
    print(json.dumps({k:v for k,v in manifest.items() if k!='files'}))
if __name__=='__main__':main()
