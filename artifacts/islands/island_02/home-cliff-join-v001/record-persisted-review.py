from pathlib import Path
import json,hashlib
H=Path(__file__).absolute().parent
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
p=H/'visual-review.json';r=json.loads(p.read_text());assert r['native_accepted_for_delivery'] and r['packaged_review_pending']
r['persisted_views_reviewed']=[dict(file=n,sha256=sha(H/n)) for n in ['persisted-buttress_coast.png','persisted-small_aerial.png','persisted-small_beach.png']]
r['persisted_findings']='Saved/reopened larger cliff keeps the softened join. Small island aerial still shows the enclosed lagoon, arch and perimeter rocks; beach view retains clear cyan shallows, limestone layers, sand, tent and short barrel jetty.'
r['static_check_corrections']='Harness now includes coastal COLQ/COLV labels and casts from the authored outward normal after reflecting Blender Y. Native inspection confirmed lower coast is intentionally one-sided: reverse-direction diagnostic hit within0.0003cm. Scene collision settings unchanged. Final2150 exterior surface checks pass.'
p.write_text(json.dumps(r,indent=2)+'\n');print('Recorded three personally reviewed persisted views.')
