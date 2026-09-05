"""Serial official Blender Lab MCP calls with persisted request and response."""
from pathlib import Path
import json, subprocess, sys
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CLIENT_PY = Path('C:/Users/User/Desktop/seaplane-vr-game/.runtime_logs/blender-mcp-venv/Scripts/python.exe')

def call(label, code):
    folder = HERE / 'mcp'
    folder.mkdir(exist_ok=True)
    request, response = folder / (label+'-request.json'), folder / (label+'-result.json')
    assert not request.exists() and not response.exists(), 'Preserve prior MCP evidence'
    request.write_text(json.dumps({'tool':'execute_blender_code','arguments':{'code':code}}, indent=2)+'\n')
    p = subprocess.run([str(CLIENT_PY), str(ROOT/'scripts/mcp/blender_client.py'), '--request', str(request), '--output', str(response)], capture_output=True, text=True)
    if p.returncode:
        print(p.stdout[-2000:]); print(p.stderr[-2000:]); raise SystemExit(p.returncode)
    value = json.loads(response.read_text())
    structured = value.get('structuredContent', value)
    print(json.dumps(structured, indent=2))
    if structured.get('status') != 'ok':
        raise SystemExit(1)

if __name__ == '__main__':
    label, stage, *args = sys.argv[1:]
    code = "import importlib.util\np="+repr(str(HERE/'author_scatter.py'))+"\ns=importlib.util.spec_from_file_location('navigation_scatter_author',p)\nm=importlib.util.module_from_spec(s);s.loader.exec_module(m)\nresult=m."+stage+'('+','.join(repr(x) for x in args)+')'
    call(label, code)
