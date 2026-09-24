"""Persist the next art action only after current playable delivery is verified."""
from pathlib import Path
import json
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;A=R/'docs/audits/new-island/2026-09-19-beach-foot';run=R/'gates/journey-package/runtime-beach-foot-review-1'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
saved=read(H/'saved-manifest.json');package=read(H/'package-reverified.json');metrics=read(run/'metrics.json');evidence=read(A/'evidence-manifest.json');preservation=read(A/'preservation.json');source=read(H/'source-manifest.json')
assert saved['result']=='BEACH_FOOT2_FRESH_EDITOR_VERIFIED' and source['result']=='BEACH_FOOT2_SOURCE_SAVED_REOPENED'
assert read(H/'launcher-selection.json')['result']=='CURRENT_REVIEW_BUILD_SELECTED' and read(run/'startup-contract.json')['result']=='PASS'
timing=', '.join(f"{r['view']['name']} {r['statistics']['GPUTime']['median']:.4f}ms" for r in metrics['views']);viewed=sum(x['actual_viewed'] for x in evidence['images'])
block=f'''**Current AAA-22 / BeachFoot02, from verified 1a7d66aa.**
NI-AAA ACTIVE; PROGRESS: softened beach-to-cliff contact and refreshed lagoon reflection.
[Native and packaged review](../audits/new-island/2026-09-19-beach-foot/README.md).

BEACH-FOOT-01 resolved in inspected views: first 1,356 steep dry-sand faces were reassigned
to limestone; then these and 1,342 adjacent sand faces moved into a feathered contact section.
A 1.25 m surface-distance RED mask blends original sand/limestone output, preserving white GBA.
Source SHA {saved['source_sha256']}. All 7,909 other objects and terrain positions/topology/
normals/UVs exact. Every native triangle corner position/normal/UV matches the prior native
terrain after section reassignment. All 4,891,176 render vertex colors agree within 1/255
packing; G/B/A exact. 37 paired static contact/beach/berth/route probes exact.

Only one terrain mesh/fifth material slot and one cube-water binding change in the 584-actor
world. All 1,162 canopy instances, 1,855 pebbles, accepted cliffs, camp, jetty, controls and
home observations preserved. Original material graphs are exact. Contact copies 169 rock
and 156 sand nodes, with shared-wrap sampling on copied TextureSample nodes to fit SM5;
that sampler/filter change is explicit. Graph links/properties, texture pointers and MI
parameters verified. 11 samplers, 2,862 pixel instructions. Four alternating 600-frame editor
captures: GPU +.28215/+.219ms, basepass +.3532/+.3169ms; draws316 to320. No VR budget claim.

Map SHA {saved['map_sha256']}; saved by{saved['save_pid']}, fresh-verified by{saved['pid']}.
BuiltData148e438f... unchanged. Read beach-foot-v001/transition-v002/AUTHORING.md and receipts.
Five revision2 stills and motion3/20/39 of41 frames inspected; lossless animation verified.
Static reflection05 is1024px per face; cube pointer is the only water graph change, no live capture.
Resolved shader preparation and inherited-null override expectation issues are documented;
original assets/world preserved. New trial assets moved byte-exact to D with project junction.

Both launchers select **{package['archive']}**; prior BeachScatter archive retained.
Full source/cook/archive checks pass after runtime review. Package receipt SHA
{package['package_sha256']}. Three packaged camera pairs and 600-frame CSVs plus normal
explorer/aircraft/lowered-ramp startup pass. GPU medians: {timing}.
1600x900 D3D11/SM5 RTX3070 mono only; no played arrival or headset acceptance.
{preservation['files_exact']} prior protected files exact; only map and two selectors changed.
Seven unrelated edits exact. All authoring/game owners/listeners closed. Evidence retains
{len(evidence['entries'])} raw entries and {len(evidence['images'])} images; {viewed} actually inspected.
No C++/Blueprint changes. Final user/environment/playable/headset acceptance remains open.

'''
next_action='''**Exact next action:** improve BEACH-GRASS-01, the thin/wiry beach grass visible in
the current close and moving review. Inspect the existing 283 beach grass instances,
their actual source prototypes/material coverage and native close/mid views before editing.
Aim for natural small beach clumps with fuller readable blades, varied height/colour and
grounded roots; preserve the central walking route, camp and 1,855 pebbles. Keep the new
BeachFoot02 contact mask, accepted upper cliffs, canopy AO/roots/LODs, physical water and
jetty geometry/motion intact. Version the source/material changes and judge actual moving
Unreal views with measured renderer cost, not a generated reference or static-only approval.
Do not repeat solved whole-beach normal, old stray-face or scalloped wet-slope repairs.
The smooth arch-water strip and static-reflection limitations remain; respect previous
failed water studies. Refresh the static cube after substantive retained scene changes.
Then integrate remaining canopy/water art and demonstrate ordinary takeoff, flight,
offshore landing, arch taxi and jetty arrival in the current package, with headset timing.
Final environment and user visual review remain required; NI-AAA stays active.

'''
for name,end in [('GAME-STATE.md','**Parent AAA-10'),('NEW-ISLAND-PROMPT.md','Follow AAA-01')]:
 p=R/'docs/goals'/name;text=p.read_text()
 if name=='GAME-STATE.md':
  a=text.index('**Current AAA-22 /');b=text.index('**Previous AAA-21 /',a);text=text[:a]+block+text[b:]
 else:
  marker='**Current AAA-21 /';assert text.count(marker)==1;text=text.replace(marker,'**Previous AAA-21 /',1);a=text.index('**Previous AAA-21 /');text=text[:a]+block.replace('../audits/','docs/audits/')+text[a:]
 text=text.replace('Both launchers select **D:\\SeaplaneVR-Builds\\new-island-beach-scatter-1\\archive\\Windows**','Former AAA-21 launcher selection: **D:\\SeaplaneVR-Builds\\new-island-beach-scatter-1\\archive\\Windows**')
 a=text.index('**Exact next action:**');b=text.index(end,a);text=text[:a]+next_action+text[b:];p.write_text(text)
