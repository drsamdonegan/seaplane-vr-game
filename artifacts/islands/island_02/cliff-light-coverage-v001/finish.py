from pathlib import Path
import json,hashlib,subprocess
H=Path(__file__).parent;R=H.parents[3]
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
b=read(H/'baseline.json');q=read(H/'Coverage01.json');cost=read(H/'performance-review.json');ret=read(H/'retention.json')
assert read(H/'cost-close.json')['result']=='CURRENT_PRODUCTION_RESTORED_CLOSED'
assert read(H/'cost-receipt.json')['result']=='CLIFF_COVERAGE_ABBA_RESTORED'
assert read(H/'final-preservation.json')['result']=='POST_REVIEW_PROTECTED_STATE_EXACT'
for kind in ('control','trial'):
 assert read(H/(kind+'-verified.json'))['per_frame_csv_sequence_exact']
 assert read(H/(kind+'-media.json'))['result']=='ALL_NATIVE_RGB_FRAMES_LOSSLESS_VERIFIED'
for p,d in q['packages'].items():assert sha(R/p)==d
review=read(H/'review-map.json');assert sha(Path(review['file']))==review['map_sha256']
cost['interpretation']=cost['interpretation'].replace('includes retained startup/interruption effects','includes retained unattributed interruptions');(H/'performance-review.json').write_text(json.dumps(cost,indent=2)+'\n')
next_action='Integrate reviewed Coverage01 into production terrain material slot0 only, with map rollback and exact world diff. Save/reopen, update full production manifest from H176, cook a new current package, run matched cliff/arch/beach/home views and normal-zero-exit startup/continuous motion verification before changing launcher selectors. Preserve all other slots, geometry/collision, water, underwater caustics, beach/jetty/canopy/home/controls. Keep NI-AAA active; then resume deeper bank and remaining art/playability/performance work.'
state=dict(result='CLIFF_LIGHT_COVERAGE_REVIEWED_SAVED_NOT_PRODUCTION',parent=b['parent'],previous_turn='progress',goal_status='active',current_production=str(H.with_name('beach-delivery-v001')/'production-manifest.json'),current_map_sha256=b['saved']['map_sha256'],current_package_sha256=b['saved']['package_sha256'],candidate=q['material'],candidate_graph=q['signature'],candidate_packages=q['packages'],review_map=review,movies={k:read(H/(k+'-media.json'))['review'] for k in ('control','trial')},native_owners=[],reviewed_candidate_ready_for_integration=True,production_changed=False,launchers_changed=False,next=next_action,whole_goal_accepted=False)
(H/'STATE.json').write_text(json.dumps(state,indent=2)+'\n');(H/'continuation.json').write_text(json.dumps(dict(next_action=next_action,authority='docs/goals/NEW-ISLAND-AAA-GOAL.md and single GAME-STATE NEW-ISLAND block',unresolved=['NI-SHORE-01 deeper bank silhouette','NI-SKY-STREAK-01 unattributed runtime bright line','Editor and earlier runtime pacing spikes; no root cause established','Trial movie native exit code not observed after watcher failure; delivery must provide normal-zero-exit current-package evidence','Played arrival/taxi/berth/escape and final performance/stereo/user visual review'],read_first=['REVIEW.md','STATE.json','visual-review.json','performance-review.json','watcher-recovery.json'],do_not_repeat=['Single-envelope shader prototype already saved and fresh verified','Do not restart old closed cliff/wetness/cavity/AO/fairing/foam sweeps','Do not treat offline movie timing as game performance','Do not re-run solely because the original observation monitor expired; trial is terminal with complete frame/pose evidence']),indent=2)+'\n')
(H/'REVIEW.md').write_text('''# AAA178 — softer spatial coverage for reflected cliff light

Coverage01 is saved and reviewed for integration. It breaks the long bright belt into broad, softly fading patches while keeping the existing ripple atlas, timing, scale and strength parameter. Six native still comparisons show clearer shaded limestone between the illuminated areas. The beach-separation fade, rock base/normal/roughness, water and underwater caustics are unchanged. This is an art-directed coverage proxy, not a ray-traced light solver.

The current production map and selected shallow-blend-1 package remain unchanged. The candidate parent and instance live in /Game/SeaplaneVR/Islands/Island02/LightCoverage_V1Trial. Only Custom99 code changes in the copied graph; exact graph, effective parameter, direct texture and base-override checks passed. The material compiled without errors and both packages were explicitly saved. Fresh editor26488 reloaded and verified the candidate. The separate L_CoverageReview01 map saved/reopened with all625 actors equal to production after only map-identity normalization and the intended slot0 replacement. It is diagnostic, not the delivered map.

## Motion evidence

[Current coverage](control-review.mp4) and [refined coverage](trial-review.mp4) each contain420 consecutive native1600x900 frames,14 seconds at fixed30fps. Every camera pose appears exactly once in the450-row CSV sequence. Maximum position error0.015638cm and forward error0.000051; both remain within unchanged tolerances. Named screenshot events following each deferred camera command map the motion to native frames157..576. Printed engine log frame tags repeat/jump and are not treated as a per-frame clock. PNGs themselves contain no camera metadata. This is an uncooked standalone diagnostic path, not packaged delivery, player input, collision passage, real-time pacing or stereo evidence. Animation-phase equivalence across runs is not claimed.

Each run produced622 frames. Both RGB-lossless masters were fully decoded and all1244 frames matched original native pixels byte-for-byte. Originals remain at the D-backed runtime paths; convenient H264 previews, sample originals and contact sheets are retained here. Four full trial frames, one full control frame, all30 sheet samples and all six editor comparison stills were opened; the full candidate video was queued in Codex. There is no claim of visually watching every movie frame or user approval. Coverage stays registered to the rock in sampled views, with readable ripples and softer dark gaps. The unrelated thin sky streak persists and remains unattributed.

Control runtime11924 has an observed exit0. Trial8512 outlasted its eight-minute monitor. An unnormalised slash comparison rejected its owner path before the monitor could terminate it. The same native process continued, completed all frames and poses, then logged normal exit and disappeared. Its OS exit code was not captured. This is explicitly incomplete exit-code evidence, not a zero-exit pass. The old monitor is retained as capture-motion-used.ps1. The future monitor normalizes paths, allows twenty minutes and leaves a verified live owner running at observation expiry. No native rerun or forced termination was performed. See watcher-recovery.json.

## Rendering cost and limits

A fresh serial editor session alternated Original/Candidate/Candidate/Original at west and arch views,900 rows per stage,7200 rows retained. West GPU medians: original12.1071/12.0945ms, candidate12.0402/12.1682ms. Arch: original13.0827/13.1170ms, candidate13.1338/13.1220ms. Repeated median/p95 measurements show no consistent shader-cost regression. These are monoscopic editor measurements; neither they nor offline movie timing prove90Hz headset performance.

Large noninitial interruptions remain in the full data: original west stage0 frame415=838.78ms and GPU416=815.35ms; original arch stage4 frame582=5517.92ms and GPU583/584=5495.96ms; original arch stage7 frame530=274.15ms and GPU531/532=251.09ms. Candidate arch stage6 frame577=60.07ms and GPU579=35.04ms. All rows are retained. Causes are unproven; do not label them CSV-init stalls or shader regressions from these observations alone. Small evidence file copies/writes occurred during profiling, but no causal link is established. Performance-review.json records every event above30ms.

## Persistence and next action

Editors5756/26488 restored the exact production world and closed with normal exit logs; no owner remains. Full preservation checked69 pins,19 unrelated files,31 external files,31 selected packages, both selectors and all51 archive files. Protected files and selectors were checked again after review. Native-evidence.zip retains and member-rehashes977 editor/runtime metadata and comparison files, including failed helper attempts. Runtime PNG pixels are retained losslessly in the movies and their original folders. The failed clone guard and its checked recovery are documented in instrument-correction.json.

NEXT: promote only terrain slot0 to MI_Coverage01 with rollback and exact world diff, save/reopen and derive a complete production manifest from H176. Cook and validate a new current package, including matched cliff/arch/beach/home views and a normally exited moving runtime before launcher selection. Do not promote the diagnostic map. Then continue the deeper shoreline bank and the remaining full AAA goal. User visual review, played arrival/taxi/berth/escape, unresolved pacing and final stereo evidence remain open.
''')
block='''**AAA178 — softer cliff-light coverage reviewed; in-place delivery NEXT.**
H178=artifacts/islands/island_02/cliff-light-coverage-v001; parent1d11b2dd. PROGRESS.
Read REVIEW.md, STATE.json, visual-review.json, performance-review.json and watcher-recovery.json.
One smooth world-space envelope changes only Custom99 in copied Coverage01 graph
4970b7c7ada30475fedaba1d046954a22276553a2f5bd83aa3112a73eb7eef20.
Parent/instance saved unassigned to production under LightCoverage_V1Trial, exact
parameters/textures/base overrides, zero compile errors, fresh26488 asset verification.
Six native stills plus two420-frame14s consecutive native movies reviewed through
originals/sheets. Both450-row pose sequences exact; all1244 lossless-master frames
pixel-verified. Sampled views show softer separated light patches; ripple motion/scale,
beach transport, rock outputs and all water unchanged. Video queued, no user approval.
Separate L_CoverageReview01 map48fa228a saved/reopened625world exact except map identity
and terrain slot0. Diagnostic only. Production H176 map e7c640e1 and selected package
91fbe53f / shallow-blend-1 remain current, unchanged; no launcher edit or new cook.
Control runtime11924 exit0. Trial8512 complete frame/pose evidence and normal exit log,
but OS exit code UNOBSERVED after monitor path-guard error; never claim exit0. Same
native owner continued to terminal; no restart/kill. Future monitor corrected, old retained.
Native screenshot-event mapping157..576; log frame tags are not a reliable frame clock.
Fresh editor ABBA7200rows: west GPUmed original12.107/12.095 vs candidate12.040/12.168ms;
arch13.083/13.117 vs13.134/13.122ms. Typical cost comparable, NOT pacing/90Hz acceptance.
Retain unattributed noninitial spikes: original frame838.78/5517.92/274.15ms; candidate
frame60.07ms. Full rows/counters in performance-review; no cause assigned or rows omitted.
All owners closed.977 evidence files archived/rehashed.69pins/19unrelated/31external/
31selectedpackages/2selectors/51archivefiles exact; protected state rechecked after review.
NEXT: integrate reviewed Coverage01 into production terrain SLOT0 ONLY with rollback,
exact world diff, save/reopen; derive full production manifest from H176. Cook a new
current package, verify matched cliff/arch/beach/home views and normal-zero-exit moving
runtime before changing selectors. Do not promote the diagnostic map or redo the shader.
Preserve all other terrain slots, geometry/collision, water/underwater caustics, beach,
jetty/canopy/home/controls. Then continue deeper bank and full remaining art/playability.
NI-SKY-STREAK-01 remains unattributed; do not alter unrelated combat without diagnosis.
Full NI-AAA ACTIVE: user visual review, played arrival/taxi/berth/escape, real-time pacing
and final stereo evidence remain open. Offline movie time is not performance evidence.
'''
p=R/'docs/goals/GAME-STATE.md';s=p.read_text();a=s.index('**AAA177 —');z=s.index('**AAA164 -',a);s=s[:a]+block+'\n\n'+s[z:];s=s.replace('flowing cliff light delivered; current preview and beach review recorded.','flowing cliff light delivered; softer coverage reviewed for integration.');p.write_text(s)
(R/'docs/goals/NEW-ISLAND-PROMPT.md').write_text('# Resume NI-AAA\nRead CLAUDE.md, NEW-ISLAND-AAA-GOAL.md and GAME-STATE first.\n\n'+block)
print(json.dumps(dict(result=state['result'],goal='active',retained_files=len(ret['files']))))
