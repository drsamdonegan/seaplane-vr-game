from pathlib import Path
import hashlib,json,re,subprocess
ROOT=Path.cwd()
AUDIT=ROOT/'docs/audits/2026-09-07-mooring-component'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
d=read(AUDIT/'payloads.json');rows=d['payloads']
proc=subprocess.Popen(['git','cat-file','--batch'],cwd=ROOT,stdin=subprocess.PIPE,stdout=subprocess.PIPE)
count=0;lfs=0
def index_hash(path,expected,size):
 global lfs
 proc.stdin.write((':'+path+'\n').encode());proc.stdin.flush()
 header=proc.stdout.readline().decode().strip().split();assert len(header)==3,header
 content=proc.stdout.read(int(header[2]));assert proc.stdout.read(1)==b'\n'
 if content.startswith(b'version https://git-lfs.github.com/spec/v1\n'):
  text=content.decode();oid=re.search(r'oid sha256:([0-9a-f]{64})',text).group(1)
  declared=int(re.search(r'size (\d+)',text).group(1));assert oid==expected and declared==size,(path,oid,expected)
  gitdir=Path(subprocess.check_output(['git','rev-parse','--git-common-dir'],cwd=ROOT).decode().strip())
  if not gitdir.is_absolute():gitdir=ROOT/gitdir
  obj=gitdir/'lfs/objects'/oid[:2]/oid[2:4]/oid
  assert obj.is_file() and sha(obj)==expected and obj.stat().st_size==size
  lfs+=1
 else:assert hashlib.sha256(content).hexdigest()==expected and len(content)==size,path
for row in rows:
 path=AUDIT/row['path'];assert sha(path)==row['sha256']
 index_hash(path.relative_to(ROOT).as_posix(),row['sha256'],row['bytes']);count+=1
for path,expected in d['active_sources'].items():
 assert sha(ROOT/path)==expected,path
 index_hash(path,expected,(ROOT/path).stat().st_size)
asset='unreal/SeaplaneVR/Content/SeaplaneVR/Fixtures/Journey/DA_JourneyFixtureAircraft.uasset'
index_hash(asset,'8256bc40f77351a2515afc804177545d5440a7eb7ad163e49d35fcf761fb2611',(ROOT/asset).stat().st_size)
proc.stdin.close();proc.wait(timeout=10);assert proc.returncode==0
content=ROOT/'unreal/SeaplaneVR/Content'
assert {p.relative_to(content).as_posix():sha(p) for p in content.rglob('*') if p.is_file() and p.suffix in ('.uasset','.umap','.uexp','.ubulk')}==read(ROOT/d['content_baseline'])['content_after']
assert all(sha(ROOT/p)==h for p,h in read(AUDIT/'raw/gates/p3-mooring-component/unrelated-before.json').items())
r=read(AUDIT/'verification.json');r.update(git_index_verified=True,index_payloads=count,index_lfs_payloads=lfs,index_active_sources=len(d['active_sources']),saved_asset_index_verified=True)
(AUDIT/'verification.json').write_bytes((json.dumps(r,indent=2)+'\n').encode())
print(json.dumps(r,indent=2))
