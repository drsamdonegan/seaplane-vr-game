"""Version package/runtime helpers for the integrated understorey revision."""
from pathlib import Path
import json,hashlib,shutil,py_compile
H=Path(__file__).parent;P=H.with_name('camp-review-v001');R=H.parents[3]
files=['build-owned.ps1','prepare-runtime.py','capture-runtime.ps1','summarize-runtime.py','prepare-motion-chain.py','capture-motion-runtime.ps1','verify-motion.py','verify-cook.py','reverify-package.py','verify-runtime-startup.py','check-combat-startup.py','restore-build-logs.ps1','verify-preservation.py','select-build.py']
for name in files:
    target=H/name;assert not target.exists()
    text=(P/name).read_text().replace('new-island-camp-geometry-1-recovered','new-island-understorey-1').replace('new-island-camp-geometry-1','new-island-understorey-1').replace('runtime-camp-geometry-','runtime-understorey-').replace('aaa90-camp-package-1','aaa92-woodland-package-1')
    if name=='prepare-runtime.py':
        text=text.replace('commands=[]; records=[]',"views.update(json.loads((H/'views.json').read_text()))\ncommands=[]; records=[]")
    if name=='verify-cook.py':
        text=text.replace('==622','==625').replace('actors=622','actors=625')
        text=text.replace("a['label'].startswith('Island02_Canopy_')","a['label'].startswith(('Island02_Canopy_','Island02_Understorey02_'))")
        text=text.replace('len(canopy)==21','len(canopy)==24').replace('==1337','==1757').replace('plants=1337','plants=1757')
    if name=='verify-motion.py':
        text=text.replace("('approach','orbit')","('approach','close')")
    if name=='prepare-motion-chain.py':
        text=text.replace("[('approach','aaa90-motion-approach-1'),('orbit','aaa90-motion-orbit-3')]","[('approach','aaa91-isolated-motion-1'),('close','aaa92-shrub-close-motion-1')]")
        text=text.replace("aim=[249176,329880,260]", "local=([0,245,45] if kind=='approach' else json.loads((H/'views.json').read_text())['shrubs_top']['target']);aim=[234000+100*(.8*local[0]+.6*local[1]),312000+100*(-.6*local[0]+.8*local[1]),100*local[2]]")
        text=text.replace('per approach/orbit','per approach/close descent')
    if name=='select-build.py':
        text=text.replace('new-island-coastal-boulders-1','new-island-camp-geometry-1').replace('Same622actor world with Tent02 and Bedroll04','625actor world with420additional source-backed shrubs')
    if name=='verify-preservation.py':
        text=text.replace("'aaa89-camp-checkpoint/head-verified.json'", "'aaa89-camp-checkpoint/head-verified.json','aaa90-camp-checkpoint/head-verified.json','aaa91-woodland-checkpoint/head-verified.json'")
    target.write_text(text)
    if name.endswith('.py'):py_compile.compile(str(target),doraise=True)
control=R/'gates/mcp/aaa92-woodland-package-1';assert not control.exists();control.mkdir()
baseline=json.loads((H/'baseline.json').read_text());rows=[]
for name,digest in baseline['unrelated'].items():
    p=R/name;assert hashlib.sha256(p.read_bytes()).hexdigest()==digest,name
    rows.append(dict(path=name,sha256=digest))
    if name.endswith('OpenOrder.log'):
        target=control/'preserved'/name;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,target)
(control/'unrelated-before.json').write_text(json.dumps(rows,indent=2))
print('Package helpers and unrelated-log rollback prepared')
