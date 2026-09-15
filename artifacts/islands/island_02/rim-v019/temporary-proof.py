from pathlib import Path
import bpy,runpy,json
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game');OUT=ROOT/'artifacts/islands/island_02/rim-v019'
def run():
    source=ROOT/'artifacts/islands/island_02/canopy-v019/DriftwoodCove_Canopy.blend'
    assert not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==source.resolve()
    try:
        G=runpy.run_path(str(OUT/'geometry.py'));record=G['modify'](bpy.data.objects[G['P']['target']].data)
        assert record['closed'] and record['normals_pass']
        report=runpy.run_path(str(OUT/'temporary-geometry-review.py'))['run']()
        report['authoring_records']=[dict(name=G['P']['target'],**record)]
        (OUT/'temporary-proof.json').write_text(json.dumps(report,indent=2)+'\n')
        return {k:v for k,v in report.items() if k!='authoring_records'}
    finally:bpy.ops.wm.open_mainfile(filepath=str(source),use_scripts=False,load_ui=False)
