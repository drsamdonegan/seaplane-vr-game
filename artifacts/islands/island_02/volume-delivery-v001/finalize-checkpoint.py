from pathlib import Path
import json,hashlib
H=Path(__file__).parent;R=H.parents[3]
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
s=read(H/'production-manifest.json');pkg=read(Path(s['package']));assert not s['package_pending'];assert sha(Path(s['package']))==s['package_sha256'];assert read(H/'preservation.json')['selected_new_package']
metrics=read(H/'runtime-metrics.json');arc=read(H/'native-evidence-manifest.json');cook=read(H/'island-cook-verification.json');warnings=read(H/'build-warning-review.json')
timings='; '.join(v['view']['name']+' '+format(v['statistics']['GPUTime']['median'],'.2f')+'ms' for v in metrics['views'])
block=f'''**AAA173 - coherent entrance water delivered in the playable build.**
H173=artifacts/islands/island_02/volume-delivery-v001; parent54ca09ff. PROGRESS.
H173 production-manifest.json / production-world.json.gz own current authority.
Map{s['map_sha256']}; BuiltData148e438f and H168source9d67657d exact.
Native25288 changed ONLY GEN_Sea material slot0 to qualified H172 CoherentVolume01,
saved/reopened625world. Independent full-world diff confirms only effective/override
material fields changed; geometry/collision/cliffs/caustics/1757plants/jetty exact.
Fresh12952 verified whole world, graph3fd9bf25, instance parameters and11texturefields.
Four2038x788 native captures checked pose/FOV; final original opened. Both editors
closed normally.30 selected packages; rollback retains H170map7566bdb0.
New Development build new-island-coherent-volume-1 completed exit0; warning details
in build-warning-review.json. All{len(cook['cooked_dependencies'])} required dependencies included.
Runtime-coherent-volume-review-1 exited0; inside/down/entrance_taxi/home_water originals
opened, all2400CSVrows actual poses verified; startup player/aircraft/gangway/rival pass.
GPUmedians: {timings}. Down row525Frame595.09ms/GameThread583.67ms; following
rows526/527GPU561.63ms retained, cause unresolved. No played/stereo/pacing/90Hz claim.
Arch water rectangle absent in reviewed current-package views; submerged rounded foot,
flowing cliff light and home appearance retained. Full findings runtime-visual-review.json.
Fullsource/cook/stage/archive reverified after runtime. Both launchers select
{pkg['archive']}.
Receipt{s['package_sha256']}. Old51payloadfiles/source retained;19unrelated/31external
and prior/current/candidate assets exact. Only two launcher selectors changed externally.
All{len(arc['files'])} raw evidence members archived/rehashed. Read REVIEW.md and STATE.json.
H17225stationary/40sparsemotion/12ABBA qualification retained; CSV-start stalls localized
but exact initializer sub-operation unresolved. No continuous-motion/pacing acceptance.
ShoreDistance_V1Trial moved byte-identically to D junction; storage-offload.json.
All editor/build/runtime owners closed. Full NI-AAA ACTIVE: NEXT separate beach-bank
appearance pass from current H173 build, preserve delivered water/cliffs/light/clearance.
User visual review, played arrival/taxi/berth/escape and stereo remain open.
'''
p=R/'docs/goals/GAME-STATE.md';text=p.read_text(encoding='utf-8');start=text.index('**AAA173 WIP');end=text.index('**AAA164',start);p.write_text(text[:start]+block+'\n\n'+text[end:],encoding='utf-8')
(R/'docs/goals/NEW-ISLAND-PROMPT.md').write_text('# Resume NI-AAA\nRead CLAUDE.md, goal and GAME-STATE.\n\n'+block,encoding='utf-8')
(H/'WIP.md').write_text('Superseded by STATE.json and REVIEW.md. All owners closed; new package selected.\n')
record=dict(result='COHERENT_VOLUME_PLAYABLE_DELIVERED',parent=read(H/'baseline.json')['parent'],goal_status='active',map_sha256=s['map_sha256'],package=s['package'],package_sha256=s['package_sha256'],archive=pkg['archive'],all_native_owners_closed=True,evidence_members=len(arc['files']),evidence_archive_sha256=arc['archive_sha256'],next='Separate beach-bank appearance pass; preserve delivered water and cliff light.',limitations=['Mono diagnostic cameras; no played route/stereo/90Hz acceptance.','H172 sparse motion and capture-init stalls retained; no continuous-pacing claim.','Current down-view non-row0 runtime hitch remains unexplained.','Final user visual review remains open.'],whole_goal_accepted=False)
for n in ['STATE.json','continuation.json']:(H/n).write_text(json.dumps(record,indent=2)+'\n')
p=H/'REVIEW.md';text=p.read_text();marker='Package build and runtime verification pending.';assert marker in text;p.write_text(text.replace(marker,f'''The native Development build completed with exit0. All{len(cook['cooked_dependencies'])} selected scene/graph dependencies were found in the cook and IoStore response. Native warnings are preserved in build-warning-review.json. Full source/cook/stage/archive inventories were reverified after the packaged run.

Four actual1600x900 packaged originals were opened (inside, down, entrance_taxi, home_water). Detailed observations are in runtime-visual-review.json. The straight water rectangle is absent in these views, while submerged rock, caustic light and the home setting remain visible. All2400 CSV rows matched the requested camera positions/directions. GPU medians: {timings}. These stationary monoscopicD3D11 checks do not establish90Hz or headset performance. Down-view row525 contains a595.09ms frame (583.67ms GameThread), followed by rows526/527 GPU561.63ms. Cause remains unproven; this is a non-row0 runtime hitch and cannot be attributed to the prior editor CSV-initialization finding. All rows are retained. Player/aircraft/gangway and airborne rival startup passed; flight/combat interactions were not exercised.

Both launchers select {pkg['archive']}. The previous51payload archive is intact. All19unrelated and31external files plus prior/current/candidate asset pins were preserved. All{len(arc['files'])} raw evidence members were archived and rehashed. Both editors and build/runtime processes exited normally.

The remaining beach-bank appearance, user visual review, played route and stereo verification stay open under NI-AAA. The accepted cliff light and compact navigable island are preserved.
'''))
print(json.dumps(record))
