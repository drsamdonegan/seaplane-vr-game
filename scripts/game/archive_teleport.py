"""Freeze teleport implementation, saved MCP evidence and bounded client outcomes."""
import hashlib
import json
from pathlib import Path
import shutil

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'docs/audits/2026-09-06-teleport'

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def main():
    assert not (OUT / 'manifest.json').exists(), 'Preserve existing archive'
    sources = [
        'scripts/game/' + name for name in (
            'archive_teleport.py', 'teleport_assets.py', 'journey_input_profile.py',
            'run_journey_client.ps1', 'journey_client_evidence.ps1',
            'journey_client_evidence_selftest.ps1', 'required_client_campaigns.json',
            'required_tests.json', 'test_coverage.py', 'test_coverage_selftest.py',
            'run_editor_tests.ps1', 'run_test_coverage.ps1', 'run_gates.ps1',
            'client_campaign_gate_selftest.ps1', 'journey_package_check.py',
            'journey_package_check_selftest.py')]
    sources += ['unreal/SeaplaneVR/Content/Python/seaplane_toolset/builders.py']
    sources += ['unreal/SeaplaneVR/Config/DefaultGame.ini']
    sources += ['unreal/SeaplaneVR/Source/SeaplaneVR/Private/Journey/JourneyPromptPresentation.cpp']
    sources += ['unreal/SeaplaneVR/Source/SeaplaneVR/Private/Journey/' + name
                for name in ('SeaplaneJourneyBootMappings.h', 'SeaplaneJourneyBootObserver.cpp')]
    for folder in ('Public', 'Private'):
        for name in ('VRExplorerCharacter', 'SeaplaneTeleportComponent'):
            sources.append(f'unreal/SeaplaneVR/Source/SeaplaneVR/{folder}/Journey/{name}.' + ('h' if folder == 'Public' else 'cpp'))
    sources += ['unreal/SeaplaneVR/Source/SeaplaneVRTests/Private/Journey/' + name
                for name in ('SeaplaneTeleportTest.cpp', 'JourneyClientTeleportTest.cpp')]
    folders = [ROOT / 'gates/p2-teleport',
               ROOT / 'gates/journey-client/journey-teleport-p2-20260906']
    folders += sorted((ROOT / 'gates/mcp').glob('p2-teleport-assets-*'))
    folders += sorted((ROOT / 'unreal/SeaplaneVR/Saved/Automation/JourneyClientTeleport').glob('journey-teleport-p2-20260906-c*'))
    raw = [ROOT / 'gates/test_build_provenance.json', ROOT / 'gates/test_build_inputs.pending.json']
    for folder in folders:
        assert folder.is_dir(), folder
        raw += sorted(p for p in folder.rglob('*') if p.is_file())
    for package in sorted((ROOT / 'gates/journey-package').glob('build-p2-teleport-*')):
        # Keep build/cook receipts and logs. The standalone package remains at its launch path.
        raw += sorted(p for p in package.iterdir() if p.is_file())
    copied = []
    for prefix, files in [('raw', raw), ('source', [ROOT / p for p in sources])]:
        for source in files:
            target = OUT / prefix / source.relative_to(ROOT)
            assert not target.exists(), target
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source, target)
            assert sha(source) == sha(target)
            copied.append(dict(path=target.relative_to(OUT).as_posix(), bytes=target.stat().st_size, sha256=sha(target)))
    (OUT / '.gitattributes').write_text('* -text\n', encoding='utf-8')
    manifest = dict(payloads=len(copied), bytes=sum(r['bytes'] for r in copied), files=copied)
    (OUT / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n', encoding='utf-8')
    assert all((OUT / r['path']).stat().st_size == r['bytes'] and sha(OUT / r['path']) == r['sha256'] for r in copied)
    print(json.dumps({k: v for k, v in manifest.items() if k != 'files'}))

if __name__ == '__main__':
    main()
