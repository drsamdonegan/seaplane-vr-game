"""Replace only the current H202 state block after delivery audit."""
from pathlib import Path
import json

R = Path('C:/Users/User/Desktop/seaplane-vr-game')
H = Path(__file__).parent
audit = json.loads((H / 'closure-audit.json').read_text(encoding='utf-8'))
assert audit['result'] == 'SCOPED_DELIVERY_CLOSED'
checkpoint = f'''**AAA202 DELIVERED — finer home rear and entrance limestone.**
Previous turn PROGRESS:123bbfc6b. H202=artifacts/islands/island_02/home-lagoon-geology-v002,
D-backed. Four sources built from the compact island scan with regular cores and fixed
original perimeters. Three delivered walls: Rear03, East01, West04. Five LODs each;
nine existing render/query/physical bindings updated, all other world fields exact.
Three free-band vertices moved 0.1mm to fix float-precision FBX collapse; fixed vertices
remain exact. Source HomeLagoonFourWalls.blend SHA
{audit['source_blends']['HomeLagoonFourWalls.blend']}.
Production assets: HomeLagoonGeology_V2/HomeLagoon_Rear03_02, HomeLagoon_East01_02,
HomeLagoon_West04_02. Exact native triangle counts 604308/370318/283559.
104 static contact rays PASS, max error 0.0015cm. No flight tests or aircraft inputs.
Map saved/reopened exact 677 actors, SHA
{audit['map_sha256']}.
Beach02A remains HELD, original beach face/shared backing unchanged in production.
New visual face exposes 175 backing protrusions, max 1.604m. Rejected displacement
folded triangles; rejected filtering lost 14 crest rays and retained 9 protrusions.
Neither backing study was saved as a Blender scene or applied natively. Preserve
shared back/caps/submerged coverage and pier02B; do not disable the backing wholesale.
Four clay pairs, initial previews, persisted views and SIX actual packaged scenery
images reviewed. Rear/entrance ledges improve; smooth vertical joins, inherited upper
fins, coarse Beach02A and shore/plant transitions remain. Settled and packaged canopy
has green cutout leaves; early grey opaque cards were texture warmup, not an asset
defect. Distant home canopy still disappears in the small-island aerial background.
Build home-lagoon-beauty-3 PASS, native BuildCookRun exit0 in 1005.34s. Full integrity
finalizer completed; wrapper waiter23371 complete. 595 direct scenery assets cooked.
Runtime runtime-aaa202-scenery-1 PID7172 exited0, waiter46687 complete; six views.
Both launchers NOW select D:/SeaplaneVR-Builds/home-lagoon-beauty-3/archive/Windows.
Package SHA {audit['package_sha256']};
selector SHA {audit['selectors'][0]['sha256']}.
All Blender/editor/game/build owners CLOSED. native.py OWNER=None. Temporary dispatcher
restored. All19 unrelated files exact; generated build logs retained separately.
See H202/REVIEW.md, visual-review.json, delivery.json and closure-audit.json.
NI-AAA remains ACTIVE/incomplete. No full AAA, user visual or performance approval.
NEXT ART: finish held Beach02A in a bounded new source revision. Its difficult crest
region is 41.25–43.5m high; first study preserving a wider original crest band, e.g.
upper patch limit near38m, then integrate its shared backing without weakening checks.
Do not repeat delivered02B or Rear03/East01/West04 export/contact work. Improve visible
joins and upper forms; add a useful distant canopy silhouette, then finish planting and
shore transitions. Refresh captured home water reflection after remaining cliff work.
Remain on both-islands environment art; no flight testing or pilot tuning.
'''
(H / 'checkpoint.txt').write_text(checkpoint, encoding='utf-8')
state_path = R / 'docs/goals/GAME-STATE.md'
state = state_path.read_text(encoding='utf-8')
start = state.index('**AAA202 LIVE')
end = state.index('**AAA201 DELIVERED', start)
before, after = state[:start], state[end:]
state_path.write_text(before + checkpoint + '\n' + after, encoding='utf-8')
assert state_path.read_text(encoding='utf-8').endswith(after)
review = H / 'REVIEW.md'
review.write_text(review.read_text(encoding='utf-8') + '''
## Packaged delivery

`home-lagoon-beauty-3` passed build, cook and full archive integrity. Both main and playtest launchers select `D:/SeaplaneVR-Builds/home-lagoon-beauty-3/archive/Windows`. Six actual packaged images were inspected: home rear, entrance, right entrance and beach, plus small-island aerial and beach. The game exited normally; no flight controls or flight tests were used.

The delivered views confirm the finer ledges and normal green foliage after texture warmup. They also expose smooth joining bands, inherited upper fins, the held coarse beach wall, abrupt shore and plant transitions, and absent home canopy at the distant aerial view. The compact island retains its wooded rim, enclosed turquoise lagoon, beach, tent and barrel jetty. These views support the declared three-wall increment; they do not establish full AAA completion.

Sources, three native meshes, saved/reopened map and launcher identities passed the closure audit. All 19 unrelated files and the temporary dispatcher remain exact, and all authoring/build/runtime owners are closed. See `visual-review.json`, `runtime-verification.json`, `delivery.json` and `closure-audit.json` for the exact identities. The next art pass remains recorded above and in GAME-STATE.
''', encoding='utf-8')
prompt = R / 'docs/goals/NEW-ISLAND-PROMPT.md'
text = prompt.read_text(encoding='utf-8')
text = text.replace('GAME-STATE owns the live package delivery. Its Beach02A source is held:',
                    'H202 is delivered in home-lagoon-beauty-3; six packaged scenery views reviewed.\nIts Beach02A source is held:')
prompt.write_text(text, encoding='utf-8')
print('Current H202 checkpoint closed; historical state tail preserved.')
