from pathlib import Path
import json,subprocess,sys
H=Path(__file__).parent;R=H.parents[3]
for name in sys.argv[1:]:
 file,function=name.split(':');request=H/(file+'-'+function+'-request.json');response=H/(file+'-'+function+'-response.json')
 code="import runpy; print(runpy.run_path("+repr(str(H/(file+'.py')))+")["+repr(function)+"]())"
 request.write_text(json.dumps(dict(tool='execute_blender_code',arguments=dict(code=code))))
 subprocess.run([str(R/'.runtime_logs/blender-mcp-venv/Scripts/python.exe'),str(R/'scripts/mcp/blender_client.py'),'--request',str(request),'--output',str(response)],check=True)
