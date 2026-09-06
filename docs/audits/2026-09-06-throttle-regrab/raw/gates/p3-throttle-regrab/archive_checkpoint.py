from pathlib import Path
import hashlib,json,shutil,subprocess
root=Path.cwd().resolve();target=root/'docs/audits/2026-09-06-throttle-regrab'
assert target.is_relative_to(root/'docs/audits')
trees=[root/'gates/p3-throttle-regrab']+sorted((root/'gates/mcp').glob('p3-throttle-*'))
source=[
 'unreal/SeaplaneVR/Source/SeaplaneVR/Public/Journey/SeaplaneCockpitControlMath.h',
 'unreal/SeaplaneVR/Source/SeaplaneVR/Private/Journey/VRExplorerCharacter.cpp',
 'unreal/SeaplaneVR/Source/SeaplaneVR/Private/Journey/SeaplaneAircraftPresentationComponent.cpp',
 'unreal/SeaplaneVR/Source/SeaplaneVRTests/Private/Journey/SeaplanePresentationMathTest.cpp',
 'unreal/SeaplaneVR/Content/Python/seaplane_toolset/builders.py',
 'scripts/game/audit_cockpit_grip_binding.py',
 'unreal/SeaplaneVR/Source/SeaplaneVR/Public/Journey/VRExplorerCharacter.h',
 'unreal/SeaplaneVR/Source/SeaplaneVR/Public/Journey/SeaplaneAircraftPresentationComponent.h',
 'docs/PSVR2_UNREAL_IMPLEMENTATION_PLAN.md']
rows=[]
def copy(src,dst):
    assert src.is_file() and not dst.exists(),(src,dst)
    dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,dst)
    data=src.read_bytes();assert data==dst.read_bytes()
    rows.append({'path':dst.relative_to(target).as_posix(),'source':src.relative_to(root).as_posix(),
                 'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()})
for tree in trees:
    assert tree.is_dir(),tree
    for p in sorted(tree.rglob('*')):
        if p.is_file() and '__pycache__' not in p.parts: copy(p,target/'raw'/p.relative_to(root))
for path in source: copy(root/path,target/'source'/path)
manifest={'schema':'throttle-regrab-retained-v1','scope':'Source/math/saved binding only; no tracked-hand or whole-game acceptance',
          'count':len(rows),'bytes':sum(row['bytes'] for row in rows),'files':rows}
(target/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf-8',newline='')
print(json.dumps({'files':manifest['count'],'bytes':manifest['bytes']}))
