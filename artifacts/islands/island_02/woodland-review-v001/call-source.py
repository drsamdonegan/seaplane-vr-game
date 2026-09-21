from pathlib import Path
import json,subprocess,sys
H=Path(__file__).parent;R=H.parents[3];mode=sys.argv[1];assert mode in ('inspect','author','close');out=R/'gates/mcp/aaa91-woodland-source-1';out.mkdir(exist_ok=True);request=out/(mode+'-request.json');response=out/(mode+'-result.json');assert not response.exists()
helper=H/'source.py';request.write_text(json.dumps(dict(tool='execute_blender_code',arguments=dict(code='import runpy\nresult=runpy.run_path('+repr(str(helper))+')['+repr(mode)+']()'))));(out/(mode+'-executed.py')).write_bytes(helper.read_bytes())
r=subprocess.run([str(R/'.runtime_logs/blender-mcp-venv/Scripts/python.exe'),str(R/'scripts/mcp/blender_client.py'),'--request',str(request),'--output',str(response)],cwd=R,capture_output=True,text=True);print(r.stdout[-5000:]);print(r.stderr[-700:]);sys.exit(r.returncode)
