from pathlib import Path
import json
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;C=R/'gates/mcp/aaa33-shelf-transition-source-1';C.mkdir(exist_ok=False)
(C/'launch.ps1').write_text((R/'gates/mcp/aaa30-reef-clusters-source-1/launch.ps1').read_text().replace('aaa30-reef-clusters-source-1','aaa33-shelf-transition-source-1'))
for mode in ('inspect','close'):(C/(mode+'-request.json')).write_text(json.dumps(dict(tool='execute_blender_code',arguments=dict(code="import runpy\nresult=runpy.run_path('D:/SeaplaneVR-Authoring/new-island/sources/shelf-transition-v001/source.py')['"+mode+"']()")),indent=2))
p=H/'inspection.json';r=json.loads(p.read_text());r['mesh_lod0_total_triangles']=r['sections'][0]['triangles']
for x in r['sections']:x.pop('triangles')
r['section_triangle_counts_note']='Original native inspection reported total LOD0 count per row; corrected to top-level total. Individual actual section counts are in section1/3/4.json.';p.write_text(json.dumps(r,indent=2))
print('Official Blender MCP inspection request prepared')
