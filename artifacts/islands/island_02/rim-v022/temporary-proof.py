from pathlib import Path
import bpy,runpy,json,hashlib
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game');OUT=ROOT/'artifacts/islands/island_02/rim-v022'

def run():
    source=ROOT/'artifacts/islands/island_02/canopy-v020/DriftwoodCove_Canopy.blend'
    assert not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==source.resolve()
    try:
        G=runpy.run_path(str(OUT/'geometry.py'))
        assert hashlib.sha256(source.read_bytes()).hexdigest()==G['P']['baseline_sha256']
        records=[G['modify'](bpy.data.objects[n].data,n) for n in G['P']['targets']]
        report=runpy.run_path(str(OUT/'temporary-geometry-review.py'))['run']()
        report['authoring_records']=records
        (OUT/'temporary-proof.json').write_text(json.dumps(report,indent=2)+'\n')
        return report
    finally:bpy.ops.wm.open_mainfile(filepath=str(source),use_scripts=False,load_ui=False)
