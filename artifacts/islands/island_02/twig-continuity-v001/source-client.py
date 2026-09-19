from pathlib import Path
import subprocess,sys,json
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;C=R/'gates/mcp/aaa34-twig-source-1';PY=R/'.runtime_logs/blender-mcp-venv/Scripts/python.exe'
arguments=sys.argv[1:]
if arguments==['ALL_REMAINING']:
 arguments=[x['name']+':'+mode for x in json.loads((H/'variants.json').read_text())['variants'] if not (H/x['name']/'manifest.json').exists() for mode in ('inspect','author','export')]
for argument in arguments:
 name,mode=argument.split(':');tag=name+'-'+mode;request=C/(tag+'-request.json');output=C/(tag+'-result.json');assert not output.exists()
 code="import runpy\nresult=runpy.run_path("+repr(str(H/'source.py'))+")["+repr(mode+'_variant')+"]("+repr(name)+")"
 request.write_text(json.dumps(dict(tool='execute_blender_code',arguments=dict(code=code)),indent=2)+'\n')
 with (C/(tag+'-client.log')).open('w') as log:run=subprocess.run([str(PY),'-X','utf8','-B',str(R/'scripts/mcp/blender_client.py'),'--request',str(request),'--output',str(output)],stdout=log,stderr=subprocess.STDOUT,cwd=R)
 data=json.loads(output.read_text());structured=data.get('structuredContent',{});assert run.returncode==0 and not data.get('isError') and structured.get('status')=='ok',str(output)
 print(json.dumps(dict(name=name,mode=mode,result=structured.get('result',{}).get('result'))),flush=True)
