from pathlib import Path
import py_compile
H=Path(__file__).parent;f=H/'native-pilot.py';code=f.read_text();old=(H.with_name('woodland-review-v001')/'native-isolated.py').read_text()
start=old.index("    for row in source['placements']:by.setdefault")
end=old.index("    s['selected']=True;r.update(result='UNDERSTOREY2_APPLIED'",start)
addition="    assert U.EditorLoadingAndSavingUtils.load_map(canonical);s.update(map=canonical,new=[],selected=False);V.C.equal(observe(),s['before'],'Canonical baseline before in-place batch integration');by={};groups=[]\n"+old[start:end]+"    s['selected']=True;scope();V.C.equal(observe(),expected,'Selected study reproduced in existing production map')\n"
needle="    expected=json.loads(cleanpath(json.dumps(observe())))\n"
assert code.count(needle)==1;code=code.replace(needle,needle+addition)
code=code.replace("assert not backup.exists();backup.write_bytes(file.read_bytes());assert N.sha(backup)","assert backup.exists();assert N.sha(file)==N.sha(backup);assert N.sha(backup)")
code=code.replace("assert U.EditorLoadingAndSavingUtils.save_map(ed.get_editor_world(),canonical)","assert N.sha(built)==read(P/'production-manifest.json')['built_data_sha256'];assert level.save_current_level()")
f.write_text(code);py_compile.compile(str(f),doraise=True)
print('Promotion revised to in-place batch integration; source helpers retained')
