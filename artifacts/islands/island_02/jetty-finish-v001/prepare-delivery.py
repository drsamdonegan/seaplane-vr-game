"""Prepare a new review archive; keep the previous launchers until it is verified."""
from pathlib import Path
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;P=H.with_name('leaf-shade-v001')
for name in ['prepare-runtime.py','capture-runtime.ps1','summarize-runtime.py','verify-runtime-startup.py','verify-cook.py','reverify-package.py','select-build.py']:
    text=(P/name).read_text().replace('new-island-leaf-shade-2','new-island-jetty-finish-1').replace('runtime-leaf-shade-review-1','runtime-jetty-finish-review-1').replace('new-island-water-bake-1','new-island-leaf-shade-2')
    text=text.replace('Source-shaded canopy and refreshed lagoon reflection review build','Rounded barrel, rope and fender surface review build')
    if name=='prepare-runtime.py':
        pos=text.index("t=json.loads")
        text=text[:pos]+"views.update(jetty_close=dict(position=[4,219,1.55],target=[0,220,.15]),jetty_deck=dict(position=[.7,211,2.1],target=[0,222,.45]))\n\n"+text[pos:]
    if name=='verify-cook.py':text=text.replace("read(H/'surface-fields-verified.json')","read(H.with_name('leaf-shade-v001')/'surface-fields-verified.json')")
    assert not (H/name).exists();(H/name).write_text(text.rstrip()+'\n')
C=R/'gates/mcp/aaa20-jetty-finish-package-1';C.mkdir()
for name in ['build.ps1','restore-generated-logs.py']:
    text=(R/'gates/mcp/aaa19-leaf-shade-package-2'/name).read_text().replace('new-island-leaf-shade-2','new-island-jetty-finish-1').replace('island_02/leaf-shade-v001','island_02/jetty-finish-v001')
    (C/name).write_text(text.rstrip()+'\n')
C=R/'gates/mcp/aaa20-jetty-finish-reopen-1';C.mkdir()
(C/'launch.ps1').write_text((R/'gates/mcp/aaa20-jetty-finish-native-2/launch.ps1').read_text().replace('aaa20-jetty-finish-native-2',C.name).rstrip()+'\n')
print('Fresh verification and delivery helpers prepared.')
