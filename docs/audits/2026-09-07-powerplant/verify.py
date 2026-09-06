"""Verify retained disk files and the actual Git index, including LFS when present."""
from pathlib import Path
import hashlib,json,subprocess
OUT=Path(__file__).resolve().parent;ROOT=OUT.parents[2]
def sha(data):return hashlib.sha256(data).hexdigest()
m=json.loads((OUT/'manifest.json').read_text(encoding='utf-8'))
common=Path(subprocess.check_output(['git','rev-parse','--git-common-dir'],cwd=ROOT,text=True).strip())
if not common.is_absolute():common=ROOT/common
rows=[]
for row in m['files']:
 p=OUT/row['path'];data=p.read_bytes();assert len(data)==row['bytes'] and sha(data)==row['sha256'],str(p)
 rel=p.relative_to(ROOT).as_posix();index=subprocess.check_output(['git','show',':'+rel],cwd=ROOT)
 kind='ordinary'
 if index.startswith(b'version https://git-lfs.github.com/spec/v1\n'):
  fields=dict(line.split(' ',1) for line in index.decode().strip().splitlines());oid=fields['oid'].removeprefix('sha256:');assert oid==row['sha256'] and int(fields['size'])==row['bytes']
  index=(common/'lfs/objects'/oid[:2]/oid[2:4]/oid).read_bytes();kind='lfs'
 assert len(index)==row['bytes'] and sha(index)==row['sha256'], 'Git index differs: '+rel
 rows.append({'path':row['path'],'sha256':row['sha256'],'storage':kind})
assert len(rows)==m['count'] and sum(r['bytes'] for r in m['files'])==m['bytes']
report={'result':'PASS','scope':'all manifest payloads match disk and actual Git-index bytes','count':len(rows),'bytes':m['bytes'],'files':rows}
(OUT/'index-verification.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8',newline='')
print({k:v for k,v in report.items() if k!='files'})