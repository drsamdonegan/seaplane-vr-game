from pathlib import Path
import subprocess,sys,json
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;C=R/'gates/mcp/aaa46-reef-bed-source-1';PY=R/'.runtime_logs/blender-mcp-venv/Scripts/python.exe'
mode=sys.argv[1];script,function={'author':('author.py','main'),'verify':('verify-source.py','main'),'close':('source.py','close')}[mode];request=C/(mode+'-request.json');output=C/(mode+'-result.json');assert not output.exists()
code='import runpy\nresult=runpy.run_path('+repr(str(H/script))+')['+repr(function)+']()';request.write_text(json.dumps(dict(tool='execute_blender_code',arguments=dict(code=code)),indent=2)+'\n')
with (C/(mode+'-client.log')).open('w') as log:run=subprocess.run([str(PY),'-X','utf8','-B',str(R/'scripts/mcp/blender_client.py'),'--request',str(request),'--output',str(output)],stdout=log,stderr=subprocess.STDOUT,cwd=R)
data=json.loads(output.read_text());assert run.returncode==0 and not data.get('isError') and data.get('structuredContent',{}).get('status')=='ok',str(output);print(json.dumps(data['structuredContent']))
