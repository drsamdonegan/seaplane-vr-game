"""Prepare an empty versioned source and exact Blender MCP retention requests."""
from pathlib import Path
import json
import subprocess

ROOT = Path(__file__).resolve().parents[2]
OUT = Path('D:/SeaplaneVR-Authoring/new-island/aaa05-small-plants-source-1')


def main():
    config = ROOT / 'scripts/game/new_island_small_plants_retention_v1.json'
    cfg = json.loads(config.read_text())
    old = json.loads((ROOT / cfg['previous_config']).read_text())
    source = ROOT / old['source_directory'] / old['blend_name']
    path, target = ROOT / cfg['source_directory'], Path(cfg['source_storage_directory'])
    assert not path.exists() and not target.exists()
    target.mkdir(parents=True)
    def quote(p):
        return "'" + str(p).replace("'", "''") + "'"
    subprocess.run(['powershell', '-NoProfile', '-Command', 'New-Item -ItemType Junction -Path ' + quote(path) + ' -Target ' + quote(target) + ' | Out-Null'], check=True)
    assert path.resolve() == target.resolve()
    def request(name, code):
        dest = OUT / (name + '.json')
        assert not dest.exists()
        dest.write_text(json.dumps(dict(tool='execute_blender_code', arguments=dict(code=code)), indent=2) + '\n')
    request('retain-inspect', f"""import bpy,os,hashlib
from pathlib import Path
p=Path({source.as_posix()!r})
assert not bpy.data.is_dirty and hashlib.sha256(p.read_bytes()).hexdigest()=={cfg['previous_source_sha256']!r}
bpy.ops.wm.open_mainfile(filepath=str(p),use_scripts=False,load_ui=False)
result={{'pid':os.getpid(),'source':bpy.data.filepath,'objects':len(bpy.data.objects),'dirty':bpy.data.is_dirty}}
""")
    request('retain-build', f"""import importlib.util
from pathlib import Path
p=Path({(ROOT/'scripts/game/author_new_island_bough_family_canopy.py').as_posix()!r})
s=importlib.util.spec_from_file_location('family_canopy',str(p));m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
result=m.main({config.as_posix()!r})
""")
    request('retain-clean', f"""import bpy,os,hashlib,json
from pathlib import Path
p=Path(bpy.data.filepath)
assert not bpy.data.is_dirty and p.resolve()==Path({(path/old['blend_name']).as_posix()!r}).resolve() and len(bpy.data.objects)==840
r=json.loads((p.parent/'manifest.json').read_text());assert hashlib.sha256(p.read_bytes()).hexdigest()==r['source_sha256']
images=[{{'name':i.name,'path':bpy.path.abspath(i.filepath),'exists':Path(bpy.path.abspath(i.filepath)).is_file()}} for i in bpy.data.images if i.source=='FILE'];assert all(i['exists'] for i in images)
result={{'pid':os.getpid(),'source':str(p),'dirty':bpy.data.is_dirty,'sha256':r['source_sha256'],'objects':len(bpy.data.objects),'images':images}}
""")
    print('Prepared canopy-v018 and three Blender MCP requests')


if __name__ == '__main__':
    main()
