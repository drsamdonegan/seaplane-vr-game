from pathlib import Path
H=Path(__file__).absolute().parent;P=H.with_name('home-cliff-structure-v001')
for name in ['prepare-runtime.py','launch-runtime.ps1','finish-delivery.py','select-delivery.py','audit-closure.py','restore-build-logs.py','stage-scoped.py']:
 text=(P/name).read_text().replace('aaa229','aaa230').replace('H229','H230').replace('home-cliff-structure-1','home-cliff-join-1').replace('CLIFF_STRUCTURE','CLIFF_JOIN').replace('WALL_RENDER_SOURCE_FIDELITY_PASS','JOINED_RENDER_SOURCE_FIDELITY_PASS').replace('pid=4960','pid=13972').replace("P=H.with_name('home-wooded-relief-v001')","P=H.with_name('home-cliff-structure-v001')").replace('quieter irregular upper cliff improvement','coherent upper/lower cliff join improvement')
 out=H/name;assert not out.exists();out.write_text(text)
print('Prepared scoped delivery helpers; none executed.')
