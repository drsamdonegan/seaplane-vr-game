"""Persist bounded geometric evidence and the unsuccessful normal resume attempt."""
from pathlib import Path
import json,hashlib,shutil,math
H=Path(__file__).parent;R=H.parents[3];RAW=Path('D:/SeaplaneVR-Authoring/new-island/art-native');PLAY=Path('D:/SeaplaneVR-Authoring/environment-gates/native')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def write(p,x):p.write_text(json.dumps(x,indent=2)+'\n',encoding='utf-8')
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert read(RAW/'aaa117-close-1/result.json')['result']=='JOURNEY_REVIEW_RESTORED_CLOSED'
assert 'LogExit: Exiting.' in (R/'gates/mcp/aaa117-journey-review-native-1/editor.log').read_text(encoding='utf-8')
p=read(H/'passage-check.json');assert p['route_sweeps']==396 and p['blocking_route_sweeps']==0 and p['positive_control_hits']==4
assert len(p['rows'])==400
main=[r for r in p['rows'] if r['label']=='entrance'];turn=[r for r in p['rows'] if r['label']=='turn']
assert len(main)==108 and len(turn)==288
assert {(r['trace_complex'],r['start_local_m'][0],r['body_yaw_local_deg'],r['pitch_deg'],r['roll_deg']) for r in main}=={(c,x,y,p,r) for c in (False,True) for x in (-3,0,3) for y in (-90,90) for p in (-6,0,6) for r in (-8,0,8)}
assert all(not r['hit']['blocking_hit'] for r in main+turn)
half=main[0]['half_size_cm'];required=math.sqrt(sum(v*v for v in half))*2*math.sin(math.radians(1.25))+2000*(1-math.cos(math.radians(2.5)))
assert required<100
write(H/'sweep-coverage.json',dict(result='BOUNDED_COVERAGE_VERIFIED',entrance_sweeps=108,turn_sweeps=288,positive_controls=4,turn_yaw_and_chord_bound_cm=required,additional_turn_inflation_cm=100,scope='Coverage of declared query matrix, not continuous physical manoeuvre or played acceptance'))
for i in (1,2,3):assert read(PLAY/f'aaa117-pie-resume-{i}/result.json')['action_accepted']==False
last=read(PLAY/'aaa117-pie-inspect-2/result.json');assert 'SUSPENDED' in last['after']['journey_state']
shutil.copyfile(RAW/'aaa117-paused-view-1/actual-pie.png',H/'actual-paused-pie.png')
write(H/'play-review.json',dict(result='NORMAL_RESUME_REFUSED_NO_PLAYED_ROUTE',actually_inspected_image=str(H/'actual-paused-pie.png'),findings=['Ordinary PIE started with one real explorer and independent aircraft at home; no spawn override. Full current625-actor editor world matched canonical AAA115 before and after PIE.','Normal ConfirmSittingOrResume returned false before and after selecting the editor window and clicking the viewport through official Slate tools. F key was sent through Slate; subsequent native state remained Suspended.','The actual viewport capture is black. Slate top-level focused status does not prove the gameplay viewport/OS focus predicate; combined readiness gate was not isolated. Do not call this a confirmed product regression or assume a sole cause.','No character movement, boarding, engine start, flight, landing, taxi, berth or escape took place. No pose, physics, input/readiness guards or authored settings changed.','An asynchronous request for a foreground user check was sent; no reply received during this bounded run. PIE stopped, observers removed, exact editor world restored, editor closed.'],scope='Desktop review attempt, not a played route or current packaged/headset pass',whole_goal_accepted=False))
raw={}
for folder in list(RAW.glob('aaa117-*'))+list(PLAY.glob('aaa117-*'))+[R/'gates/mcp/aaa117-journey-review-native-1']:
 for f in folder.rglob('*'):
  if f.is_file():raw[str(f)]=dict(bytes=f.stat().st_size,sha256=sha(f))