(A/'README.md').write_text(f'''# BeachFoot02 — natural sand-to-rock contact

The stretched sand strip and hard triangular boundary at the cliff foot now blend into
the beach. The accepted cliff shape, beach grading, trees, pebbles and jetty remain intact.
This is a working refinement; the wider NI-AAA environment goal remains active.

![Current packaged close beach contact](packaged-contact_close.png)

[Before at the same native contact camera](beach-foot-baseline-contact-1-contact_close.png),
[current native contact](beach-foot2-contact-2-contact_close.png),
[packaged beach](packaged-pebble_close.png), [lagoon](packaged-beach_to_water.png),
[sampled moving beach view](beach-candidate-motion.webp).

The change uses one isolated section of 2,698 triangles and a 1.25 m surface-distance mask.
All source terrain positions, topology, normals and UVs, plus 7,909 other objects, are exact.
Full native corner comparison and 37 paired static contact/shore/route traces pass.
The original sand and rock material graphs are retained; their copies blend at the contact.
Only copied TextureSample samplers change to shared wrap. Imported red mask agrees within
8-bit packing; the previous white green/blue/alpha channels stay exact.

The static lagoon reflection is refreshed to cube 05. No live capture or water-physics
change. The saved map was verified in a fresh editor. Both launchers select
`{package['archive']}`. Complete source/cook/archive and normal startup checks pass.
Three diagnostic camera pairs and three 600-frame captures pass: {timing}.
These are 1600x900 mono RTX3070 results, not headset or flown-arrival acceptance.

Editor ABAB captures measured +.282/.219 ms GPU, +.353/.317 ms basepass and four added draws.
The 11-sampler contact shader has 2,862 pixel instructions, confined to the contact section;
its final VR cost still needs review. 41 sparse motion frames are retained at original timings;
samples 3/20/39 were inspected. This does not prove full-rate temporal behaviour.

[Preservation](preservation.json) verifies {preservation['files_exact']} prior protected files
exact, with only the map and two package selectors changing. Seven unrelated edits and
the previous playable archive are retained. Evidence includes {len(evidence['entries'])} raw
entries and {viewed} inspected images. Read the source authoring notes and receipts for exact
hashes, graph scope and recovered preparation issues.

Next: fuller, less wiry beach grass. Remaining water/canopy integration, normal played
arrival, headset measurement and final user visual acceptance remain open.
''')
(H.parent/'in-progress.md').write_text('AAA-22 delivered. Read GAME-STATE and transition-v002/AUTHORING.md. All owners closed; NI-AAA active. Checkpoint verification: gates/mcp/aaa22-beach-foot-checkpoint/checkpoint-head-verified.json.\n')
with (H/'AUTHORING.md').open('a') as f:f.write(f'\nDelivery verified: `{package["archive"]}`. Map{saved["map_sha256"]}; package{package["package_sha256"]}. Both launchers select this archive. Packaged GPU medians: {timing}. No final goal acceptance.\n')
print(json.dumps(dict(updated=True,archive=package['archive'],timings=timing,viewed=viewed)))
