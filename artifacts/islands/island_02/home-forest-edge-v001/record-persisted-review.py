from pathlib import Path
import json,hashlib
H=Path(__file__).absolute().parent
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
p=H/'visual-review.json';r=json.loads(p.read_text());assert r['native_accepted_for_delivery'] and r['packaged_review_pending']
r['persisted_views_reviewed']=[dict(file=n,sha256=sha(H/n)) for n in ['persisted-forest_edge_near.png','persisted-small_aerial.png','persisted-small_beach.png']]
r['persisted_findings']='Saved/reopened forest-edge shrub pockets retained; smaller island lagoon, beach and jetty unchanged in the actual views.'
p.write_text(json.dumps(r,indent=2)+'\n');print('Recorded three personally reviewed persisted views.')
