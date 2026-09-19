"""Update the one live queue only after native/package evidence and delivery pass."""
from pathlib import Path
import json
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;A=R/'docs/audits/new-island/2026-09-19-grass-coverage'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
s=read(H/'saved-manifest.json');p=read(H/'package-reverified.json');run=R/'gates/journey-package/runtime-grass-coverage-review-1';m=read(run/'metrics.json');keep=read(A/'preservation.json');e=read(A/'evidence-manifest.json');owners=read(H/'final-owners.json')
assert s['result']=='GRASS_COVERAGE_FRESH_EDITOR_VERIFIED' and p['result']=='CURRENT_ARCHIVE_SOURCE_COOK_REVERIFIED'
assert read(H/'launcher-selection.json')['result']=='CURRENT_REVIEW_BUILD_SELECTED' and read(run/'startup-contract.json')['result']=='PASS'
assert not owners['owners'] and not owners['listeners'];assert read(H/'unrelated-preservation.json')['result']=='SEVEN_UNRELATED_EDITS_EXACT'
timing=', '.join(f"{x['view']['name']} {x['statistics']['GPUTime']['median']:.4f}ms" for x in m['views'])
block=f'''**Current AAA-24 / GrassCoverage01, from verified d03813ba.**
Previous goal turn AAA-23 classified PROGRESS; NI-AAA remains ACTIVE.
[Native and packaged review](../audits/new-island/2026-09-19-grass-coverage/README.md).

283 beach clumps have cleaner leaf colour and more continuous mask coverage. Versioned
material divides base RGB by floored raw alpha, preserves alpha mip coverage at red .64,
and adds 1.65 mask gain. Matched original/edge/coverage/soft stills inspected; soft retained.
Fine narrow-tip aliasing remains; this is a working improvement, not final AAA approval.
Five beach-only HISM groups were split from original groups; 589 actors now. All 4,606
canopy grass transforms exact as a multiset, 1,162 canopy plants and 1,855 pebbles retained.
All 283 beach transforms, original meshes/UVs/LODs, accepted cliffs/contact mask, camp,
jetty, physical water, controls and home observations preserved. No new collision.
Read grass-coverage-v001/AUTHORING.md and split-proof.json. Old beach indices are obsolete;
use the new five components and recorded source-name mapping in future placement tools.

Unchanged source beach-grass-v001/DriftwoodCove_BeachGrass01.blend, SHA {s['source_sha256']}.
Map SHA {s['map_sha256']}; saved by {s['save_pid']}, fresh-verified by {s['pid']}.
BuiltData 148e438f... unchanged. Static reflection07 is 1024px/face; no live capture remains.
Only cube pointer changes in copied water graph; all MI parameters exact. Source material
graph and original grass assets retained. Two comparison materials remain unassigned.
Fresh check first caught five new editor-only billboards renamed _6 to _1; inspected their
complete inert primitive properties and allowed only their names. Every runtime field
retained; no scene repair. Saturate pin preparation failure also recovered explicitly.

Four 600-frame material ABAB captures, 331 draws each: GPU +.3983/+.16385ms noisy;
basepass +.0225/-.0062ms. Both phases use the split groups, so this is not a measurement
of grouping overhead. 43 actual motion frames exported losslessly; 3/21/40 inspected.
No shader/C++/Blueprint implementation changes beyond the versioned material graphs.

Both launchers select **{p['archive']}**; previous BeachGrass archive retained.
Full source/cook/archive checks pass after runtime review. Package receipt SHA
{p['package_sha256']}. Three packaged camera pairs/600-frame CSVs plus normal startup
pass. GPU medians: {timing}.1600x900 D3D11/SM5 RTX3070 mono; no played arrival/stereo acceptance.
{keep['asset_and_config_files_exact']} focused asset/config/source hashes and seven unrelated edits exact.
All owners/listeners closed. Evidence: {len(e['entries'])} raw entries, {len(e['images'])} images,
{sum(x['actual_viewed'] for x in e['images'])} actually inspected. Final environment/user acceptance stays open.

'''
next_action='''**Exact next action:** broader canopy/water/light integration after retained GrassCoverage01.
Start with current whole-island aerial, canopy close view, waterline/arch and moving
beach-to-water review against the exact references. Rank the largest remaining visual
gap and make one coherent art revision. Do not loop on tiny grass changes or rerun passing
proportions, source, contact, stray-face or wet-scallop checks without a relevant change.
Keep the sparse beach proportions and new five beach groups/source-name mapping. Preserve
accepted cliff geometry/material, canopy/root placements, BeachFoot02 contact, central
path/camp, water/jetty physics, home and controls. Read prior water studies before touching
the smooth arch-water strip; static reflections still have moving-object/parallax limits.
Refresh offline reflection only after retained changes. Then demonstrate ordinary takeoff,
approximately one-minute flight, offshore landing, arch taxi and jetty arrival in the
current package, with headset timing and user visual review. NI-AAA remains active.

'''
for name,end in [('GAME-STATE.md','**Parent AAA-10'),('NEW-ISLAND-PROMPT.md','Follow AAA-01')]:
 f=R/'docs/goals'/name;text=f.read_text()
 if name=='GAME-STATE.md':
  a=text.index('**Current AAA-24 /');b=text.index('**Previous AAA-23 /',a);text=text[:a]+block+text[b:]
 else:
  if '**Current AAA-24 /' in text:
   a=text.index('**Current AAA-24 /');b=text.index('**Previous AAA-23 /',a);text=text[:a]+block.replace('../audits/','docs/audits/')+text[b:]
  else:
   marker='**Current AAA-23 /';assert text.count(marker)==1;text=text.replace(marker,'**Previous AAA-23 /',1);a=text.index('**Previous AAA-23 /');text=text[:a]+block.replace('../audits/','docs/audits/')+text[a:]
 text=text.replace('Both launchers select **D:\\SeaplaneVR-Builds\\new-island-beach-grass-1\\archive\\Windows**','Former AAA-23 launcher selection: **D:\\SeaplaneVR-Builds\\new-island-beach-grass-1\\archive\\Windows**')
 a=text.index('**Exact next action:**');b=text.index(end,a);text=text[:a]+next_action+text[b:]
 if name=='NEW-ISLAND-PROMPT.md':text=text.replace('584-actor scene is the production Journey map.','584-actor scene became the production Journey map; current GrassCoverage01 has589 actors.')
 f.write_text(text)
