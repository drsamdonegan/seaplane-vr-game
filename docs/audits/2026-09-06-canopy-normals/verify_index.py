from pathlib import Path
import hashlib,json,re,subprocess
root=Path.cwd();archive=root/'docs/audits/2026-09-06-canopy-normals'
manifest=json.loads((archive/'manifest.json').read_text(encoding='utf-8'))
rows=[{'path':(archive/r['path']).relative_to(root).as_posix(),'sha256':r['sha256'],'bytes':r['bytes']} for r in manifest['payloads']]
rows += [{'path':'unreal/SeaplaneVR/Content/'+p,'sha256':h,'bytes':(root/'unreal/SeaplaneVR/Content'/p).stat().st_size} for p,h in manifest['saved_files'].items()]
proc=subprocess.Popen(['git','cat-file','--batch'],stdin=subprocess.PIPE,stdout=subprocess.PIPE)
lfs_root=Path(subprocess.check_output(['git','rev-parse','--git-path','lfs/objects'],text=True).strip())
ordinary=lfs=0
for row in rows:
    proc.stdin.write((':'+row['path']+'\n').encode());proc.stdin.flush()
    header=proc.stdout.readline().split();assert len(header)==3 and header[1]==b'blob',header
    raw=proc.stdout.read(int(header[2]));assert proc.stdout.read(1)==b'\n'
    if raw.startswith(b'version https://git-lfs.github.com/spec/v1\n'):
        oid=re.search(rb'oid sha256:([0-9a-f]{64})\n',raw).group(1).decode()
        size=int(re.search(rb'size (\d+)\n',raw).group(1))
        assert oid==row['sha256'] and size==row['bytes'],row['path']
        local=lfs_root/oid[:2]/oid[2:4]/oid
        with local.open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==oid
        lfs+=1
    else:
        assert hashlib.sha256(raw).hexdigest()==row['sha256'] and len(raw)==row['bytes'],row['path']
        ordinary+=1
proc.stdin.close();assert proc.wait()==0
result={'status':'PASS_EXACT_INDEX_PAYLOADS','ordinary':ordinary,'lfs':lfs,'total':len(rows)}
Path('gates/p3-canopy-normals-index-check.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
print(json.dumps(result))
