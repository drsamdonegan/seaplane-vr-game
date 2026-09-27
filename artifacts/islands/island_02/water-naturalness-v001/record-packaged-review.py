"""Call only after all six delivered images have actually been inspected."""
from pathlib import Path
import json,hashlib
H=Path(__file__).parent
runtime=json.loads((H/'runtime-verification.json').read_text(encoding='utf-8'))
findings=json.loads((H/'packaged-findings.json').read_text(encoding='utf-8'))
assert runtime['result']=='PACKAGED_SCENERY_CAPTURED' and runtime['exit_code']==0
assert findings['reviewed'] and len(runtime['views'])==6 and findings['findings']
review=json.loads((H/'visual-review.json').read_text(encoding='utf-8'));views=[]
for row in runtime['views']:
    file='delivered-'+row['name']+'.png'
    with (H/file).open('rb') as f:digest=hashlib.file_digest(f,'sha256').hexdigest()
    assert digest==row['sha256'];views.append(dict(name=row['name'],file=file,sha256=digest))
review.update(result='SAVED_AND_PACKAGED_NATURAL_TWO_ISLAND_WATER_REVIEWED',packaged_review_pending=False,packaged_views_reviewed=views,packaged_findings=findings['findings'])
(H/'visual-review.json').write_text(json.dumps(review,indent=2)+'\n',encoding='utf-8')
print('Six actual packaged views and findings recorded.')
