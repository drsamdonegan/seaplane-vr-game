from pathlib import Path
import json,hashlib
H=Path(__file__).absolute().parent;P=H.with_name('home-wooded-relief-v001');R=H.parents[3]
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
protected=json.loads((H/'protected-current.json').read_text());backup=H/'protected-build-logs';backup.mkdir(exist_ok=True)
for name in ['CookerOpenOrder.log','EditorOpenOrder.log']:
 path='unreal/SeaplaneVR/Build/Windows/FileOpenOrder/'+name;assert sha(R/path)==protected[path];out=backup/name;assert not out.exists();out.write_bytes((R/path).read_bytes())
for src,target in [('prepare-runtime.py','prepare-runtime.py'),('finish-delivery.py','finish-delivery.py'),('restore-build-logs.py','restore-build-logs.py')]:
 s=(P/src).read_text().replace('home-wooded-relief-2','home-cliff-structure-1').replace('aaa227','aaa229').replace('H227 wooded terrain and fitted vegetation improvement','H229 quieter irregular upper cliff improvement').replace("['wooded_coast','wooded_inland','home_water','home_aerial','small_aerial','small_beach']","['buttress_close','buttress_coast','wooded_coast','home_aerial','small_aerial','small_beach']")
 (H/target).write_text(s)
views=json.loads((H/'views.json').read_text());oldviews=json.loads((P/'views.json').read_text())
for key in ['small_aerial','small_beach','home_water']:views[key]=oldviews[key]
(H/'views.json').write_text(json.dumps(views,indent=2));print('Prepared finite package/scenery delivery helpers; protected build logs backed up.')
