"""Single guarded in-place checkpoint; preserve all earlier stage history."""
from pathlib import Path
import hashlib,json
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent
p=R/'docs/goals/GAME-STATE.md';before=(H/'GAME-STATE.before.md').read_bytes()
assert p.read_bytes()==before,'Inspect newer state before applying checkpoint'
r=json.loads((H/'route-summary.json').read_text());assert r['result']=='ACTUAL_TEN_SECOND_CLOSE_BERTH_PASS_RETURN_OPEN'
old='Updated 2026-09-24. **NI-AAA priority: AAA192 outbound/arch verified; close berth and return next.**'
new='''Updated 2026-09-24. **NI-AAA priority: AAA193 close berth verified; usable departure and return next.**

**AAA193 continuation — actual ten-second close berth passes.**
Previous turn PROGRESS:fd23f5bdf. H193=artifacts/islands/island_02/berth-arrival-v001,
D-backed. Read REVIEW.md, route-summary.json, berth-bed.png and native-evidence.zip.
Editor4020 CLOSED after StopPIE and normal shutdown log; PID absent. Waiter session17458
completed but exit_code=null, so no OSexit0 claim. All callbacks/Slate observers released.
Fresh625actor world exact before/after PIE (pointer addresses only normalized).
All26protected runtime/source files and external selector exact; map7dd1ae6a,
DefaultEngine90911a31, current new-island-velocity-1 package/launchers unchanged.
No art, asset, physics, C++ or production-config edits. Temporary dispatcher restored;
H193 native-pilot.py is unregistered and bound to CLOSED4020; rebind deliberately.
Normal home walk/boarding/ramp passed. First M was sent before ramp finished, refused;
pilot stayed moored, reached finite ALIGN deadline and stopped. Retained failure.
Second M after STOWED/engine/throttle readback accepted; OUTBOUND_LANDING_PASS,
59.6059437 completed-physics seconds airborne. TAXI_IN_PASS actual arch passage.
Stage-only arrival targetX-4.1->-3.2m (Y225 retained) compensates measured drift;
original dirty pilot/config unchanged. All2520 successful route samples valid/finite/ready.
BERTH_GEOMETRY_PASS:43samples/10.715762s,80actual component queries per sample clear,
nearest float/fender gap bounded89.133..112.445cm throughout. Final engineoff/stationary
body local[-4.0315657,224.0707071]m, heading46.7031deg. Close berth verified; no exit yet.
Turn survey1 flawed: incorrectly swept six WORLD-ANCHORED HOME gangway components
with aircraft. Rejected source/results retained. Surveys2..5 sweep74moving aircraft
parts only; actual80part berth queries remain valid. Native529bedrays/2m grid show
steep beach west/north of berth. Box hits are conservative, NOT exact collision proof.
One candidate arc clears2664queries: hypothetical start[-4.8315657,218.0707071]m,
same heading/height,3m-radius left180deg turn;25cm base+rotation/chord margins.
No actor moved. Actual arrival/floatgap/achievable turn radius/arch exit/return UNRUN.
187actual cockpit PNGs encoded at recorded simulation intervals in actual-arch-taxi.mp4.
12s capture hit55s wall deadline after4.1211solver seconds: partial evidence, not pass.
Capture overhead excluded from performance; three motionframes and two stills viewed,
not exhaustive video/headset/packaged-input acceptance. Raw PNGs D-backed, hashed.
NEXT use bed survey/candidate to plan actual ordinary-input arrival nearer outer end,
calibrating aim/coast rather than forcing desired pose. Verify close gap and feasible
turn, then outward arch taxi and return flight. If tight turn infeasible, inspect another
arrival orientation/path before changing accepted scene. Do not teleport/bypass guards,
blindly relocate jetty, or restart art/construction/full-content SURVEY/perf experiments.
FullAAA/userreview/packaged-route/VRperformance active. PR/LFS remains separate.'''
text=before.decode('utf-8');assert text.count(old)==1
updated=text.replace(old,new,1)
assert updated.count('<!-- NEW-ISLAND-STATE:')==1
temporary=p.with_suffix('.aaa193.tmp');temporary.write_bytes(updated.encode('utf-8'));temporary.replace(p)
(H/'CHECKPOINT.md').write_text(new+'\n')
assert p.read_bytes().decode('utf-8').replace(new,old,1)==text
print('One GAME-STATE checkpoint updated; earlier history exact')