(A/'README.md').write_text(f'''# GrassCoverage01 — cleaner beach vegetation

The 283 coastal grass clumps retain their smaller proportions with cleaner colour and more
continuous blades. Filtered black edges are reduced; a modest mask gain improves visible
coverage. Fine narrow tips still alias. This is progress toward NI-AAA, not final approval.

![Current packaged beach grass](packaged-pebble_close.png)

[Original native view](original-close-1-pebble_close.png) · [Matched current view](soft-close-1-pebble_close.png)
· [Actual moving camera](beach-candidate-motion.webp) · [Current lagoon](packaged-beach_to_water.png).

All 4,606 upper-island grass transforms,1,162 canopy plants,1,855 pebbles and accepted cliffs
are preserved. Five new beach-only groups allow local materials; no new collision.
The static lagoon reflection is updated to match. Blender geometry/placements are unchanged.
Fresh editor verifies saved assets and world. Read AUTHORING.md for recipe and source mapping.

Both launchers now select `{p['archive']}`. Current source/cook/archive and normal
player/aircraft/ramp startup checks pass. Three 600-frame packaged captures: {timing}.
These are1600x900 D3D11/SM5 RTX3070 mono measurements, not flown-arrival/headset acceptance.
Four editor 600-frame ABAB captures show 331 draws per phase, GPU +.3983/+.16385ms and
basepass +.0225/-.0062ms. Grouping cost is not isolated by this material comparison.

Eight comparison stills, the lagoon still and three of 43 motion frames were inspected,
plus three packaged views. The animation preserves native pixels and capture intervals.
Initial Saturate input and fresh editor-only billboard-name mismatches are retained in
the evidence archive with inspected recovery. No original runtime state was normalized away.
Next: coherent canopy/water/light integration and the ordinary playable journey.
''')
print('Current state, resume prompt and review updated for GrassCoverage01')
