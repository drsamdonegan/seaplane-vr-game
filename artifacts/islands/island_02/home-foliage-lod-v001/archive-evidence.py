from pathlib import Path
import json,hashlib,zipfile
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
gate=R/'gates/mcp/aaa189-home-foliage-native-1';runtime=R/'gates/journey-package/runtime-aaa189-foliage-profile-1'
groups={'native-evidence':[p for p in gate.rglob('*') if p.is_file()], 'package-evidence':[runtime/n for n in ['game.log','launch.json','result.json','review-plan.json','Binaries/commands.txt']]}
for name,files in groups.items():
    archive=H/(name+'.zip');assert not archive.exists();rows=[]
    with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for p in files:
            arc=p.relative_to(R).as_posix();z.write(p,arc);rows.append(dict(path=arc,bytes=p.stat().st_size,sha256=sha(p)))
    with zipfile.ZipFile(archive) as z:
        for row in rows:assert hashlib.sha256(z.read(row['path'])).hexdigest()==row['sha256']
    (H/(name+'-manifest.json')).write_text(json.dumps(dict(archive=archive.name,bytes=archive.stat().st_size,sha256=sha(archive),files=rows),indent=2)+'\n');print(name,len(rows),archive.stat().st_size)
