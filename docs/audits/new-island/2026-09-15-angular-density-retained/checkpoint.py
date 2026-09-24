"""Explicit-path checkpoint; verify committed content and LFS payloads against files."""
from pathlib import Path
import ast,hashlib,json,subprocess,sys
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game')
CONTROL=Path(__file__).resolve().parent
AUDIT=ROOT/'docs/audits/new-island/2026-09-15-angular-density-retained'
MANIFEST=json.loads((AUDIT/'manifest.json').read_text())
MANIFEST['retained_files']=[MANIFEST['map'],*MANIFEST['selectors']]

def git(*args):
    return subprocess.run(['git',*args],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,check=True).stdout

def sha(data):return hashlib.sha256(data).hexdigest()

def verify(path,ref):
    actual=(ROOT/path).read_bytes();saved=git('show',f'{ref}:{path}')
    if saved.startswith(b'version https://git-lfs.github.com/spec/v1\n'):
        values=saved.decode().splitlines();oid=next(x.split('sha256:')[1] for x in values if x.startswith('oid '));size=int(next(x[5:] for x in values if x.startswith('size ')))
        assert size==len(actual) and oid==sha(actual),(path,'Pointer differs from working payload')
        obj=ROOT/'.git/lfs/objects'/oid[:2]/oid[2:4]/oid
        assert obj.stat().st_size==size and sha(obj.read_bytes())==oid,(path,'LFS payload missing or incorrect')
        return dict(path=path,lfs=True,sha256=oid,bytes=size,comparison='Exact LFS payload')
    normalized=actual.replace(b'\r\n',b'\n') if path in ('.gitattributes','docs/goals/GAME-STATE.md') else actual
    assert saved==normalized,(path,'Git text bytes differ from declared normalization')
    return dict(path=path,lfs=False,sha256=sha(saved),working_sha256=sha(actual),bytes=len(actual),comparison='CRLF to LF' if actual!=saved else 'exact')

def main():
    phase=sys.argv[1]
    if phase=='stage':
        assert not git('diff','--cached','--name-only').strip(),'Preserve existing staged work'
        paths={x['path'] for k in ('source_files','native_assets','comparison_images') for x in MANIFEST[k]}
        paths.update(str(p.relative_to(ROOT)).replace('\\','/') for p in AUDIT.iterdir() if p.is_file())
        paths.update(x['path'] for x in MANIFEST['retained_files'])
        paths.update(['.gitattributes','docs/goals/GAME-STATE.md','scripts/game/new_island_rock_patch_native.py','scripts/game/archive_new_island_angular_density.py'])
        paths=sorted(paths)
        for path in paths:
            assert (ROOT/path).is_file()
            if path.endswith('.py'):ast.parse((ROOT/path).read_text(),filename=path)
        for row in MANIFEST['retained_files']:assert sha((ROOT/row['path']).read_bytes())==row['sha256']
        for section in ('source_files','native_assets','comparison_images'):
            for row in MANIFEST[section]:assert sha((ROOT/row['path']).read_bytes())==row['sha256']
        (CONTROL/'paths.json').write_text(json.dumps(paths,indent=2)+'\n')
        (CONTROL/'pathspec.nul').write_bytes(b'\0'.join(p.encode() for p in paths)+b'\0')
        git('add','-f','--pathspec-from-file='+str(CONTROL/'pathspec.nul'),'--pathspec-file-nul')
        actual=git('diff','--cached','--name-only','-z').decode().split('\0');assert sorted(x for x in actual if x)==paths
        git('diff','--cached','--check')
        records=[verify(p,'') for p in paths]
        (CONTROL/'staged-verification.json').write_text(json.dumps(dict(result='STAGED_BYTES_AND_LFS_PAYLOADS_VERIFIED',files=records,retained_files=MANIFEST['retained_files'],manifest_sha256=sha((AUDIT/'manifest.json').read_bytes())),indent=2)+'\n')
        print(json.dumps(dict(result='STAGED_VERIFIED',files=len(records),lfs_files=sum(x['lfs'] for x in records),lfs_bytes=sum(x['bytes'] for x in records if x['lfs'])),indent=2))
    elif phase=='commit':
        check=json.loads((CONTROL/'staged-verification.json').read_text());paths=json.loads((CONTROL/'paths.json').read_text())
        assert [verify(p,'') for p in paths]==check['files']
        assert sorted(x for x in git('diff','--cached','--name-only','-z').decode().split('\0') if x)==paths
        git('diff','--cached','--check')
        message='Retain lighter limestone crest with supported natural canopy'
        output=git('commit','-m',message).decode();head=git('rev-parse','HEAD').decode().strip()
        records=[verify(p,'HEAD') for p in paths];assert records==check['files']
        for row in MANIFEST['retained_files']:assert sha((ROOT/row['path']).read_bytes())==row['sha256']
        result=dict(result='SCOPED_COMMIT_AND_RETAINED_V29_CANOPY20_VERIFIED',head=head,scoped_files=len(paths),lfs_files=sum(x['lfs'] for x in records),lfs_bytes=sum(x['bytes'] for x in records if x['lfs']),raw_archive_sha256=MANIFEST['raw_archive']['sha256'],source_native_manifest_sha256=check['manifest_sha256'],retained_files=MANIFEST['retained_files'],files=records,goal_status='active',canonical_native_retained=True,whitespace_check='PASS')
        (CONTROL/'head-verification.json').write_text(json.dumps(result,indent=2)+'\n')
        (CONTROL/'commit.json').write_text(json.dumps(dict(head=head,output=output),indent=2)+'\n')
        print(json.dumps({k:v for k,v in result.items() if k not in ('files','retained_files')},indent=2))
    else:raise ValueError(phase)

if __name__=='__main__':main()
