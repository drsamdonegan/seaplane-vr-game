from pathlib import Path
import json,hashlib
H=Path(__file__).parent;R=H.parents[3]
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
s=read(H/'production-manifest.json');assert not s['package_pending'];pkg=read(Path(s['package']));assert pkg['result']=='PASS';assert read(H/'preservation.json')['selected_new_package'];assert read(H/'owners-released.json')['result']=='ALL_OWNERS_RELEASED'
arc=read(H/'native-evidence-manifest.json');cook=read(H/'island-cook-verification.json');metrics=read(H/'runtime-metrics.json');visual=read(H/'runtime-visual-review.json');assert visual['result']=='PACKAGED_INTEGRATED_VISUALLY_REVIEWED'
timings='; '.join(v['view']['name']+' '+format(v['statistics']['GPUTime']['median'],'.2f')+'ms' for v in metrics['views'])
block=f'''**AAA176 - softer shallow beach blend delivered in the playable build.**
H176=artifacts/islands/island_02/beach-delivery-v001; parent48615b2a. PROGRESS.
H176production-manifest.json / production-world.json.gz own current authority.
Map{s['map_sha256']}; BuiltData148e438f/H168source9d67657d exact.
Exact AAA175 ShallowBlend01 graphba7b1487 promoted ONLY terrain slots1/3. Softer
submerged strip at beach waterline; local irradiance1.0to.38 over180cm. Dry beach,
450cmdeep tint, normals/roughness/textures, water/light/geometry/collision unchanged.
Independent full625world comparison proves only effective/override slots1/3 changed.
Native7408 saved/reopened; fresh23756 verified fullgraph/parameters/baseoverrides/
explicit textures and625world. Four2038x788captures pose/FOV checked, final opened.
Longer native7060overhead ABBA retains3600rows: originalmedian11.570/11.637ms vs
candidate11.561/11.606; originalp95 13.506/13.687 vs candidate12.254/13.538. Prior
AAA175p95 difference not reproduced consistently. Candidate stage2row571GPU188.81ms
remains unexplained, basepass1.642ms; no shader-cause or pacing/90Hz acceptance.
All three editors exitednormally; client termination warnings followed successfulQUIT.
Development new-island-shallow-blend-1 built exit0,0errors6warnings,384.34sBuildCookRun.
All{len(cook['cooked_dependencies'])}required dependencies verified. Runtime four1600x900originals opened;
all2400CSVposes verified, player/aircraft/gangway/rival startup passed, normal exit.
GPUmedians: {timings}. Full distributions/maxima in runtime-metrics.json;
timing limitations in runtime-visual-review.json. No flown/taxied/stereo/90Hz claim.
Both launchers now select {pkg['archive']}.
Receipt{s['package_sha256']}. Current source/cook/archive reverified; prior51payload
files retained,69pins(exceptintentionalmap)/19unrelated/31external exact.31selected
packages exact. Rollback preserves prior H173map278cd523. Six asset folders moved
byte-identically to D junctions; storage-offload.json. All{len(arc['files'])}raw evidence members
archived/rehashed. No editor/build/runtime owner remains. Read REVIEW.md/STATE.json.
Deeper diagonal bank silhouette remains separate; AAA175three output controls NEVER
ship. H174ShoreWash01 rejected. Preserve delivered H173water/light and H143depthbalance.
NEXT moving current-package beach/taxi-height review for integrated shoreline/jetty/
cliff-light appearance, then address the largest visible defect from evidence/user
feedback. Do not repeat wet/cavity/AO or closed fairing/foam/terrace sweeps. PriorH173
runtime hitch and neweditor outlier remain unresolved; do not conflate CSV-init stalls.
Full NI-AAA ACTIVE; user visual review, actual arrival/taxi/berth/escape and stereo open.
'''
p=R/'docs/goals/GAME-STATE.md';text=p.read_text(encoding='utf-8');start=text.index('**AAA176 WIP');end=text.index('**AAA164',start);p.write_text(text[:start]+block+'\n\n'+text[end:],encoding='utf-8')
(R/'docs/goals/NEW-ISLAND-PROMPT.md').write_text('# Resume NI-AAA\nRead CLAUDE.md, NEW-ISLAND-AAA-GOAL.md and the single NEW-ISLAND block in GAME-STATE.md.\n\n'+block,encoding='utf-8')
record=dict(result='SHALLOW_BLEND_PLAYABLE_DELIVERED',parent=read(H/'baseline.json')['parent'],goal_status='active',map_sha256=s['map_sha256'],package=s['package'],package_sha256=s['package_sha256'],archive=pkg['archive'],all_owners_released=True,evidence_members=len(arc['files']),evidence_archive_sha256=arc['archive_sha256'],next='Moving current-package beach/taxi-height integrated review; preserve accepted cliffs, delivered flowing light, water and clearance. Prioritize evidence and user feedback, not another scalar sweep.',limitations=['Deeper diagonal bank silhouette remains.','Editor188.81ms GPU outlier unexplained; priorH173runtime hitch separate.','Mono stationary diagnostic cameras, no played route/stereo/90Hz proof.','Final user visual approval remains open.'],whole_goal_accepted=False)
for name in ('STATE.json','continuation.json'):(H/name).write_text(json.dumps(record,indent=2)+'\n')
p=H/'REVIEW.md';text=p.read_text(encoding='utf-8');marker='Package build and runtime verification pending.';assert marker in text;text=text.replace(marker,f'''The Development build completed successfully in384.34s with0errors and6warnings (flat-HMD warning, MCP licensing notice and four slow-cache warnings, retained in build-warning-review.json). All{len(cook['cooked_dependencies'])} required scene/material/texture dependencies are present in the cook and IoStore response. Source/cook/stage/archive hashes were reverified after runtime.

The packaged shore_float, bank_left, bank_overhead and home_water originals were opened. All2400 CSV rows match the requested camera poses. Native player/aircraft/gangway/rival startup passes; the process exited normally. GPU medians: {timings}. Full frame statistics and visual limitations are retained in runtime-metrics.json and runtime-visual-review.json. This is a stationary monoscopic review, not actual played flight/taxi or headset acceptance.

Both launchers select {pkg['archive']}. The previous51payload archive remains intact, along with the prior map rollback, all19unrelated and31external files and prior/current selected assets. Six native folders were offloaded to verified byte-identical D junctions. All{len(arc['files'])} raw evidence members were retained and rehashed; all editor/build/runtime owners have exited.''');p.write_text(text,encoding='utf-8')
print(json.dumps(record))
