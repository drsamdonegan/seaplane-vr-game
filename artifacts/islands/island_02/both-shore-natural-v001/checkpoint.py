from pathlib import Path
import json
H=Path(__file__).parent;R=H.parents[3]
p=R/'docs/goals/GAME-STATE.md';s=p.read_text(encoding='utf-8');a=s.index('**AAA217 IN PROGRESS');b=s.index('**AAA216 DELIVERED',a)
block='''**AAA217 IN PROGRESS — natural shoreline transitions on both islands.**
Previous goal turn PROGRESS: H216 delivered; commit f8780d5a2.
H217=artifacts/islands/island_02/both-shore-natural-v001 (D-backed).
H216 remains the saved map and selected home-rim-geology-1 package. No flight work.
Fresh native survey matches all677actors. Five baseline, two forcedLOD0 and three
water-hidden views inspected: diagonal small jetty-bank flank survives LOD0 and
water removal; home west shelf has separate jagged geometry/material transition.
Current source bank matches native positions within .000010067m. Existing H180
left-bank proposal does not target this near-jetty defect and was NOT applied.
Blender3224 owns source; native inspection Editor25932 CLOSED normally0.
DriftwoodCove_ShoreNatural01.blend saved/reopened, SHA
fe1de3c4368ac30f3bc8d2643bfea280567c283fc2c41890b67489f1a39ee6c8.
6478submerged vertices adjusted, max raise .713m/lower .357m. Dry land, whole
central navigation faces, topology, UVs, colours and8508other source objects exact.
42480corner normals adjusted to the changed slopes. Blender5.2 FLOAT_VECTOR
custom_normal attribute must be written directly; legacy setter left it unchanged.
Three unsaved normal setter/fan attempts rejected/restored; final direct write has
zero normal error and no fan splits. normal-fan-repair.json is REJECTED evidence.
Export01 operation owns Blender while active. Check its handle/export-manifest.
Candidate is NOT visually accepted or integrated. Next: verify export, close
Blender after clean-source receipt, reopen Unreal with H217 helper, import unassigned
candidate and compare actual native shoreline before LOD/collision/delivery work.
Temporary BOTH_SHORE1 dispatcher installed; restore dispatcher-before.py exact
before delivery. Do not reuse old shore-transition-v001 (historical H45 stage).
Home shelf correction and whole-goal visual/performance review remain outstanding.
NI-AAA ACTIVE/incomplete; no user/headset/whole-goal approval inferred.

'''
p.write_text(s[:a]+block+s[b:],encoding='utf-8')
(H/'REVIEW.md').write_text('''# Shore naturalness H217

Current scope is both islands under NI-D15. No flight tests.

The previous turn delivered H216 (f8780d5a2): progress. Fresh native inspection
matches that saved677actor world. Reference original photo1 and compact photo6
reinspected. Five baseline, two LOD0 and three hidden-water native views opened.
The small near-jetty diagonal survives full detail and hidden water. Its shape
lines up with the raised jetty-bank tongue. The home west shelf is separately
jagged and has an exposed brown seam. Home outer offshore colour is continuous
in home_arcs; do not repeat H211/H212 offshore diagnostics.

H180's left-bank profile is a different region and has not been applied. The
current source crop agrees with fresh native positions to .000010067m. Existing
custom normals are coherent (local p95 disagreement .0136deg), so an ordinary
split-normal seam is not supported as the principal small-bank cause.

Trial01 softens the submerged tongue flanks with a2.8m continuous height field,
feathered to unchanged dry ground and the central navigable bed.6478vertices move
up to+.713/-.357m. All original triangle connectivity/materials/UVs/colours remain;
8508other source objects are byte-equivalent by mesh/pose recipe. This numeric
proposal/source is not visual acceptance. Must compare native views before
keeping it; support, optical depth and collision still need assessment if retained.

The first authoring attempt failed normal fidelity. Splitting fans did not help.
Read-only inspection showed Blender5.2's explicit FLOAT_VECTOR custom_normal
attribute overrides the legacy setter. Three unsaved attempts were restored from
the hashed original. Final direct attribute update gives exact intended normals,
with no added sharp fans. author01-rejected-normal-setter.py, normal-fan-repair.json
and normal-error-details.json record rejected attempts, not production requirements.

H217 uses both-shore-natural-v001. An initial name collided with historical
shore-transition-v001; only five newly created untracked helper files were moved
to H217, and the old stage's tracked files were untouched. No native launch
occurred before that correction. Original dispatcher copy remains the rollback.
''',encoding='utf-8')
print('H217 source/progress checkpoint written')
