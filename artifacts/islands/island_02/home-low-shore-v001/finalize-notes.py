"""Persist the reviewed delivery and the next distinct art task."""
from pathlib import Path
import json

R = Path('C:/Users/User/Desktop/seaplane-vr-game')
H = Path(__file__).parent

def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))

audit = read(H / 'closure-audit.json')
assert audit['result'] == 'SCOPED_DELIVERY_CLOSED'
delivery = read(H / 'delivery.json')
saved = read(H / 'saved-manifest.json')
review = read(H / 'visual-review.json')
assert not review['packaged_review_pending']
assert len(review['packaged_views_reviewed']) == 6

state_path = R / 'docs/goals/GAME-STATE.md'
state = state_path.read_text(encoding='utf-8')
start = state.index('**AAA218 BUILDING')
end = state.index('**AAA217 DELIVERED', start)
block = f'''**AAA218 DELIVERED — fuller larger-island low cliff shoreline.**
Previous goal turn PROGRESS: H217 committed 6d5d8f335.
H218=artifacts/islands/island_02/home-low-shore-v001 (D-backed).
Original photo 2 and compact photo 6 guide the wave-worn limestone foot.
26,326 vertices reshape the folded underside into a fuller rock base, with
maximum radial displacement 3.879m and unchanged height. Ground above 0.35m,
shared boundaries, topology, UVs, materials and 11 other source objects retained.
Source HomeLowShore01.blend saved/reopened SHA
{saved['source_blends']['HomeLowShore01.blend']}.
One native mesh, three render/query/physical bindings across 677 actors;
all other observed scene fields exact. Full 987,473-triangle source fidelity,
five distance levels and 376 static contact checks pass. No flight tests.
490 nearby dressing origins inspected; 285 supported by Rear03 retain contact.
Optical grid coverage unchanged; only two submerged samples differ, by at most
1.365cm. Existing scene-depth water optics already sample the new rock surface.
Seven final, three persisted and six packaged scenery views personally reviewed.
The lower foot is fuller; angular upper bank corners and broad smooth transitions
remain visible. This increment does not establish whole-AAA or user approval.
Map saved/reopened SHA {saved['map_sha256']}.
Native HomeLowShore01 SHA {next(iter(saved['packages'].values()))}.
Package home-low-shore-1 PASS; both existing launchers select
{delivery['archive']}.
Package manifest SHA {delivery['package_sha256']}.
Runtime scenery capture exited 0. Source/native/runtime/build owners closed.
Dispatcher and 19 unrelated files restored byte-exact; closure audit PASS.
Next: H218/NEXT-ART.md — naturalize the upper bank outline and its transition
to the wall, inspect existing runtime bank-plant visibility differences, then
remaining upper-rim/bedding and broader both-island art review.
Use H218 source for Rear03; do not repeat its completed underside correction.
NI-AAA ACTIVE/incomplete. Continue environment art; no pilot or flight tests.

'''
state_path.write_text(state[:start] + block + state[end:], encoding='utf-8')

prompt_path = R / 'docs/goals/NEW-ISLAND-PROMPT.md'
prompt = prompt_path.read_text(encoding='utf-8')
start = prompt.index('H218 home-low-shore-v001')
end = prompt.index('Latest user direction NI-D15', start)
front = '''H218 home-low-shore-v001 is DELIVERED. Both launchers select
home-low-shore-1; all source/native/build/runtime owners closed. GAME-STATE owns
the exact hashes and delivery. Source HomeLowShore01.blend and geometry01.npz
now own Rear03. The folded underside is fuller; the upper planted bank is retained.
Five distance levels, full imported geometry/normal/UV0 fidelity and 376 static
contacts pass. Seven final, three persisted and six packaged scenery views reviewed.
No flight testing. Closure audit passes; whole NI-AAA remains incomplete.

Continue H218/NEXT-ART.md: the angular upper bank outline and broad bank-to-wall
transition are the next visible shape defects. Inspect the existing editor/runtime
bank-plant visibility difference too, then upper-rim facets and bedding.
Do not repeat H218's underside deformation or reopen the completed H217 compact
bank/31-stone/optical-atlas pass. Preserve H216 upper-rim work and 93 tree fits,
H215 normal matching and the completed offshore water/entrance fixes.

'''
prompt_path.write_text(prompt[:start] + front + prompt[end:], encoding='utf-8')

note = '''
Six packaged scenery views were personally inspected: home_shore_wide,
home_low_above, home_water, home_aerial, small_aerial and small_beach. The new
rock base remains visible in the packaged build; the two island compositions
retain their current appearance. Upper bank corners and broad smooth transitions
still need refinement. Runtime exited 0; package and closure audits pass. Both
launchers now select home-low-shore-1. All native/build/runtime owners are closed.
No flight tests were run and whole NI-AAA remains incomplete.
Several small bank plants appear in the editor but are absent in the runtime
shore view; the personally inspected H217 packaged shore view has the same
absence. The cause remains unqualified and is recorded in NEXT-ART.md.
'''
for name in ('REVIEW.md', 'README.md'):
    path = H / name
    text = path.read_text(encoding='utf-8')
    assert note.strip() not in text
    path.write_text(text.rstrip() + '\n' + note, encoding='utf-8')
print('H218 delivery and next art task persisted.')
