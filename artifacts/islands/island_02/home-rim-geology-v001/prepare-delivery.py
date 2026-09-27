from pathlib import Path
H=Path(__file__).parent;P=H.with_name('home-rim-joins-v001')
for name in ['prepare-runtime.py','launch-runtime.ps1','finish-delivery.py','select-delivery.py','audit-closure.py','stage-scoped.py','restore-build-logs.ps1','record-packaged-review.py']:
 s=(P/name).read_text(encoding='utf-8-sig').replace('home-rim-joins-1','home-rim-geology-1').replace('aaa215','aaa216').replace('home-rim-joins-v001','home-rim-geology-v001').replace('continuous home outer rim shading','reconstructed home upper limestone and wooded rim')
 if name=='select-delivery.py':s=s.replace("'home-root-natural-2' in current['packaged_build']","'home-rim-joins-1' in current['packaged_build']")
 if name=='audit-closure.py':s=s.replace("saved=read(H/'saved-manifest.json');delivery=read(H/'delivery.json')", "saved=read(H/'saved-manifest.json');delivery=read(H/'delivery.json');assert not saved['root_source_pending'] and saved['root_source_recipe_verified'];assert read(H/'contacts-final.json')['failed']==0")
 (H/name).write_text(s)
s=(H/'author-root13.py').read_text().replace('Limestone12','Limestone17').replace('source12.json','source17.json').replace('Environment13','Environment18').replace('Source12','Source17');(H/'author-root18.py').write_text(s)
print('Delivery helpers and final root-source recipe prepared; acceptance still required.')
