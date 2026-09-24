"""Save the completed observation and exact next independent investigation."""
from pathlib import Path
H=Path(__file__).parent;R=H.parents[3]
note='''**AAA114 — packaged first-visibility review; NI-AAA ACTIVE / PROGRESS.**
Previous AAA113 rejected submerged relief and restored production. H114=
artifacts/islands/island_02/startup-readiness-v001. Two fresh processes observed the
CURRENT entrance-light-1 package; no rebuild, asset/code/settings or selector changes.
Run runtime-startup-readiness-1 (15556, clean exit) records 1500 CSV frames/13 PNGs:
early teleport to match_roof shows soft near rock at +1/+8, improved at +30, sharp by
+120/+400. Global cached streaming stats reach >=99.9%/zero pending at 2.09937s after
pose start. That statistic is not per-texture completion. Subsequent shore_float first
and settled views retain comparable detail. Initial player views are black because
flat-mode BeginPlay/Restart deliberately suspend/fade until F resume; no input was sent.
This offscreen run cannot assess normal resumed-player or headset startup appearance.

Run runtime-readiness-approach-1 (1864, clean exit) records 6120 CSV frames/11 PNGs,
181 actual verified camera poses in half-second nominal steps with a 60fps cap.
Home-to-offshore plus entrance visibility lead-in reaches match_roof at CSV5490,
94.81113 capture seconds; first/+400 arch views are comparably sharp. All630 final-pose
frames report global100% loaded/zero pending. These are debug-camera visibility
proxies, not played flight/landing/taxi, continuous motion, clean performance or stereo
acceptance. Screenshot/profiler work perturbs timing; PSO -1 counters are unavailable.
The evidence does not justify a production streaming/residency change. Sixteen actual
PNGs were inspected and archived in docs/audits/new-island/2026-09-22-startup-readiness;
40 raw log/CSV/plan/PNG files hashed, all183 camera pose intervals verified against CSV.

New visible issue NI-V114-HORIZON-01: a dark dotted horizontal band extends across the
distant water beside the island in offshore-90/115/120 and taxi-30. Cause is unproven.
NEXT: inspect this separate water artifact at the exact recorded approach poses.
Inspect current scene sea/nearby layer bounds and materials, then use reversible native
layer/material isolation to attribute it before editing. Preserve physical water/waves,
home sea, caustics, accepted cliffs, plants,15coastal rocks and18.5m jetty. No hypothetical
global streaming fix or repeat of warmed static/package checks. NI-V56-BED-01 stays
open; park more tiny recess/scatter/tint trials until a materially different approach.

Map56085884/BuiltData148e438f, both entrance-light-1 launchers and protected authored/
unrelated work remain exact. No editor/Blender used; both game owners closed. Full
AAA01..08, normal played arrival/taxi/escape, stereo90Hz and user visual review remain
active; no final AAA acceptance. Current flowing cliff light remains delivered.

'''
state=R/'docs/goals/GAME-STATE.md';text=state.read_text(encoding='utf-8');assert '**AAA114' not in text
text=text.replace('**AAA113 — continuous submerged relief trial rejected; NI-AAA ACTIVE / PROGRESS.**',note+'**AAA113 — continuous submerged relief trial rejected; NI-AAA ACTIVE / PROGRESS.**',1)
state.write_text(text,encoding='utf-8')
(R/'docs/goals/NEW-ISLAND-PROMPT.md').write_text(('# Resume NI-AAA\nRead CLAUDE.md, NEW-ISLAND-AAA-GOAL.md and GAME-STATE first.\n\n'+note).rstrip()+'\n',encoding='utf-8')
attrs=R/'.gitattributes';text=attrs.read_text(encoding='utf-8');rule='docs/audits/new-island/2026-09-22-startup-readiness/*.png filter=lfs diff=lfs merge=lfs -text'
assert rule not in text;attrs.write_text(text.rstrip()+'\n'+rule+'\n',encoding='utf-8')
print('AAA114 continuation saved; goal remains active.')
