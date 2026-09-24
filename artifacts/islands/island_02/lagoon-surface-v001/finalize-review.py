"""Record the actual failed fresh-render outcome; neither study instance is promotable."""
from pathlib import Path
import json
H=Path(__file__).parent
note='''**AAA93 — lagoon surface study saved; fresh-render defect unresolved. NI-AAA ACTIVE.**
Previous turn PROGRESS: AAA92 woodland delivered. This turn authored LagoonSurface01,
a calmer six-band lagoon normal hierarchy with local reflection roughness. Initial
actual waterline/jetty comparisons and corrected moving samples show less fine,
bright reflection noise. The study is NOT ready for promotion: fresh-load pixels
repeatedly differ despite exact saved graph/parameters and successful compile.

Original625actor production world remains exact after restoration: accepted cliffs,
1757plants,15giant coastal rocks and18.5m/82board jetty. Map a8a6b779/BuiltData148e438f
and both AAA92understorey launchers unchanged. No package, controls, geometry,
physical-water or light change.569pins,31external,19unrelated and prior checkpoints
preserved. Source/build/runtime owners absent; all five owned editors closed.

Study parent M_LagoonSurface01, graph70aad5f5, current parent hash89e8856e. Copied
MI_LagoonSurface01 hash2ef07e40 and newly created MI_LagoonSurface02 hash46000c60
are both non-promotable. Initial parent/instance bytes3d63ec5a/176e8396 retained as
rollbacks. Exact scalar/vector/texture parameters, graph and package bytes verified.
Only declared normal/roughness graph edits; other optical/physical outputs exact.

NI-V93-WATER-LOAD-01:24548/8936 fresh loads render01 flat and overly transparent.
Original water renders normally. Recompile plus instance update restores desired
appearance in8936, but explicitly saving both does not persist it in23892.
Creating02 with the same parent and values restores appearance in23892 without
parent recompile; another fresh11688 reproduces the same bad flat water. This rules
out simple copied-instance replacement as a fix. Cause unknown; do not label it
mere streaming or shader-cache corruption without evidence. Material graph/bytes
verification alone is insufficient. First02 setter returned false after writing;
read-back recovery verified all parameters and saved it. No duplicate creation.

Initial preview evidence:43candidate/42original corrected motion frames,3actual
samples inspected each. First39frame candidate move looked too high and lost water;
rejected as water-motion evidence. ABAB600frames each GPU13.0232/13.0846/13.0861/
13.0893ms; increments0.0614/0.0032ms, raw262ms FrameTime hitch retained. These timings
describe the working in-session preview, NOT a verified delivered saved revision.
No full temporal, played route, package or headset90Hz acceptance. Home stills also
have different streamed aircraft/foliage detail; graph/world invariants preserve scope.

**Next substantive action:** diagnose NI-V93-WATER-LOAD-01 from the existing saved
candidate and exact original under fresh native rendering. Inspect compiled material
and instance state before changing it; compare fresh vs recompiled behavior and
prove the actual fresh-render fix. Do not repeat recompile/resave/new-instance loops
without new evidence. Both01/02 are diagnostic only. There is no promotion helper.
Then continue shallow/beach/light integration and review the arch-to-basin shelter
transition; smoother ripples do not fix NI-V56-BED-01. Prior slope/water21/22/23,
WET/HALF and CoherentShallows18 remain rejected. Broader canopy/lighting, played
arrival/taxi/escape and final stereo/performance remain within fullAAA-01..08.

Read lagoon-surface-v001/AUTHORING.md and recovery receipts. Do not rerun setup,
PREPARE, SAVE_RECOMPILED, PREPARE_FRESH_INSTANCE or FINISH_FRESH_INSTANCE. Their
assets/rollbacks exist. Fresh owned editor PID goes in the aaa93 owner file;
serial ART_ROCK_PATCH_LAGOON_SURFACE1_OPEN, VERIFY_ASSETS, SELECT_CANDIDATE selects02;
CLOSE restores original binding/map. RECOMPILE_PREVIEW dirties both study assets;
do not mistake its temporary success for persistence. All editors15440/24548/8936/
23892/11688 closed. The goal remains active; technical diagnosis can proceed.
'''
(H/'final-note.md').write_text(note,encoding='utf-8')
p=H/'persist.py';s=p.read_text(encoding='utf-8');start=s.index("note='''");end=s.index('\nA.mkdir',start);s=s[:start]+"note=(H/'final-note.md').read_text(encoding='utf-8')"+s[end:]
s=s.replace('AAA93 calmer lagoon study retained; shore/light integration next.','AAA93 water study saved; fresh-render discrepancy needs diagnosis.')
s=s.replace("result='RETAIN_FOR_SHORE_LIGHT_INTEGRATION'","result='NOT_PROMOTABLE_FRESH_RENDER_FAILED'").replace("candidate='LagoonSurface01'","candidate='LagoonSurface01 parent with rejected MI01/MI02'")
s=s.replace("limitations=['Reference lighting", "limitations=['NI-V93-WATER-LOAD-01: both saved instances render flat after restart; recompile/resave/recreate did not persist a fix.','Timing and moving evidence apply only to working in-session preview.','Reference lighting")
p.write_text(s,encoding='utf-8')
p=H/'AUTHORING.md';s=p.read_text(encoding='utf-8');s=s.replace('# LagoonSurface01','# LagoonSurface01 — diagnostic only; not promotable')
s=s.replace('Fresh11688 checks instance02 persistence. Instance01\nis retained as rejected evidence. All assets explicitly saved. Saved candidate\nis retained for continued shore/light integration;', 'Fresh11688 reproduces the bad flat water with instance02. Neither instance is\npromotable. This rejects simple copied-instance replacement as a fix. The exact\ncause remains unknown. All assets explicitly saved. Saved candidates\nare retained only for NI-V93-WATER-LOAD-01 diagnosis;')
s=s.replace('Review the shelter transition through the arch into the basin.', 'Diagnose NI-V93-WATER-LOAD-01 first using compiled/native state evidence. Do not\nrepeat the same recompile/resave/recreate attempts. After an actual persistent fix,\nreview the shelter transition through the arch into the basin.')
p.write_text(s,encoding='utf-8')
for p in H.glob('*.py'):compile(p.read_text(encoding='utf-8-sig'),str(p),'exec')
print('FAILED_FRESH_RENDER_RECORDED_WITHOUT_PROMOTION')