write(H/'raw-evidence.json',raw);write(H/'ownership-released.json',dict(result='ALL_OWNERS_CLOSED',unreal_pid=3580,pie_stopped=True,slate_observers_removed=['observer_1','observer_2'],world_restored=True))
text='''**AAA117 — current-world clearance verified; live journey not yet demonstrated.**
NI-AAA ACTIVE / PROGRESS. H117=artifacts/islands/island_02/journey-review-v001.
Previous AAA116 checkpoint573e98f7 rejected broad submerged footing. No further
terrain/material trial this stage. Native3580 opened the exact625-actor AAA115
world, started ordinary PIE at home with one explorer and independent aircraft.
Normal resume returned false on three bounded observations before/after official
Slate window selection and viewport click. A normal F event also left Suspended.
Actual1280x720 viewport capture inspected: black. Slate's top-level focused status
does not prove the gameplay/OS focus predicate. Combined readiness gate not isolated;
do not claim a sole cause or confirmed product regression. No played movement,
boarding, flight, landing, taxi/berth/escape occurred. No guard or physics bypass.
An asynchronous user foreground check was requested; no reply during this run.

Independent read-only native sweeps now cover the main aircraft's current visual
bounds AND physics-root bounds. Initial containment guard correctly rejected visual
bounds alone: root415x525x198cm half-extents exceed visible nose/bottom. The union
8.3x10.5x3.96m includes both; no actor was altered. Added clearance margins50cm
fore/aft,75cm lateral,50cm vertical.108entrance box sweeps cover both simple/complex
collision queries, both directions, localX=-3/0/3m, Y=-400..190m, sampled pitch
-6/0/6deg and roll-8/0/8deg.288level sweeps cover a20m-radius turn about local[0,170]
in both directions, with1m additional inflation verified against5deg segment yaw
and chord sag. All396route sweeps clear;4wall positive controls correctly block.
Nominal body height1.265m; no claim for every wave/attitude, dynamic manoeuvre,
close berth/gangway contact, water-provider coherence or physical headset use.

PIE stopped, both Slate observers removed, exact full editor world restored and
editor3580 closed. Production map a3ed9b08, BuiltData148e438f and both horizon-water-1
launchers unchanged; flowing caustics and accepted environment retained. Initial
documentation UTF8 read failed before mutation and was corrected. Two pre-sweep
containment refusals retained; union envelope corrects the measurement, not a
relaxed clearance guard. No source assets, C++, Blueprints or package changed.

NEXT: if the user reports a successful foreground resume, reopen a bounded current
world session and continue the normal journey from home; inspect current jetty
placement before adapting the old berth pilot. Do not repeat failed resume attempts
without new evidence. Otherwise continue independent NI-V56-BED-01 art: source
cross-sections and a coarse geological topology concept, not detached scatter,
minor relief, broad one-axis footing or whole-seabed material swaps. Prototype at
low complexity and inspect composition before density/atlas work. Current geometric
queries do not replace the still-required played arrival/taxi/escape, current package
journey, stereo90Hz measurement and final user visual review. Goal remains ACTIVE.
'''
(H/'RESUME.md').write_text(text,encoding='utf-8');(H/'README.md').write_text('# Current-world journey and clearance review\n\n'+text,encoding='utf-8')
f=R/'docs/goals/GAME-STATE.md';s=f.read_text(encoding='utf-8');i=s.index('**AAA117');j=s.index('**AAA116',i);f.write_text(s[:i]+text+'\n'+s[j:],encoding='utf-8')
(R/'docs/goals/NEW-ISLAND-PROMPT.md').write_text('# Resume NI-AAA\nRead CLAUDE.md, NEW-ISLAND-AAA-GOAL.md and GAME-STATE first.\n\n'+text,encoding='utf-8')
print(json.dumps(dict(result='REVIEW_RESTORED_RECORDED',raw_files=len(raw),route_sweeps=396,played_route=False)))
