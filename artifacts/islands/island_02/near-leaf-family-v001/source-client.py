from pathlib import Path
import subprocess,sys,json
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent
PY=R/'.runtime_logs/blender-mcp-venv/Scripts/python.exe'
for item in sys.argv[1:]:
    parts=item.split(':');mode=parts[0];name=parts[1] if len(parts)>1 else '';label=item.replace(':','-')
    request=H/(label+'-request.json');output=H/(label+'-response.json');assert not output.exists()
    code='import runpy\nresult=runpy.run_path('+repr(str(H/'source.py'))+')['+repr(mode)+']('+ (repr(name) if name else '') +')'
    request.write_text(json.dumps(dict(tool='execute_blender_code',arguments=dict(code=code)),indent=2)+'\n')
    (H/(label+'-executed-source.py')).write_bytes((H/'source.py').read_bytes())
    with (H/(label+'-client.log')).open('w') as log:
        run=subprocess.run([str(PY),'-X','utf8','-B',str(R/'scripts/mcp/blender_client.py'),'--request',str(request),'--output',str(output)],stdout=log,stderr=subprocess.STDOUT,cwd=R)
    data=json.loads(output.read_text());structured=data.get('structuredContent',{})
    assert run.returncode==0 and not data.get('isError') and structured.get('status')=='ok',str(output)
    print(json.dumps(structured.get('result',{})),flush=True)
