"""Retain the first Pass3 water diagnosis and restored native null control."""
from pathlib import Path
import hashlib,json,shutil
root=Path(__file__).resolve().parents[2]
out=root/'docs/audits/2026-09-06-water-boundary'
out.mkdir(exist_ok=True)
(out/'.gitattributes').write_text('**/* -text\n')
folders=[Path(__file__).parent]+[root/'gates/mcp'/n for n in
    ('p3-water-before-1','p3-water-probe-1','p3-water-after-control1')]
files=set()
for folder in folders:
    files.update(p for p in folder.rglob('*') if p.is_file())
files.update(root/p for p in ('scripts/game/probe_production_water.py','scripts/game/audit_water_scope.py',
    'scripts/game/water_fog.json','scripts/game/build_island_level.py',
    'scripts/game/navigation_profiles/island_nav_runtime_v1.json',
    'artifacts/navigation/island-nav-900x30-runtime-v1/persisted/SM_NAV_DeepSeabed.npz'))
rows=[]
for src in sorted(files):
    name=src.relative_to(root).as_posix(); target=out/'raw'/name
    assert not target.exists(),target
    target.parent.mkdir(parents=True,exist_ok=True); shutil.copy2(src,target)
    raw=src.read_bytes(); assert target.read_bytes()==raw
    rows.append({'source':name,'archive':'raw/'+name,'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()})
manifest={'scope':'Pass3.E native water probe and diagnostic1 restored seabed null',
    'whole_game_acceptance':False,'payloads':rows,'total_bytes':sum(r['bytes'] for r in rows),
    'limits':['No persistent scene/material/geometry changes; all1055 saved Content files preserved.',
              'Editor diagnostics have Game View unverified and visible editor decorations; not formal visual, runtime or stereo acceptance.',
              'Null identifies the rendered seabed contribution; material versus opaque vertex-fog mechanism needs the next control.']}
(out/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
print(json.dumps({'payloads':len(rows),'bytes':manifest['total_bytes']}))
