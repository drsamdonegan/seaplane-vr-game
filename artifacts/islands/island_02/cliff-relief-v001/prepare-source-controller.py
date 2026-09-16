from pathlib import Path
import json,shutil,subprocess
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent
name='aaa03-cliff-relief-source-1';data=Path('D:/SeaplaneVR-Authoring/new-island')/name
assert not data.exists();data.mkdir()
subprocess.run(['powershell','-NoProfile','-Command',f"New-Item -ItemType Junction -Path '{ROOT/'gates/mcp'/name}' -Target '{data}' | Out-Null"],check=True)
prior=ROOT/'gates/mcp/aaa04-cove-retention-source-1'
shutil.copy2(prior/'invoke.py',data/'invoke.py')
(data/'launch.ps1').write_text((prior/'launch.ps1').read_text().replace('aaa04-cove-retention-source-1',name))
def req(name,code):
    (data/(name+'-input.json')).write_text(json.dumps(dict(tool='execute_blender_code',arguments=dict(code=code)),indent=2)+'\n')
req('inspect',"import bpy,os; result=dict(pid=os.getpid(),file=bpy.data.filepath,dirty=bpy.data.is_dirty,objects=len(bpy.data.objects)))".replace('objects)))','objects))'))
source=H.with_name('canopy-v026')/'DriftwoodCove_Canopy.blend'
req('open',f"import bpy,hashlib; from pathlib import Path; p=Path({str(source)!r}); assert not bpy.data.is_dirty and hashlib.sha256(p.read_bytes()).hexdigest()=='6237d61d8cbe5f59bfa28ce8123664a39bc24e86b4dbf812ab35218fbe54159a'; bpy.ops.wm.open_mainfile(filepath=str(p),use_scripts=False,load_ui=False); result=dict(file=bpy.data.filepath,dirty=bpy.data.is_dirty,objects=len(bpy.data.objects))")
req('source-inspect',f"import runpy; result=runpy.run_path({str(H/'inspect-source.py')!r})['run']()")
print(data)
