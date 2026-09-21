"""Run a bounded operation through the documented official MCP CLI."""
from pathlib import Path
import json,subprocess,sys
H=Path(__file__).parent;R=H.parents[3];mode=sys.argv[1];assert mode in ('inspect','author','close','repair_inspect','repair');suffix=sys.argv[2] if len(sys.argv)>2 else '';assert suffix in ('','-2','-3');out=R/'gates/mcp/aaa89-camp-source-1';request=out/(mode+suffix+'-request.json');response=out/(mode+suffix+'-result.json');assert not response.exists();helper=H/(('repair-straps.py' if suffix=='-3' else 'repair.py') if mode.startswith('repair') else 'source.py');function='inspect' if mode=='repair_inspect' else mode
request.write_text(json.dumps(dict(tool='execute_blender_code',arguments=dict(code="import runpy\nresult=runpy.run_path("+repr(str(helper))+")["+repr(function)+"]()"))))
(out/(mode+suffix+'-executed.py')).write_bytes(helper.read_bytes())
r=subprocess.run([str(R/'.runtime_logs/blender-mcp-venv/Scripts/python.exe'),str(R/'scripts/mcp/blender_client.py'),'--request',str(request),'--output',str(response)],cwd=R,capture_output=True,text=True)
print(r.stdout[-5500:]);print(r.stderr[-1000:]);sys.exit(r.returncode)
