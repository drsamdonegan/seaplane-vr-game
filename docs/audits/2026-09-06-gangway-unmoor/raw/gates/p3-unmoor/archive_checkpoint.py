from pathlib import Path
import hashlib, json, shutil, subprocess
root=Path.cwd().resolve()
target=root/'docs/audits/2026-09-06-gangway-unmoor'
assert target.is_relative_to(root/'docs/audits')
trees=[root/'gates/p3-unmoor',root/'gates/journey-client/journey-unmoor-p3-20260906',
       root/'unreal/SeaplaneVR/Saved/Automation/JourneyClientUnmoor/journey-unmoor-p3-20260906-c1',
       root/'unreal/SeaplaneVR/Saved/Automation/JourneyClientUnmoor/journey-unmoor-p3-20260906-c2']
trees+=sorted((root/'gates/mcp').glob('p3-unmoor-*'))
sources=subprocess.check_output(['git','diff','--name-only','--','scripts/game','unreal/SeaplaneVR/Source'],text=True).splitlines()
sources+=['scripts/game/audit_gangway_pose_fixture.py','unreal/SeaplaneVR/BuildScripts/Start-UnrealMcp.ps1',
          'unreal/SeaplaneVR/Content/Python/seaplane_toolset/builders.py','docs/PSVR2_UNREAL_IMPLEMENTATION_PLAN.md']
items=[]
for tree in trees:
    assert tree.is_dir(),tree
    for p in sorted(tree.rglob('*')):
        if p.is_file() and '__pycache__' not in p.parts:
            items.append((p,target/'raw'/p.relative_to(root)))
for relative in sorted(set(sources)):
    p=root/relative
    assert p.is_file(),p
    items.append((p,target/'source'/relative))
rows=[]
for src,dst in items:
    assert not dst.exists(),dst
    dst.parent.mkdir(parents=True,exist_ok=True)
    shutil.copyfile(src,dst)
    raw=src.read_bytes(); copied=dst.read_bytes()
    assert raw==copied,dst
    rows.append({'path':dst.relative_to(target).as_posix(),'source':src.relative_to(root).as_posix(),
                 'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()})
manifest={'schema':'gangway-unmoor-retained-v1','scope':'Full STOW and fixed fixture release only; no whole-game/device acceptance',
          'files':rows,'count':len(rows),'bytes':sum(row['bytes'] for row in rows)}
(target/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf-8',newline='')
print(json.dumps({'archived':len(rows),'bytes':manifest['bytes']}))
