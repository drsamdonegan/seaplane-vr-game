from pathlib import Path
import json,runpy,os
H=Path(__file__).parent
def run():
    assert os.getpid()==19768;author=runpy.run_path(str(H/'author.py'))['run'];rows=[]
    for index in range(18):
        path=H/('crown-%02d-v002'%index)/'source.json'
        row=json.loads(path.read_text()) if path.exists() else author(index)
        rows.append(row);(H/'family-progress.json').write_text(json.dumps(dict(result='AUTHORING',completed=len(rows),total=18),indent=2))
    (H/'family-source.json').write_text(json.dumps(rows,indent=2))
    return dict(result='FAR_CROWN_FAMILY_AUTHORED',variants=len(rows),total_triangles=sum(r['card_triangles'] for r in rows))
