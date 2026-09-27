"""Preserve owned runtime/build receipts and commands; raw PNGs stay in their D gate."""
from pathlib import Path
import hashlib,json,zipfile
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
targets=['runtime-aaa191-foliage-velocity-1','runtime-aaa191-velocity-motion-1',
    'build-new-island-velocity-1','runtime-aaa191-velocity-delivery-1']
paths=[]
for name in targets:
 gate=R/'gates/journey-package'/name
 paths.extend(p for p in gate.iterdir() if p.is_file())
 if (gate/'Binaries').is_dir():paths.extend((gate/'Binaries').glob('*.txt'))
 # Fixed-view CSVs have already been copied to the stage. Preserve moving camera CSVs here.
 if name=='runtime-aaa191-velocity-motion-1':paths.extend((gate/'User/Saved/Profiling/CSV').glob('*.csv'))
paths=sorted(set(paths));rows=[];output=H/'runtime-build-evidence.zip';assert not output.exists()
with zipfile.ZipFile(output,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
 for p in paths:
    name=p.relative_to(R).as_posix();digest=sha(p);z.write(p,name)
    rows.append(dict(path=name,bytes=p.stat().st_size,sha256=digest))
with zipfile.ZipFile(output) as z:
 assert z.testzip() is None
 for row in rows:assert hashlib.sha256(z.read(row['path'])).hexdigest()==row['sha256']
proof=dict(result='OWNED_RUNTIME_BUILD_EVIDENCE_ARCHIVED',archive=output.name,sha256=sha(output),files=rows,
    raw_motion_images='720 exact PNGs retained in D-backed runtime-aaa191-velocity-motion-1/Frames, individually hashed in motion-verification.json. Four encoded viewing clips are tracked in this stage. Raw PNGs are not duplicated into this ZIP.')
(H/'evidence-manifest.json').write_text(json.dumps(proof,indent=2)+'\n')
print(len(rows),'files archived and independently verified')
