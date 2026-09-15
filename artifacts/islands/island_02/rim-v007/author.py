"""Blender MCP: full versioned source for the proven coplanar rim method."""
from pathlib import Path
import hashlib
import importlib.util
import json
import bpy

ROOT = Path('C:/Users/User/Desktop/seaplane-vr-game')
OUT = ROOT/'artifacts/islands/island_02/rim-v007'


def sha(path):
    with Path(path).open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def run():
    p = json.loads((OUT/'config.json').read_text())
    source = ROOT/p['baseline']
    target = OUT/'DriftwoodCove_Rim.blend'
    assert Path(bpy.data.filepath).resolve() == source.resolve() and not bpy.data.is_dirty
    assert sha(source) == p['baseline_sha256'] and len(bpy.data.objects) == 840
    assert not target.exists()
    G = module('rim_v7_geometry', OUT/'geometry.py')
    A = module('rim_v7_signature', ROOT/'artifacts/islands/island_02/massing-v028/author-qualified-source.py')

    def snapshot():
        cache = {}
        result = {}
        for obj in bpy.data.objects:
            key = obj.data.as_pointer()
            if key not in cache:
                cache[key] = A.signature(obj)
            result[obj.name] = dict(cache[key], matrix=[list(r) for r in obj.matrix_world])
        return result

    before = snapshot()
    try:
        records = []
        for name in p['targets']:
            report = G.modify(bpy.data.objects[name].data, p['subdivision_cuts'])
            assert report['normals_pass'] and not report['uses_custom_normals']
            records.append(dict(name=name, **report))
        after = snapshot()
        assert all(after[name] == value for name, value in before.items() if name not in p['targets'])
        bpy.ops.wm.save_as_mainfile(filepath=str(target), compress=True)
        bpy.ops.wm.open_mainfile(filepath=str(target), use_scripts=False, load_ui=False)
        assert not bpy.data.is_dirty and snapshot() == after
        assert sha(source) == p['baseline_sha256']
        report = dict(result='RIM_V7_SOURCE_SAVED_REOPENED', source=str(target), source_sha256=sha(target),
                      baseline_sha256=p['baseline_sha256'], config_sha256=sha(OUT/'config.json'),
                      geometry_sha256=sha(OUT/'geometry.py'), author_sha256=sha(Path(__file__)),
                      records=records, complete_objects=840, unchanged_plants=822, unchanged_other_terrain=16,
                      full_geometry_uv_sharp_corner_normal_save_reopen_exact=True,
                      root_support_pending=True, native_qualification_pending=True, retention_ready=False)
        (OUT/'manifest.json').write_text(json.dumps(report, indent=2)+'\n')
        (OUT/'source-readback.json').write_text(json.dumps(dict(result='RIM_V7_COMPLETE_SOURCE_READBACK', signatures=after), indent=2)+'\n')
        return report
    except Exception:
        bpy.ops.wm.open_mainfile(filepath=str(source), use_scripts=False, load_ui=False)
        raise
