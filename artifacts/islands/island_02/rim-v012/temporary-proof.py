from pathlib import Path
import bpy,runpy,json
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game');OUT=ROOT/'artifacts/islands/island_02/rim-v012'
def run():
 assert not bpy.data.is_dirty
 restore=Path(bpy.data.filepath)
 bpy.ops.wm.open_mainfile(filepath=str(ROOT/'artifacts/islands/island_02/canopy-v019/DriftwoodCove_Canopy.blend'),use_scripts=False,load_ui=False)
 try:
  G=runpy.run_path(str(OUT/'geometry.py'));records=[]
  for name in G['P']['targets']:records.append(dict(name=name,**G['modify'](bpy.data.objects[name].data,G['P']['subdivision_cuts'])))
  assert all(r['closed'] and r['normals_pass'] for r in records)
  r=runpy.run_path(str(OUT/'temporary-geometry-review.py'))['run']();r['authoring_records']=records
  (OUT/'temporary-proof.json').write_text(json.dumps(r,indent=2)+'\n');return r
 finally:bpy.ops.wm.open_mainfile(filepath=str(restore),use_scripts=False,load_ui=False)
