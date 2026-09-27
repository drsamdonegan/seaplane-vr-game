from pathlib import Path
import json,hashlib
H=Path(__file__).parent;p=H/'visual-review.json';r=json.loads(p.read_text());names=['home_shore_wide','home_low_above','home_water']
r['persisted_views_reviewed']=[dict(file='persisted-'+n+'.png',sha256=hashlib.sha256((H/('persisted-'+n+'.png')).read_bytes()).hexdigest()) for n in names];p.write_text(json.dumps(r,indent=2))
