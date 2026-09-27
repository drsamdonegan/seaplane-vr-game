"""Archive exact native buffers and the three closed owned-process records."""
from pathlib import Path
import json,hashlib,zipfile
R=Path('C:/Users/User/Desktop/seaplane-vr-game'); H=Path(__file__).parent
def sha(p):
    with p.open('rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()
groups={'native-buffers':[(p,p.relative_to(H).as_posix()) for p in sorted(H.glob('aaa190-*/*.bin'))], 'native-evidence':[]}
for gate in ['aaa190-distant-branches-source-1','aaa190-distant-branches-native-1','aaa190-distant-branches-native-2']:
    for p in sorted((R/'gates/mcp'/gate).rglob('*')):
        if p.is_file(): groups['native-evidence'].append((p,p.relative_to(R).as_posix()))
for name,files in groups.items():
    assert files
    archive=H/(name+'.zip'); assert not archive.exists(); rows=[]
    with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for p,arc in files: z.write(p,arc); rows.append(dict(path=arc,bytes=p.stat().st_size,sha256=sha(p)))
    with zipfile.ZipFile(archive) as z:
        for row in rows: assert hashlib.sha256(z.read(row['path'])).hexdigest()==row['sha256']
    result=dict(archive=archive.name,sha256=sha(archive),bytes=archive.stat().st_size,files=rows)
    (H/(name+'-manifest.json')).write_text(json.dumps(result,indent=2)+'\n'); print(name,len(rows),result['bytes'])
