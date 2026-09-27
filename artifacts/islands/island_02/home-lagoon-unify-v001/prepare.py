from pathlib import Path
import hashlib,json,subprocess
H=Path(__file__).parent;R=H.parents[3];P=H.with_name('home-shore-foot-v001')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
old=json.loads((P/'before.json').read_text());paths=list(old['files']);before={p:sha(R/p) for p in paths}
assert before['scripts/game/new_island_rock_patch_native.py']==sha(H/'dispatcher.before.py')
(H/'before.json').write_text(json.dumps(dict(previous_turn='PROGRESS',head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip(),files=before,scope='Coherent home lagoon limestone joins and timber approach dressing'),indent=2))
p=R/'scripts/game/new_island_rock_patch_native.py';text=p.read_text();needle="    sub='rock-patch-v007'"
insert="""    if mode.startswith('HOME_UNIFY1_'):
        path=N.ROOT/'artifacts/islands/island_02/home-lagoon-unify-v001/native.py'
        spec=i.spec_from_file_location('_home_unify207',path);m=i.module_from_spec(spec);spec.loader.exec_module(m)
        return m.main(N,mode.removeprefix('HOME_UNIFY1_'),run_id)
"""
assert needle in text;p.write_text(text.replace(needle,insert+needle),newline='\n')
cap=(P/'capture.py').read_text().replace('HOME_SHORE_FOOT1_','HOME_UNIFY1_').replace('aaa206','aaa207');(H/'capture.py').write_text(cap)
p=R/'docs/goals/GAME-STATE.md';text=p.read_text(encoding='utf-8');marker='**AAA206 DELIVERED'
block='''**AAA207 ACTIVE — coherent home lagoon cliff joins and timber approach.**
Previous turn PROGRESS:7e0cfb9095c805125699e9770ec13eb0ff8560f3.
H207=artifacts/islands/island_02/home-lagoon-unify-v001 (D-backed).
Editor21564 owned by launch-editor.ps1/session21967. Fresh native inspection first;
inspect rendered walls AND collision backing before source changes. H206 remains
the delivered package and saved baseline. No flight tests. Preserve unrelated work.
Next: inspect shared boundaries/upper smooth bands, author coherent geology, and
remove only pebble instances intersecting the home wooden approach. Actual views
must show the improvement before saving/delivery. NI-AAA remains incomplete.

'''
assert marker in text;p.write_text(text.replace(marker,block+marker,1),encoding='utf-8')
print('H207 bounded stage prepared')
