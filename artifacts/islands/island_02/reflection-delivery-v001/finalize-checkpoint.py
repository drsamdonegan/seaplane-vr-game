"""Write the durable delivery checkpoint only after launcher verification."""
from pathlib import Path
import json
H=Path(__file__).parent;R=H.parents[3]
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
assert read(H/'launcher-selection.json')['result']=='CURRENT_INTEGRATED_BUILD_SELECTED'
assert read(H/'preservation.json')['selected_new_package'] is True
assert read(H/'native-evidence-manifest.json')['result']=='EVERY_ARCHIVE_MEMBER_VERIFIED'
assert read(H/'package-reverified.json')['result']=='CURRENT_ARCHIVE_SOURCE_COOK_REVERIFIED'
block='''**AAA155 - ReflectionFilter01 delivered; current playable selected; NI-AAA ACTIVE.**
H155=artifacts/islands/island_02/reflection-delivery-v001; parent2f49f40e.
PROGRESS: exact qualified H154 water material saved/reopened/fresh/package delivered.
Read H155/REVIEW.md. Only sea material0/override_material0 changed in the625world;
independent world-difference.json confirms every other recorded field unchanged.
Map4de01fee, BuiltData148e438f,24selected packages. Prior3dee2a64 rollback retained.
Native14864 saved/reopened; fresh24152 checked graph/params/packages/625world and
actual float view. Third3456 explicitly checked all11texture fields including6
TextureObject bindings omitted by generic graph proof. All equal original parent.
Preliminary648dependency audit retained; corrected653dependency audit PASS.
Build new-island-reflection-filter-1: nativeexit0,0errors/6warnings (XR,MCP,4cache).
Full source/cook/stage/archive verified and reverified after runtime. Both launchers
now D:/SeaplaneVR-Builds/new-island-reflection-filter-1/archive/Windows; prior
lagoon-light-1 retained. All19unrelated/31external files and26old+new assets exact.
Runtime-reflection-review-1 exited0; startup/rival checks PASS. Three original1600x900
views opened: float_water,arch_passage,home_water. Broad reflected ripples/turquoise
water and flowing cliff light remain; home appearance consistent.1800CSVrows pose-
verified. GPUmedians9.60155/10.7059/12.6689ms,monoD3D11SM5 only,notVR90 acceptance.
H154 remains the sampled36s motion/ABBA qualification; no new shader sweep.
58raw files archived with every member rehashed. AllGPU owners/listeners released.
C~267MB free,D~1.12TB; keep heavy outputs D-backed. Saved parent alreadyD-backed;
three Saved subfolders re-junctioned insideD did not recoverCspace. No deletions.
NEXT short current-package low-angle moving reflection/caustic review using a bounded
capture with low command count; preserve honest sampled/full-frame distinction.
Avoid AAA153's302poseDEFER flood/time-out. Start from H155 canonical world/material,
not helpers that restore H151. User visual approval,played arrival/taxi/berth/escape
and stereo performance remain open. Foam/bedrock/fairing/scatter caps stay closed.

'''
p=R/'docs/goals/GAME-STATE.md';text=p.read_text(encoding='utf-8-sig');start=text.index('**AAA155');end=text.index('**AAA154',start);text=text[:start]+block+text[end:];p.write_bytes(text.replace('\r\n','\n').replace('\n','\r\n').encode())
p=R/'docs/goals/NEW-ISLAND-PROMPT.md';p.write_bytes(('# Resume NI-AAA\nRead CLAUDE.md, goal and GAME-STATE.\n\n'+block.rstrip()+'\n').replace('\n','\r\n').encode())
p=H/'REVIEW.md';text=p.read_text();start=text.index('## Remaining delivery work');text=text[:start]+'''## Delivered state and remaining goal

The full source/cook/archive recheck passed after runtime. Both launchers now select
D:/SeaplaneVR-Builds/new-island-reflection-filter-1/archive/Windows. The prior
lagoon-light-1 archive remains intact. Both launcher hashes were rechecked, with all
other settings preserved. All19unrelated and31external files, prior24plus new2assets,
and current map/BuiltData/rollback hashes are exact.58raw evidence files are retained
in native-evidence.zip; every archive member was read back and hashed.

FullNI-AAA remains active. A short low-angle moving review in this current package
is the next bounded visual check; use a low command count and do not repeat AAA153's
large DEFER queue. Keep sampled footage distinct from continuous full-frame evidence.
Final user visual approval,played arrival/taxi/berth/escape and stereo performance
remain open. Rejected foam/bedrock/fairing/scatter caps stay closed. NoGPU owner,
authoring listener or unfinished native capture remains.
''';p.write_text(text,encoding='utf-8')
print('Final durable checkpoint updated; full goal remains active.')
