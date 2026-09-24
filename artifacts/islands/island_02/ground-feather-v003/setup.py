"""Prepare read-only current-terrain inspection and a versioned boundary source."""
from pathlib import Path
import hashlib,json,shutil
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game');HERE=Path(__file__).parent
CONTROL=ROOT/'gates/mcp/aaa05-ground-shape-source-1'
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(p,v):
    assert not p.exists(),p
    p.write_text(json.dumps(v,indent=2)+'\n')
source=HERE.with_name('canopy-v025')/'DriftwoodCove_Canopy.blend';digest=sha(source)
assert digest=='2c8366d30b597341eb7d6ef7d6122e5f4fdcb655f16ac74ea6387599be1dfbc6'
write(HERE/'config.json',dict(source=str(source),source_sha256=digest,terrain='artifacts/islands/island_02/massing-v034/runtime-config.json',terrain_source_sha256='0b9b34374a3cd55b82ebd79cf32c73e2cb50e82177f3f73c2e2db6645972b9ec',expected_map_sha256='7dc203c121e117ada80702ef9053c004df45fc897179c4f4425c7001255e7115',previous='artifacts/islands/island_02/ground-feather-v002',intent='Regenerate the actual current ground footprint distance atlas after the qualified island XY deformation. Keep terrain,all822plants,world transform and existing graph/parameters unchanged for the first comparison. Inspect source coverage and slope restrictions before choosing any further art adjustment.'))
shutil.copy2(ROOT/'gates/mcp/aaa02-shape-retention-source-1/inspect-input.json',CONTROL/'inspect-input.json')
write(CONTROL/'open-input.json',dict(tool='execute_blender_code',arguments=dict(code="import bpy,hashlib; from pathlib import Path; p=Path("+repr(str(source))+"); assert not bpy.data.is_dirty and hashlib.sha256(p.read_bytes()).hexdigest()=="+repr(digest)+"; bpy.ops.wm.open_mainfile(filepath=str(p),use_scripts=False,load_ui=False); result=dict(file=bpy.data.filepath,dirty=bpy.data.is_dirty,objects=len(bpy.data.objects))")))
for name in ('inspect-source','author'):
    write(CONTROL/(name+'-input.json'),dict(tool='execute_blender_code',arguments=dict(code="import runpy; result=runpy.run_path("+repr(str(HERE/(name+'.py')))+")['main']()")))
print('GROUND_SHAPE_SOURCE_REQUESTS_PREPARED')
