"""Run a stage entry point through the official Blender MCP connector."""
from pathlib import Path
import json,sys,subprocess
H=Path(__file__).parent;R=H.parents[3];name=sys.argv[1];fn=sys.argv[2] if len(sys.argv)>2 else 'main'
code=f"import runpy\nresult=runpy.run_path({str(H/(name+'.py'))!r})[{fn!r}]()"
q=H/(name+'-request.json');q.write_text(json.dumps(dict(tool='execute_blender_code',arguments=dict(code=code))))
raise SystemExit(subprocess.call([sys.executable,str(R/'scripts/mcp/blender_client.py'),'--request',str(q),'--output',str(H/(name+'-response.json'))]))
